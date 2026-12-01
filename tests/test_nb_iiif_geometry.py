from apps.api.app.services.nb_iiif_geometry import (
    CanvasGeometry,
    manifest_canvas_geometry,
    project_anchors,
)


ITEM = "937826f97d8d9b80491d69c40f9753a2"
URN = "URN:NBN:no-nb_digavis_oplandenesavis_null_null_18810404_10_40_1-1_001_null"
CANVAS = f"https://api.nb.no/catalog/v1/iiif/{ITEM}/canvas/{URN}"


def test_exact_manifest_canvas_and_rational_downsample():
    data = {
        "sequences": [{"canvases": [
            {"@id": CANVAS, "width": 4000, "height": 6000},
            {"@id": CANVAS.replace(ITEM, "f" * 32), "width": 1000, "height": 2000},
        ]}],
    }
    geometry = manifest_canvas_geometry(data, item_id=ITEM, page_urn=URN)
    assert geometry == CanvasGeometry(width=4000, height=6000)
    assert project_anchors(
        ["xywh=101,203,41,17"], canvas=geometry,
        image_width=1000, image_height=1500,
    ) == ["xywh=25,50,11,5"]


def test_projection_rejects_guessed_or_outside_coordinates():
    canvas = CanvasGeometry(4000, 6000)
    assert project_anchors(
        ["xywh=4000,10,20,20", "invalid", "xywh=20,20,10,10"],
        canvas=canvas, image_width=1000, image_height=1500,
    ) == ["xywh=5,5,3,3"]
    assert project_anchors(
        ["xywh=10,10,10,10"], canvas=canvas,
        image_width=4500, image_height=1500,
    ) == []


def test_manifest_rejects_foreign_ambiguous_and_missing_dimensions():
    good = {"items": [{"id": CANVAS, "width": 3000, "height": 5000}]}
    assert manifest_canvas_geometry(good, item_id=ITEM, page_urn=URN) == CanvasGeometry(3000, 5000)
    assert manifest_canvas_geometry(good, item_id="f" * 32, page_urn=URN) is None
    duplicated = {"items": good["items"] * 2}
    assert manifest_canvas_geometry(duplicated, item_id=ITEM, page_urn=URN) is None
    boolean_dimension = {"items": [{"id": CANVAS, "width": True, "height": 5000}]}
    assert manifest_canvas_geometry(boolean_dimension, item_id=ITEM, page_urn=URN) is None


def test_manifest_rejects_malformed_collection_types():
    for bad in (
        {"sequences": None},
        {"sequences": {"canvases": []}},
        {"sequences": [{"canvases": None}]},
        {"items": None},
        {"items": {"id": CANVAS, "width": 10, "height": 10}},
    ):
        assert manifest_canvas_geometry(bad, item_id=ITEM, page_urn=URN) is None
