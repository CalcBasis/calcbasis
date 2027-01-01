import dataclasses
import json
import math
import sys

import pytest
from calcbasis import (
    CalcError,
    Calculation,
    Check,
    Output,
    Param,
    PlannedCalculation,
    Registry,
    Source,
    api,
    run,
    units,
)
from calcbasis.model import LazyCalculation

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
        formula=lambda v, ctx: {"x": {}["missing"]},
    )
    reg.register(broken)
    result = api.run_calculation("test/broken", {}, registry=reg)
    assert result["error"]["code"] == "internal_error" and "Traceback" not in json.dumps(result)


@pytest.mark.parametrize(
    ("formula", "kind"),
    [
        (lambda v, ctx: {"x": 1 / 0}, "ZeroDivisionError"),
        (lambda v, ctx: {"x": math.exp(1.0e6)}, "OverflowError"),
        (lambda v, ctx: {"x": 10.0**400}, "OverflowError"),
        (lambda v, ctx: {"x": math.sqrt(-1.0)}, "ValueError"),
        (lambda v, ctx: {"x": math.log(0.0)}, "ValueError"),
        (lambda v, ctx: {"x": math.acos(2.0)}, "ValueError"),
        (lambda v, ctx: {"x": math.log(-1.0)}, "ValueError"),
        (lambda v, ctx: {"x": math.acosh(0.0)}, "ValueError"),
        (lambda v, ctx: {"x": math.atanh(2.0)}, "ValueError"),
        (lambda v, ctx: {"x": math.pow(-8.0, 0.5)}, "ValueError"),
        (lambda v, ctx: {"x": (-8.0) ** 0.5}, "ComplexResult"),
        (lambda v, ctx: {"x": 1.0 if (-8.0) ** 0.5 > 1.0 else 0.0}, "ComplexResult"),
    ],
)
def test_arithmetic_breakdown_is_a_marked_refusal(reg, formula, kind):
    """A formula that divides by zero, overflows or leaves the real numbers refuses; it is not an internal error."""
    calc = Calculation(
        id="test/breaks", name="Breaks", version="1.0.0", summary="Breaks down.", inputs=(),
        outputs=(Output("x", "x"),), sources=(SRC,), formula=formula,
    )  # fmt: skip
    reg.register(calc)
    error = api.run_calculation("test/breaks", {}, registry=reg)["error"]
    assert error["code"] == "out_of_scope" and error["details"] == {"numeric_failure": kind}
    assert "No result is returned" in error["message"] and error["hint"]


@pytest.mark.parametrize("exc", [ValueError("bad row"), TypeError("unsupported operand"), IndexError("list")])
def test_other_formula_errors_stay_internal(reg, exc):
    def formula(v, ctx):
        raise exc

    calc = Calculation(
        id="test/defect", name="Defect", version="1.0.0", summary="Has a defect.", inputs=(),
        outputs=(Output("x", "x"),), sources=(SRC,), formula=formula,
    )  # fmt: skip
    reg.register(calc)
    assert api.run_calculation("test/defect", {}, registry=reg)["error"]["code"] == "internal_error"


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


def _polyline():
    return Calculation(
        id="test/polyline",
        name="Polyline length",
        version="1.0.0",
        summary="Total length of straight runs.",
        inputs=(
            Param(
                "runs",
                "Straight runs.",
                kind="table",
                fields=(
                    Param("dx", "Run in x.", unit="mm", hard_min=-1000.0, hard_max=1000.0, soft_max=500.0),
                    Param("dy", "Run in y.", unit="mm", default=0.0, default_reason="Horizontal unless stated."),
                ),
                max_rows=3,
            ),
        ),
        outputs=(Output("length", "Length.", "mm"),),
        sources=(SRC,),
        formula=lambda v, ctx: {"length": sum((r["dx"] ** 2 + r["dy"] ** 2) ** 0.5 for r in v["runs"])},
    )


@pytest.fixture
def table_reg():
    registry = Registry()
    registry.register(_polyline())
    return registry


def test_table_rows_are_converted_echoed_and_hashed(table_reg):
    first = run("test/polyline", {"runs": [{"dx": "3 cm", "dy": "40 mm"}, {"dx": "10 mm"}]}, registry=table_reg)
    assert first["results"]["length"]["value"] == pytest.approx(60.0)
    assert first["inputs"]["runs"] == {
        "value": [{"dx": 30.0, "dy": 40.0}, {"dx": 10.0, "dy": 0.0}],
        "units": {"dx": "mm", "dy": "mm"},
    }
    same = run("test/polyline", {"runs": [{"dx": "30 mm", "dy": "4 cm"}, {"dx": "1 cm"}]}, registry=table_reg)
    other = run("test/polyline", {"runs": [{"dx": "30 mm", "dy": "4 cm"}, {"dx": "11 mm"}]}, registry=table_reg)
    assert first["result_hash"] == same["result_hash"] != other["result_hash"]
    described = table_reg.get("test/polyline").describe()["inputs"][0]
    assert described["kind"] == "table" and [f["name"] for f in described["row_fields"]] == ["dx", "dy"]
    json.dumps(first)


@pytest.mark.parametrize(
    ("rows", "code", "fragment"),
    [
        ({"dx": "3 mm"}, "invalid_value", "list of objects"),
        ([], "invalid_value", "0 row(s)"),
        ([{"dx": "1 mm"}] * 4, "invalid_value", "4 row(s)"),
        ([{"dx": 3}], "missing_unit", "runs[0].dx"),
        ([{"dx": "3 mm"}, {"dy": "1 mm"}], "missing_input", "runs[1]"),
        ([{"dx": "3 mm", "dz": "1 mm"}], "unknown_input", "dz"),
        ([{"dx": "3 mm"}, {"dx": "2 m"}], "out_of_scope", "runs[1].dx"),
        ([{"dx": "3 kg"}], "wrong_dimension", "runs[0].dx"),
    ],
)
def test_table_errors_name_the_row(table_reg, rows, code, fragment):
    with pytest.raises(CalcError) as exc:
        run("test/polyline", {"runs": rows}, registry=table_reg)
    assert exc.value.code == code and fragment in exc.value.message


def test_table_soft_limit_warns_per_row(table_reg):
    result = run("test/polyline", {"runs": [{"dx": "1 mm"}, {"dx": "600 mm"}]}, registry=table_reg)
    assert [w["code"] for w in result["warnings"]] == ["outside_recommended_range"]
    assert "runs[1].dx" in result["warnings"][0]["message"]


def test_percent_inputs_need_an_explicit_unit():
    assert units.to_canonical("0.2 %", "percent", param="c")[0] == pytest.approx(0.2)
    assert units.to_canonical({"value": 0.002, "unit": "1"}, "percent", param="c")[0] == pytest.approx(0.2)
    with pytest.raises(CalcError) as exc:
        units.to_canonical(0.2, "percent", param="c")
    assert exc.value.code == "missing_unit"
    assert units.to_canonical(0.2, "1", param="c")[0] == 0.2


@pytest.mark.parametrize("unit", ["rpm", "1/min", "min**-1", "r/min", "rev/min", "turn/min"])
def test_a_speed_per_minute_means_revolutions(unit):
    assert units.convert(1500.0, unit, "rpm") == pytest.approx(1500.0)
    assert units.to_canonical(f"1500 {unit}", "rpm", param="speed")[0] == pytest.approx(1500.0)


def test_other_ways_to_write_a_speed():
    assert units.convert(25.0, "Hz", "rpm") == pytest.approx(1500.0)
    assert units.convert(25.0, "1/s", "rpm") == pytest.approx(1500.0)
    assert units.convert(1500.0, "rpm", "Hz") == pytest.approx(25.0)
    assert units.convert(1500.0, "rpm", "1/min") == pytest.approx(1500.0)
    assert units.convert(100.0, "rad/s", "rpm") == pytest.approx(954.929658551)
    assert units.convert(1500.0, "rpm", "rad/s") == pytest.approx(157.079632679)
    assert units.convert(50.0, "Hz", "1/min") == pytest.approx(3000.0)


def test_angular_frequency_and_frequency_differ_by_two_pi():
    assert units.convert(10.0, "rad/s", "Hz") == pytest.approx(1.59154943092)
    assert units.convert(10.0, "Hz", "rad/s") == pytest.approx(62.8318530718)
    assert units.convert(1.0, "kHz", "rad/s") == pytest.approx(6283.18530718)
    assert units.convert(360.0, "deg/s", "Hz") == pytest.approx(1.0)
    assert units.to_canonical("10 rad/s", "Hz", param="frequency")[0] == pytest.approx(1.59154943092)
    # Whole cycles on both sides, or 1/s next to rad/s: nothing to convert.
    assert units.convert(10.0, "1/s", "Hz") == pytest.approx(10.0)
    assert units.convert(600.0, "1/min", "Hz") == pytest.approx(10.0)
    assert units.convert(10.0, "1/s", "rad/s") == pytest.approx(10.0)


def test_offset_temperatures_and_hydrogen_alias_convert():
    assert units.convert(100.0, "degC", "degF") == pytest.approx(212.0)
    assert units.convert(5.0, "ml/100g", "cm**3/kg") == pytest.approx(50.0)


@pytest.mark.parametrize(
    "text", ["28 cm3/rev", "28 cc/rev", "28 cm**3/rev", "28 cm³/r", "28 mL/revolution", "28 cm**3/turn", "28 cm**3"]
)
def test_displacement_per_revolution_is_the_volume(text):
    assert units.to_canonical(text, "cm**3/rev", param="d")[0] == pytest.approx(28.0)


@pytest.mark.parametrize("text", ["0.2 mm/rev", "0.2 mm/r", "0.2 mm/turn", "0.2 mm/tooth", "0.2 mm/z", "0.2 mm"])
def test_feed_per_revolution_or_tooth_is_a_length(text):
    assert units.to_canonical(text, "mm", param="f")[0] == pytest.approx(0.2)


def test_shop_unit_spellings():
    assert units.convert(1.0, "ipr", "mm") == pytest.approx(25.4)
    assert units.convert(0.01, "in/rev", "mm") == pytest.approx(0.254)
    assert units.convert(100.0, "sfm", "m/min") == pytest.approx(30.48)
    assert units.convert(10.0, "ipm", "mm/min") == pytest.approx(254.0)


def test_hydraulic_unit_spellings():
    assert units.convert(1.0, "in3/rev", "cm**3/rev") == pytest.approx(16.387064)
    assert units.convert(1.0, "gpm", "L/min") == pytest.approx(3.785411784)
    assert units.convert(1.0, "lpm", "L/min") == pytest.approx(1.0)
    assert units.convert(1.0, "cfm", "L/min") == pytest.approx(28.316846592)
    # Only a volume per revolution is read that way; an angular speed keeps its meaning.
    assert units.dimensionality("N*m/rad") == units.dimensionality("N*m")


@pytest.mark.parametrize(
    "text", ["1500 rpm", "1500 r/min", "1500 1/min", "1500 min^-1", "1500 min-1", "25 1/s", "25 Hz"]
)
def test_shaft_speed_counts_revolutions(text):
    assert units.to_canonical(text, "rpm", param="n")[0] == pytest.approx(1500.0)


def test_angular_speed_and_cycle_rates_keep_their_meaning():
    assert units.to_canonical("157.07963 rad/s", "rpm", param="n")[0] == pytest.approx(1500.0)
    assert units.to_canonical("30 rpm", "1/min", param="n")[0] == pytest.approx(30.0)
    assert units.to_canonical("0.5 1/s", "1/min", param="n")[0] == pytest.approx(30.0)


def test_ping_fingerprint_changes_when_the_catalog_changes(reg):
    before = api.ping(reg)
    assert before["calculations"] == 1 and len(before["catalog_fingerprint"]) == 16
    assert api.ping(reg) == before
    reg.register(_rect(version="1.1.0", factor=2.0))
    assert api.ping(reg)["catalog_fingerprint"] != before["catalog_fingerprint"]


def test_planned_entries_are_hidden_from_callers(reg):
    reg.register_planned(
        PlannedCalculation(
            id="test/rect-pro", name="Rectangle, advanced", tier="cloud", summary="More.", methods=("Geometry.",)
        )
    )
    assert [p.id for p in reg.planned()] == ["test/rect-pro"]  # still there for the catalog files
    found = api.search_calculations("rectangle advanced", registry=reg)
    assert [c["id"] for c in found["calculations"]] == ["test/rect"]
    assert found["total_available"] == 1 and "total_planned" not in found
    assert "test/rect-pro" not in str(api.search_calculations("", registry=reg))
    for answer in (
        api.describe_calculation("test/rect-pro", registry=reg),
        api.run_calculation("test/rect-pro", {"width": "1 mm"}, registry=reg),
    ):
        assert answer["status"] == "error" and answer["error"]["code"] == "unknown_calculation"
        assert "cloud" not in str(answer) and "planned" not in str(answer)
    assert api.ping(reg)["calculations"] == 1
    # A planned entry for an id that can already be run is ignored, whichever is registered first.
    reg.register_planned(PlannedCalculation(id="test/rect", name="x", tier="cloud", summary="x"))
    assert [p.id for p in reg.planned()] == ["test/rect-pro"]


def test_a_real_calculation_takes_the_place_of_its_planned_entry(reg):
    reg.register_planned(PlannedCalculation(id="test/later", name="Later", tier="cloud", summary="Soon."))
    with pytest.raises(ValueError):
        reg.register_planned(PlannedCalculation(id="test/later", name="Later", tier="cloud", summary="Soon."))
    released = dataclasses.replace(_rect("1.0.0"), id="test/later")
    reg.register(released)
    assert reg.planned() == [] and "test/later" in reg.ids()
    assert api.describe_calculation("test/later", registry=reg)["status"] == "ok"


def test_all_input_problems_are_reported_at_once(reg):
    # a wrong type, a misspelt name and a missing required input in one call
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": [1, 2], "heigth": "5 mm"}, registry=reg)
    err = exc.value
    codes = [p["code"] for p in err.details["problems"]]
    assert codes == ["unknown_input", "invalid_value", "missing_input"]
    assert err.code == "unknown_input" and "3 problems" in err.message
    assert err.details["missing"] == ["height"] and err.details["unknown"] == ["heigth"]
    # a single problem keeps its own error, unchanged
    with pytest.raises(CalcError) as exc:
        run("test/rect", {"width": [1, 2], "height": "5 mm"}, registry=reg)
    assert "problems" not in exc.value.details


def test_a_choice_in_another_case_is_understood_if_only_one_fits():
    from calcbasis.runner import _same_choice

    assert _same_choice(" steel ", ("Steel", "Aluminium")) == "Steel"
    assert _same_choice("m", ("M", "m")) == "m"
    assert _same_choice("Kn", ("kN", "KN")) == "Kn"  # two fit: refused as before
    assert _same_choice("brass", ("Steel", "Aluminium")) == "brass"
    assert _same_choice(3, ("3",)) == 3


def test_a_choice_with_other_spaces_or_brackets_is_understood():
    from calcbasis.runner import _close_choices, _same_choice

    grades = ("20", "Q345R", "20 (GB/T 9948)", "20 (GB/T 6479)", "S30408 (GB/T 14976)", "GB/SA516Gr485")
    for given in ("20(GB/T9948)", "20 GB/T 9948", "20（GB/T 9948）", "20 (gb/t 9948)"):
        assert _same_choice(given, grades) == "20 (GB/T 9948)"
    assert _same_choice("GB/SA-516 Gr 485", grades) == "GB/SA516Gr485"
    # What could mean another choice is not guessed.
    assert _same_choice("Q345R (normalised)", grades) == "Q345R (normalised)"
    assert _same_choice("12", ("1-2", "3-4")) == "12"
    assert _same_choice("1_2", ("1-2", "3-4")) == "1-2"
    assert _same_choice("5", ("-5", "-10")) == "5"
    assert _same_choice("a b", ("a-b", "a_b")) == "a b"
    assert _same_choice("", ("()", "a")) == ""
    # The refusal names the grade without its addition first.
    assert _close_choices("Q345R (normalised)", grades)[0] == "Q345R"
    assert _close_choices("q345", grades)[0] == "Q345R"


def test_long_choice_lists_are_shortened_and_suggest_close_names():
    cities = tuple(f"Town {i:03d}" for i in range(300)) + ("North Harbour", "South Harbour")
    calc = dataclasses.replace(
        _rect(),
        inputs=(Param("city", "City.", kind="choice", choices=cities),),
        checks=(),
        formula=lambda v, ctx: {"area": 1.0},
    )
    registry = Registry()
    registry.register(calc)
    described = calc.inputs[0].to_dict()
    assert described["choices"] == list(cities[:12])
    assert described["choices_total"] == 302
    assert run("test/rect", {"city": "South Harbour"}, registry=registry)["results"]["area"]["value"] == 1.0
    for given, first in (
        ("Harbour", "North Harbour"),
        ("Harbour South", "South Harbour"),
        ("Sout Harbor", "South Harbour"),
    ):
        with pytest.raises(CalcError) as exc:
            run("test/rect", {"city": given}, registry=registry)
        assert exc.value.code == "invalid_value"
        assert exc.value.details["closest"][0] == first
        assert "Town 200" not in str(exc.value)
    for given in (5, "", "zzz"):
        with pytest.raises(CalcError) as exc:
            run("test/rect", {"city": given}, registry=registry)
        assert exc.value.details["closest"] == []
        assert "Examples: Town 000" in str(exc.value)


LAZY_MODULE = """
from calcbasis import Calculation, Output, Param, Source, register

register(
    Calculation(
        id="lazytest/double",
        name="Twice a length",
        version="1.0.0",
        summary="Doubles a length.",
        inputs=(Param("a", "Length", "mm"),),
        outputs=(Output("b", "Twice the length", "mm"),),
        formula=lambda v, ctx: {"b": 2 * v["a"]},
        sources=(Source("Own derivation", "own_derivation"),),
        keywords=("doubling",),
    )
)
"""


def test_a_lazy_calculation_is_imported_when_it_is_used(tmp_path, monkeypatch):
    (tmp_path / "lazy_double.py").write_text(LAZY_MODULE, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    registry = Registry()
    monkeypatch.setattr("calcbasis.registry.default_registry", registry)
    entry = LazyCalculation(
        id="lazytest/double",
        name="Twice a length",
        version="1.0.0",
        tier="open",
        summary="Doubles a length.",
        module="lazy_double",
        methods=("Own derivation",),
        keywords=("doubling",),
    )
    registry.register_lazy(entry)
    with pytest.raises(ValueError, match="already registered"):
        registry.register_lazy(entry)
    listed = api.search_calculations("doubling", registry=registry)["calculations"]
    assert [c["id"] for c in listed] == ["lazytest/double"]
    assert "lazy_double" not in sys.modules

    done = api.run_calculation("lazytest/double", {"a": "3 mm"}, registry=registry)
    assert done["status"] == "ok"
    assert "lazy_double" in sys.modules
    sys.modules.pop("lazy_double")
    assert LazyCalculation.of(registry.get("lazytest/double"), "lazy_double") == entry
    assert api.search_calculations("doubling", registry=registry)["calculations"] == listed


def test_a_lazy_entry_whose_module_lacks_the_calculation_is_a_defect():
    registry = Registry()
    registry.register_lazy(
        LazyCalculation(id="lazytest/none", name="x", version="1.0.0", tier="open", summary="x", module="json")
    )
    assert api.describe_calculation("lazytest/none", registry=registry)["error"]["code"] == "internal_error"


@pytest.mark.parametrize("kind", ["integer", "int", "number", ""])
def test_unknown_param_kind_is_refused(kind):
    # An unknown kind used to skip the range and whole number checks without a message (errata E-0019 to E-0021).
    with pytest.raises(ValueError, match="unknown kind"):
        Param("stages", "Number of stages.", kind=kind, hard_min=1, hard_max=6)


def _ratio():
    return Calculation(
        id="test/ratio",
        name="Load over capacity",
        version="1.0.0",
        summary="Utilization of a bar.",
        inputs=(
            Param("load", "Load.", unit="kN"),
            Param("width", "Width.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
        ),
        checks=(Check("stocky", "hard", "the bar is too slender", lambda v: 100.0 / v["width"] <= 50.0),),
        outputs=(Output("utilization", "Load over capacity.", "1"), Output("margin", "Capacity minus load.", "kN")),
        sources=(SRC,),
        formula=lambda v, ctx: {"utilization": v["load"] / v["width"], "margin": v["width"] - v["load"]},
    )


def test_check_that_fails_on_a_refused_value_does_not_crash():
    registry = Registry()
    registry.register(_ratio())
    with pytest.raises(CalcError) as exc:
        run("test/ratio", {"load": "1 kN", "width": "0 mm"}, registry=registry)
    assert exc.value.code == "out_of_scope"
    assert exc.value.details["violations"][0]["param"] == "width"


def test_negative_utilization_is_refused():
    registry = Registry()
    registry.register(_ratio())
    result = run("test/ratio", {"load": "30 kN", "width": "20 mm"}, registry=registry)
    assert result["results"]["utilization"]["value"] == 1.5
    assert result["results"]["margin"]["value"] == -10.0
    with pytest.raises(CalcError) as exc:
        run("test/ratio", {"load": "-1 kN", "width": "20 mm"}, registry=registry)
    assert exc.value.code == "out_of_scope"
    assert exc.value.details["violations"][0]["output"] == "utilization"
