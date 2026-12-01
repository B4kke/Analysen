"""Conservative OCR-based column context around one exact IIIF anchor.

This is a bounded *context* segmenter, not a full-article reconstruction.
It returns one column-local excerpt when enough positioned OCR lines agree.
Unrelated page regions, photographs and text across columns are excluded.
"""

from dataclasses import dataclass
from statistics import median
from collections.abc import Sequence
from typing import Protocol


class WordBox(Protocol):
    x: int
    y: int
    w: int
    h: int


@dataclass(frozen=True)
class _Line:
    x0: int
    y0: int
    x1: int
    y1: int

    @property
    def center_y(self) -> float:
        return (self.y0 + self.y1) / 2

    @property
    def width(self) -> int:
        return self.x1 - self.x0


def _distance_to_box(box: _Line, other: _Line) -> tuple[int, int]:
    return (
        max(0, max(box.x0, other.x0) - min(box.x1, other.x1)),
        max(0, max(box.y0, other.y0) - min(box.y1, other.y1)),
    )


def find_local_column_context(
    words: Sequence[WordBox],
    anchor: tuple[int, int, int, int],
    *,
    page_width: int,
    page_height: int,
    max_lines: int = 14,
) -> tuple[int, int, int, int] | None:
    """Return a local multi-line xywh rectangle or None.

    The IIIF anchor is the authoritative seed; OCR positions only enlarge the
    excerpt when several nearby rows agree on a fixed horizontal corridor.
    A large vertical gap, column boundary or underspecified layout fails
    back to the caller's original anchor-only crop.
    """
    if page_width <= 0 or page_height <= 0 or max_lines < 3:
        return None
    ax, ay, aw, ah = anchor
    if min(aw, ah) <= 0 or ax < 0 or ay < 0:
        return None
    if ax + aw > page_width or ay + ah > page_height:
        return None
    if len(words) < 3:
        return None
    anchor_center_x = ax + aw / 2
    anchor_center_y = ay + ah / 2
    nearby = [
        word for word in words[:30_000]
        if word.h > 0 and word.w > 0
        and word.x >= 0 and word.y >= 0
        and word.x + word.w <= page_width
        and word.y + word.h <= page_height
        and abs(word.x + word.w / 2 - anchor_center_x) < page_width * 0.23
        and abs(word.y + word.h / 2 - anchor_center_y) < page_height * 0.25
    ]
    if len(nearby) < 3:
        return None
    line_h = max(5.0, float(median([word.h for word in nearby])))
    # Stable row grouping by vertical centers, followed by horizontal runs.
    ordered = sorted(nearby, key=lambda word: (word.y + word.h / 2, word.x))
    rows: list[list[WordBox]] = []
    centers: list[float] = []
    for word in ordered:
        yc = word.y + word.h / 2
        if rows and abs(yc - centers[-1]) <= line_h * 0.55:
            n = len(rows[-1])
            rows[-1].append(word)
            centers[-1] = (centers[-1] * n + yc) / (n + 1)
        else:
            rows.append([word])
            centers.append(yc)

    candidates: list[_Line] = []
    gap_limit = max(14.0, line_h * 3.0)
    for row in rows:
        sorted_words = sorted(row, key=lambda w: w.x)
        runs: list[list[WordBox]] = []
        for word in sorted_words:
            if runs and word.x - max(w.x + w.w for w in runs[-1]) <= gap_limit:
                runs[-1].append(word)
            else:
                runs.append([word])
        for run in runs:
            x0 = min(w.x for w in run)
            x1 = max(w.x + w.w for w in run)
            if x1 - x0 > page_width * 0.4:
                continue
            candidates.append(_Line(
                x0=x0,
                y0=min(w.y for w in run),
                x1=x1,
                y1=max(w.y + w.h for w in run),
            ))
    if not candidates:
        return None

    seed_box = _Line(ax, ay, ax + aw, ay + ah)
    candidates.sort(key=lambda line: line.center_y)
    scored = [
        (
            _distance_to_box(line, seed_box)[0] / line_h
            + _distance_to_box(line, seed_box)[1] / line_h,
            i,
        )
        for i, line in enumerate(candidates)
    ]
    score, index = min(scored)
    if score > 2.0:
        return None
    accepted = [candidates[index]]
    corridor_radius = min(
        page_width * 0.19,
        max(aw * 2.0, line_h * 8.0),
    )
    corridor_left = anchor_center_x - corridor_radius
    corridor_right = anchor_center_x + corridor_radius
    # Independently walk up/down; a distant line can never bridge gaps.
    for direction in (-1, 1):
        current = candidates[index]
        accepted_in_direction = 0
        index_next = index + direction
        while 0 <= index_next < len(candidates) and len(accepted) < max_lines:
            line = candidates[index_next]
            index_next += direction
            if line.x1 <= corridor_left or line.x0 >= corridor_right:
                continue  # same vertical line, other column
            gap = (
                current.y0 - line.y1 if direction < 0
                else line.y0 - current.y1
            )
            if gap < -line_h:
                continue  # overlapping OCR runs on the same row
            if gap > line_h * 2.4:
                break  # paragraph/article boundary
            overlap = min(current.x1, line.x1) - max(current.x0, line.x0)
            if overlap <= 0:
                break
            if overlap / max(1, min(current.width, line.width)) < 0.25:
                break
            accepted.append(line)
            current = line
            accepted_in_direction += 1
            if accepted_in_direction >= max_lines // 2:
                break

    if len(accepted) < 3:
        return None
    x0 = max(0, int(min([ax] + [line.x0 for line in accepted]) - line_h))
    y0 = max(0, int(min([ay] + [line.y0 for line in accepted]) - line_h))
    x1 = min(page_width, int(max([ax + aw] + [line.x1 for line in accepted]) + line_h))
    y1 = min(page_height, int(max([ay + ah] + [line.y1 for line in accepted]) + line_h))
    if x1 - x0 > page_width * 0.43 or y1 - y0 > page_height * 0.4:
        return None
    return x0, y0, x1 - x0, y1 - y0
