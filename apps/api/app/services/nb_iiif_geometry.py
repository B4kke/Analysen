"""Strict canvas geometry and rational re-projection of IIIF xywh anchors.

A resized page is usable as evidence only if a manifest explicitly binds
the exact catalog item and page URN to authoritative canvas dimensions.
No assumed scale or coordinate transformation without that binding.
"""
from dataclasses import dataclass
from typing import Any

from apps.api.app.services.nb_article_locator import (
    parse_nb_iiif_canvas_identity,
    parse_xywh,
)


@dataclass(frozen=True)
class CanvasGeometry:
    width: int
    height: int


@dataclass(frozen=True)
class NativeRegionPage:
    """Unresized rectangle from an original canvas, not the whole page."""
    raw_bytes: bytes
    canvas: CanvasGeometry
    source_x: int
    source_y: int
    raster_width: int
    raster_height: int


@dataclass(frozen=True)
class ScaledPage:
    """Fetched page raster is a DERIVATIVE, not the native full-size page."""
    raw_bytes: bytes
    canvas: CanvasGeometry
    raster_width: int
    raster_height: int


def manifest_canvas_geometry(
    manifest: dict[str, Any], *, item_id: str, page_urn: str,
) -> CanvasGeometry | None:
    """Return manifest dimensions if exactly one unambiguous canvas matches."""
    if not isinstance(manifest, dict) or not item_id or not page_urn:
        return None
    entries: list[Any] = []
    sequences = manifest.get("sequences")
    if isinstance(sequences, list):
        for sequence in sequences[:10]:
            if isinstance(sequence, dict):
                canvases = sequence.get("canvases")
                if isinstance(canvases, list):
                    entries.extend(canvases[:1000])
    items = manifest.get("items")
    if isinstance(items, list):
        entries.extend(items[:1000])
    matches: list[CanvasGeometry] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        uri = entry.get("@id") or entry.get("id")
        if parse_nb_iiif_canvas_identity(uri) != (item_id.lower(), page_urn):
            continue
        width, height = entry.get("width"), entry.get("height")
        if (
            type(width) is not int or type(height) is not int
            or width < 1 or height < 1 or width > 100_000 or height > 100_000
        ):
            return None
        matches.append(CanvasGeometry(width, height))
    if len(matches) != 1:
        return None
    return matches[0]


def project_anchors(
    anchors: list[str],
    *, canvas: CanvasGeometry, image_width: int, image_height: int,
) -> list[str]:
    """Map native canvas xywh to a verified downscaled image, outward rounding.

    Uses integer arithmetic (floor left/top, ceil right/bottom) and clamps to
    image dimensions. Every original anchor must be wholly inside the canvas.
    Missing/malformed/out-of-canvas anchors are excluded, not guessed.
    """
    if (
        image_width <= 0 or image_height <= 0
        or image_width > canvas.width or image_height > canvas.height
    ):
        return []
    projected: list[str] = []
    for anchor in anchors[:500]:
        xywh = parse_xywh(anchor)
        if xywh is None:
            continue
        x, y, w, h = xywh
        if x + w > canvas.width or y + h > canvas.height:
            continue
        x0 = x * image_width // canvas.width
        y0 = y * image_height // canvas.height
        x1 = min(image_width, ((x + w) * image_width + canvas.width - 1) // canvas.width)
        y1 = min(image_height, ((y + h) * image_height + canvas.height - 1) // canvas.height)
        if x1 <= x0 or y1 <= y0:
            continue
        value = f"xywh={x0},{y0},{x1-x0},{y1-y0}"
        if value not in projected:
            projected.append(value)
    return projected



def local_native_region(
    anchors: list[str], *, canvas: CanvasGeometry, max_edge: int = 1600,
) -> tuple[int, int, int, int] | None:
    """Bounded original-resolution neighbourhood of the first valid anchor."""
    if max_edge < 128 or max_edge > 1800:
        return None
    width, height = min(max_edge, canvas.width), min(max_edge, canvas.height)
    for anchor in anchors[:500]:
        box = parse_xywh(anchor)
        if box is None:
            continue
        x, y, w, h = box
        if x + w > canvas.width or y + h > canvas.height:
            continue
        if w > width or h > height:
            continue
        x0 = min(canvas.width - width, max(0, x + w // 2 - width // 2))
        y0 = min(canvas.height - height, max(0, y + h // 2 - height // 2))
        if x0 <= x and x + w <= x0 + width and y0 <= y and y + h <= y0 + height:
            return x0, y0, width, height
    return None


def translate_native_region_anchors(
    anchors: list[str], *, x0: int, y0: int, width: int, height: int,
) -> list[str]:
    """Exact subtraction of native canvas offset; no scaling, no interpolation."""
    if x0 < 0 or y0 < 0 or width <= 0 or height <= 0:
        return []
    found: list[str] = []
    for anchor in anchors[:500]:
        parsed = parse_xywh(anchor)
        if parsed is None:
            continue
        x, y, w, h = parsed
        if x < x0 or y < y0 or x + w > x0 + width or y + h > y0 + height:
            continue
        value = f"xywh={x - x0},{y - y0},{w},{h}"
        if value not in found:
            found.append(value)
    return found


def native_crop_on_canvas(
    *,
    canvas: CanvasGeometry,
    origin_x: int,
    origin_y: int,
    raster_width: int,
    raster_height: int,
    crop_x: int,
    crop_y: int,
    crop_width: int,
    crop_height: int,
) -> dict[str, int] | None:
    """Locate a native-pixel crop on its authoritative source canvas.

    A scaled full-page derivative does NOT use this helper: its inverse
    projection would be an approximate interval and needs a different label.
    Refuse inconsistent geometry rather than creating a false source locator.
    """
    if any(
        isinstance(v, bool) or not isinstance(v, int)
        for v in (
            origin_x, origin_y, raster_width, raster_height,
            crop_x, crop_y, crop_width, crop_height,
        )
    ):
        return None
    if (
        min(origin_x, origin_y, crop_x, crop_y) < 0
        or min(raster_width, raster_height, crop_width, crop_height) <= 0
        or origin_x + raster_width > canvas.width
        or origin_y + raster_height > canvas.height
        or crop_x + crop_width > raster_width
        or crop_y + crop_height > raster_height
    ):
        return None
    return {
        "x": origin_x + crop_x,
        "y": origin_y + crop_y,
        "w": crop_width,
        "h": crop_height,
    }
