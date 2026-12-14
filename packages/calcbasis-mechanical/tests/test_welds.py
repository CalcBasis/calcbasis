import math

import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def _seg(x1, y1, x2, y2):
    return {"x1": f"{x1} mm", "y1": f"{y1} mm", "x2": f"{x2} mm", "y2": f"{y2} mm"}


L_SHAPE = [_seg(0, 0, 80, 0), _seg(0, 0, 0, 150), _seg(80, 0, 110, 40)]


def test_fillet_throat_is_symmetric_in_the_legs_and_declares_the_equal_leg_default():
    base = {"weld_length": "120 mm", "end_condition": "full_size_ends"}
    a = _values(api.run_calculation("mechanical/W-01", {**base, "leg_size": "8 mm", "second_leg_size": "5 mm"}))
    b = _values(api.run_calculation("mechanical/W-01", {**base, "leg_size": "5 mm", "second_leg_size": "8 mm"}))
    assert a["throat_thickness"] == pytest.approx(b["throat_thickness"], rel=1e-15)
    assert a["throat_thickness"] < 5.0
    equal = api.run_calculation("mechanical/W-01", {**base, "leg_size": "6 mm"})
    assert [d["param"] for d in equal["defaults_used"]] == ["second_leg_size"]
    assert _values(equal)["throat_thickness"] == pytest.approx(6 / math.sqrt(2))


def test_group_properties_do_not_depend_on_origin_direction_or_subdivision():
    base = _values(api.run_calculation("mechanical/W-02", {"segments": L_SHAPE}))
    shifted = [_seg(80 + 500, 0 - 300, 0 + 500, 0 - 300)]  # first run reversed and moved
    shifted += [_seg(0 + 500, 0 - 300, 0 + 500, 60 - 300), _seg(0 + 500, 60 - 300, 0 + 500, 150 - 300)]  # split in two
    shifted += [_seg(80 + 500, 0 - 300, 110 + 500, 40 - 300)]
    moved = _values(api.run_calculation("mechanical/W-02", {"segments": shifted}))
    for name in ("total_length", "unit_inertia_x", "unit_inertia_y", "unit_product_of_inertia", "unit_polar_inertia"):
        assert moved[name] == pytest.approx(base[name], rel=1e-10)
    assert moved["centroid_x"] == pytest.approx(base["centroid_x"] + 500)
    assert moved["centroid_y"] == pytest.approx(base["centroid_y"] - 300)


def test_group_properties_rotate_like_a_tensor():
    base = _values(api.run_calculation("mechanical/W-02", {"segments": L_SHAPE}))
    # Rotate the layout by 90°: (x, y) -> (-y, x). Ix and Iy swap, Ixy changes sign.
    rotated = [
        {
            "x1": f"{-float(s['y1'].split()[0])} mm",
            "y1": s["x1"],
            "x2": f"{-float(s['y2'].split()[0])} mm",
            "y2": s["x2"],
        }
        for s in L_SHAPE
    ]
    turned = _values(api.run_calculation("mechanical/W-02", {"segments": rotated}))
    assert turned["unit_inertia_x"] == pytest.approx(base["unit_inertia_y"], rel=1e-10)
    assert turned["unit_inertia_y"] == pytest.approx(base["unit_inertia_x"], rel=1e-10)
    assert turned["unit_product_of_inertia"] == pytest.approx(-base["unit_product_of_inertia"], rel=1e-10)


def test_duplicate_segment_warns():
    result = api.run_calculation("mechanical/W-02", {"segments": [_seg(0, 0, 100, 0), _seg(100, 0, 0, 0)]})
    assert "duplicate_segment" in [w["code"] for w in result["warnings"]]


LOAD = {
    "throat_thickness": "6 mm",
    "force_x": "4 kN",
    "force_y": "-12 kN",
    "force_z": "9 kN",
    "moment_x": "500 N*m",
    "moment_y": "-300 N*m",
    "moment_z": "200 N*m",
    "load_point_x": "120 mm",
    "load_point_y": "60 mm",
    "load_point_z": "40 mm",
}


def test_weld_stress_field_is_in_equilibrium_with_the_applied_load():
    """Integrate the stress field the calculation implies and compare with the applied force and moment."""
    from calcbasis.model import Context
    from calcbasis_mechanical.welds import w03_group_stress as w03
    from calcbasis_mechanical.welds._group import line_group

    segments = [{k: float(v.split()[0]) for k, v in s.items()} for s in L_SHAPE]
    out = _values(api.run_calculation("mechanical/W-03", {"segments": L_SHAPE, **LOAD}))
    group = line_group(segments, w03.CALC_ID, Context())
    throat, area, polar = 6.0, out["weld_area"], out["polar_inertia"]
    mx, my, mz = (out[f"moment_{axis}_at_centroid"] * 1000.0 for axis in "xyz")
    det = out["inertia_x"] * out["inertia_y"] - out["product_of_inertia"] ** 2
    grad_x = -(my * out["inertia_x"] + mx * out["product_of_inertia"]) / det
    grad_y = (mx * out["inertia_y"] + my * out["product_of_inertia"]) / det

    total = [0.0] * 6  # Fx, Fy, Fz, Mx, My, Mz about the centroid
    steps = 2000
    for seg in segments:
        length = math.hypot(seg["x2"] - seg["x1"], seg["y2"] - seg["y1"])
        for i in range(steps):
            t = (i + 0.5) / steps
            x = seg["x1"] + t * (seg["x2"] - seg["x1"]) - group.cx
            y = seg["y1"] + t * (seg["y2"] - seg["y1"]) - group.cy
            d_area = throat * length / steps
            tau_x = 4000.0 / area - mz * y / polar
            tau_y = -12000.0 / area + mz * x / polar
            sigma = 9000.0 / area + grad_x * x + grad_y * y
            total[0] += tau_x * d_area
            total[1] += tau_y * d_area
            total[2] += sigma * d_area
            total[3] += y * sigma * d_area
            total[4] += -x * sigma * d_area
            total[5] += (x * tau_y - y * tau_x) * d_area
    assert total[0] == pytest.approx(4000.0, rel=1e-9)
    assert total[1] == pytest.approx(-12000.0, rel=1e-9)
    assert total[2] == pytest.approx(9000.0, rel=1e-9)
    assert total[3] == pytest.approx(mx, rel=1e-6)
    assert total[4] == pytest.approx(my, rel=1e-6)
    assert total[5] == pytest.approx(mz, rel=1e-6)
    # r × F for the offset load point, checked by hand: r = (120 − cx, 60 − cy, 40)
    rx, ry, rz = 120.0 - group.cx, 60.0 - group.cy, 40.0
    assert mx == pytest.approx(500e3 + ry * 9000.0 - rz * -12000.0)
    assert my == pytest.approx(-300e3 + rz * 4000.0 - rx * 9000.0)
    assert mz == pytest.approx(200e3 + rx * -12000.0 - ry * 4000.0)


def test_weld_stress_scales_with_load_and_inversely_with_throat():
    base = _values(api.run_calculation("mechanical/W-03", {"segments": L_SHAPE, **LOAD}))
    thick = _values(api.run_calculation("mechanical/W-03", {"segments": L_SHAPE, **LOAD, "throat_thickness": "12 mm"}))
    assert thick["max_stress"] == pytest.approx(base["max_stress"] / 2.0, rel=1e-12)
    assert thick["max_force_per_length"] == pytest.approx(base["max_force_per_length"], rel=1e-12)


def test_load_point_defaults_are_declared_only_when_forces_act():
    segments = [_seg(0, 0, 100, 0), _seg(0, 50, 100, 50)]
    forced = api.run_calculation(
        "mechanical/W-03", {"segments": segments, "throat_thickness": "5 mm", "force_x": "5 kN"}
    )
    assert [d["param"] for d in forced["defaults_used"]] == ["load_point_x", "load_point_y", "load_point_z"]
    pure = api.run_calculation(
        "mechanical/W-03", {"segments": segments, "throat_thickness": "5 mm", "moment_z": "1 kN*m"}
    )
    assert pure["status"] == "ok" and pure["defaults_used"] == []


def test_collinear_weld_takes_in_plane_moment_but_not_bending_about_its_axis():
    line = [_seg(0, 0, 60, 80)]
    ok = api.run_calculation("mechanical/W-03", {"segments": line, "throat_thickness": "5 mm", "moment_z": "100 N*m"})
    assert ok["status"] == "ok"
    # Out-of-plane load applied off the weld line bends the joint about the line: refused.
    bad = api.run_calculation(
        "mechanical/W-03",
        {
            "segments": line,
            "throat_thickness": "5 mm",
            "force_z": "1 kN",
            "load_point_x": "0 mm",
            "load_point_y": "80 mm",
        },
    )
    assert bad["status"] == "error" and bad["error"]["code"] == "out_of_scope" and bad["error"]["hint"]
    # The same load applied on the line (but off-centre) is fine.
    on_line = api.run_calculation(
        "mechanical/W-03",
        {
            "segments": line,
            "throat_thickness": "5 mm",
            "force_z": "1 kN",
            "load_point_x": "45 mm",
            "load_point_y": "60 mm",
        },
    )
    assert on_line["status"] == "ok"
    # centroid (30, 40); load 25 mm further along the line; I = 5·100³/12
    expected = 1000.0 / 500.0 + 1000.0 * 25.0 * 50.0 / (5.0 * 100.0**3 / 12.0)
    assert _values(on_line)["max_stress"] == pytest.approx(expected, rel=1e-9)
    assert _values(on_line)["location_x"] == pytest.approx(60.0)
