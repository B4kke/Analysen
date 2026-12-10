from apps.api.app.services.nb_iiif_geometry import (
    CanvasGeometry,
    local_native_region,
    manifest_canvas_geometry,
    native_crop_on_canvas,
    project_anchors,
    translate_native_region_anchors,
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



def test_native_iiif_region_keeps_exact_canvas_offset():
    canvas = CanvasGeometry(5841, 8337)
    roi = local_native_region(
        ["xywh=1200,2800,120,30"], canvas=canvas
    )
    assert roi == (460, 2015, 1600, 1600)
    assert translate_native_region_anchors(
        ["xywh=1200,2800,120,30", "xywh=5000,5000,20,20"],
        x0=roi[0], y0=roi[1], width=roi[2], height=roi[3],
    ) == ["xywh=740,785,120,30"]


def test_native_region_rejects_unknown_canvas_and_invalid_anchor():
    canvas = CanvasGeometry(4000, 6000)
    assert local_native_region(["xywh=5000,5000,20,20"], canvas=canvas) is None
    assert local_native_region(["xywh=40,30,20,20"], canvas=canvas, max_edge=4000) is None
    assert translate_native_region_anchors(
        ["xywh=10,10,20,20"], x0=500, y0=600, width=600, height=600,
    ) == []


def test_native_crop_provenance_is_absolute_and_unambiguous():
    result = native_crop_on_canvas(
        canvas=CanvasGeometry(5841, 8337),
        origin_x=460,
        origin_y=2015,
        raster_width=1600,
        raster_height=1600,
        crop_x=740,
        crop_y=785,
        crop_width=140,
        crop_height=35,
    )
    assert result == {"x": 1200, "y": 2800, "w": 140, "h": 35}


def test_native_crop_provenance_rejects_out_of_canvas_and_bogus_offsets():
    inputs = {
        "canvas": CanvasGeometry(1000, 1000),
        "origin_x": 750,
        "origin_y": 50,
        "raster_width": 300,
        "raster_height": 300,
        "crop_x": 10,
        "crop_y": 10,
        "crop_width": 70,
        "crop_height": 40,
    }
    assert native_crop_on_canvas(**inputs) is None
    inputs["origin_x"] = 100
    inputs["crop_x"] = 250
    assert native_crop_on_canvas(**inputs) is None
    inputs["crop_x"] = True
    assert native_crop_on_canvas(**inputs) is None
