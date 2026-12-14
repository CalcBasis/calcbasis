import json

import pytest
from calcbasis import CalcError, Calculation, Check, Output, Param, Registry, Source, api, run, units

SRC = Source(title="Test source", license_status="own_derivation")


def _rect(version="1.0.0", factor=1.0):
    return Calculation(
        id="test/rect",
        name="Rectangle area",
        version=version,
        summary="Area of a rectangle.",
        inputs=(
            Param("width", "Width.", unit="mm", hard_min=0.0, hard_min_exclusive=True, soft_max=1000.0),
            Param("height", "Height.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
            Param("fill", "Fill ratio.", default=1.0, default_reason="Solid section unless stated.", hard_max=1.0),
        ),
        checks=(
            Check("landscape", "soft", "width is smaller than height.", lambda v: v["width"] >= v["height"]),
            Check(
                "too_slender", "hard", "height must not exceed 100 × width", lambda v: v["height"] <= 100 * v["width"]
            ),
        ),
        outputs=(Output("area", "Area.", "mm**2"),),
        sources=(SRC,),
        formula=lambda v, ctx: {"area": factor * v["width"] * v["height"] * v["fill"]},
    )


@pytest.fixture
def reg():
    registry = Registry()
    registry.register(_rect())
    return registry


def test_units_are_enforced(reg):
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": 10, "height": "5 mm"}, registry=reg)
    assert exc.value.code == "missing_unit"
    assert "mm" in exc.value.hint


def test_any_compatible_unit_is_converted(reg):
    result = run("test/rect", {"width": "1 in", "height": {"value": 0.01, "unit": "m"}}, registry=reg)
    assert result["results"]["area"]["value"] == pytest.approx(254.0)
    assert result["inputs"]["width"]["given"] == {"value": 1.0, "unit": "in"}


def test_wrong_dimension_and_unknown_unit(reg):
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": "10 N", "height": "5 mm"}, registry=reg)
    assert exc.value.code == "wrong_dimension"
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": "10 foo", "height": "5 mm"}, registry=reg)
    assert exc.value.code == "unknown_unit"


def test_common_unit_spellings():
    assert units.convert(1, "Nm", "N*mm") == pytest.approx(1000.0)
    assert units.convert(1, "N/mm2", "MPa") == pytest.approx(1.0)
    assert units.convert(100, "mm2", "cm**2") == pytest.approx(1.0)


def test_non_finite_and_non_numeric_values_are_rejected(reg):
    for bad in (float("nan"), float("inf"), True, None, [1]):
        with pytest.raises(CalcError):
            run("test/rect", {"width": {"value": bad, "unit": "mm"}, "height": "5 mm"}, registry=reg)


def test_hard_limits_reject_and_soft_limits_warn(reg):
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": "-1 mm", "height": "5 mm"}, registry=reg)
    assert exc.value.code == "out_of_scope"
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": "1 mm", "height": "500 mm"}, registry=reg)
    assert exc.value.details["violations"][0]["check"] == "too_slender"
    result = run("test/rect", {"width": "2000 mm", "height": "3000 mm"}, registry=reg)
    assert [w["code"] for w in result["warnings"]] == ["outside_recommended_range", "landscape"]


def test_defaults_are_listed_with_their_reason(reg):
    result = run("test/rect", {"width": "10 mm", "height": "5 mm"}, registry=reg)
    assert result["defaults_used"] == [{"param": "fill", "value": 1.0, "reason": "Solid section unless stated."}]
    with pytest.raises(ValueError):
        Param("x", "x", default=1.0)  # a default without a reason is not allowed


def test_missing_and_unknown_inputs(reg):
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": "10 mm"}, registry=reg)
    assert exc.value.code == "missing_input" and exc.value.details["missing"] == ["height"]
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": "10 mm", "heigth": "5 mm"}, registry=reg)
    assert exc.value.code == "unknown_input" and "height" in exc.value.hint


def test_result_hash_is_deterministic_and_unit_independent(reg):
    a = run("test/rect", {"width": "10 mm", "height": "5 mm"}, registry=reg)
    b = run("test/rect", {"height": {"value": 0.5, "unit": "cm"}, "width": "1 cm"}, registry=reg)
    c = run("test/rect", {"width": "10 mm", "height": "6 mm"}, registry=reg)
    assert a["result_hash"] == b["result_hash"] != c["result_hash"]
    assert a["result_hash"].startswith("sha256:") and len(a["result_hash"]) == 71


def test_version_locking(reg):
    reg.register(_rect("1.1.0", factor=2.0))
    inputs = {"width": "10 mm", "height": "5 mm"}
    latest = run("test/rect", inputs, registry=reg)
    pinned = run("test/rect", inputs, calculation_version="1.0.0", registry=reg)
    assert latest["calculation"]["version"] == "1.1.0" and latest["results"]["area"]["value"] == 100.0
    assert pinned["calculation"]["version"] == "1.0.0" and pinned["results"]["area"]["value"] == 50.0
    assert latest["result_hash"] != pinned["result_hash"]
    with pytest.raises(CalcError) as exc:
        run("test/rect", inputs, calculation_version="9.9.9", registry=reg)
    assert exc.value.code == "version_not_available"
    assert exc.value.details["available_versions"] == ["1.0.0", "1.1.0"]
    with pytest.raises(CalcError):
        run("test/rect", inputs, engine_version="0.0.1", registry=reg)
    with pytest.raises(ValueError):
        reg.register(_rect("1.1.0"))


def test_output_units(reg):
    result = run("test/rect", {"width": "10 mm", "height": "10 mm"}, output_units={"area": "cm**2"}, registry=reg)
    assert result["results"]["area"] == {"value": pytest.approx(1.0), "unit": "cm**2", "description": "Area."}
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": "10 mm", "height": "10 mm"}, output_units={"area": "mm"}, registry=reg)
    assert exc.value.code == "wrong_dimension"
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": "10 mm", "height": "10 mm"}, output_units={"volume": "mm**3"}, registry=reg)
    assert exc.value.code == "unknown_output"


def test_api_never_raises_and_is_json_serialisable(reg):
    ok = api.run_calculation("test/rect", {"width": "10 mm", "height": "5 mm"}, registry=reg)
    bad = api.run_calculation("test/rect", {"width": 10}, registry=reg)
    unknown = api.run_calculation("test/nope", {}, registry=reg)
    described = api.describe_calculation("test/rect", registry=reg)
    json.dumps([ok, bad, unknown, described])
    assert ok["status"] == "ok" and ok["disclaimer"]
    assert bad["status"] == "error" and bad["error"]["code"] == "missing_unit"
    assert unknown["error"]["code"] == "unknown_calculation"
    assert described["inputs"][2]["default"]["reason"]
    assert api.convert_units(1, "in", "mm")["result"]["value"] == pytest.approx(25.4)
    assert api.convert_units(1, "in", "kg")["error"]["code"] == "wrong_dimension"
    assert api.dispatch("ping")["status"] == "ok"
    assert api.dispatch("nope")["error"]["code"] == "unknown_method"
    assert api.dispatch("convert_units", {"bogus": 1})["status"] == "error"


def test_formula_defects_do_not_leak(reg):
    broken = Calculation(
        id="test/broken",
        name="Broken",
        version="1.0.0",
        summary="Divides by zero.",
        inputs=(),
        outputs=(Output("x", "x"),),
        sources=(SRC,),
        formula=lambda v, ctx: {"x": 1 / 0},
    )
    reg.register(broken)
    result = api.run_calculation("test/broken", {}, registry=reg)
    assert result["error"]["code"] == "internal_error" and "Traceback" not in json.dumps(result)


def test_search(reg):
    assert reg.search("rectangle")[0]["id"] == "test/rect"
    assert reg.search("zzz") == []
    assert len(reg.search("")) == 1


def test_a_calculation_needs_a_source():
    with pytest.raises(ValueError):
        Calculation(
            id="test/nosrc", name="n", version="1", summary="s", inputs=(), outputs=(), sources=(),
            formula=lambda v, ctx: {},
        )  # fmt: skip
