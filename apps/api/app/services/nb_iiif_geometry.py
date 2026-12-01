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
