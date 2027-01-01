"""Thread sizes ("M12", "M12x1.5") as another way to write a nominal diameter."""

import pytest
from calcbasis import CalcError, Calculation, Output, Param, Registry, Source, run
from calcbasis.threads import ISO_COARSE_PITCH_MM, coarse_pitch

POSITIVE = {"hard_min": 0.0, "hard_min_exclusive": True}


@pytest.fixture
def reg():
    registry = Registry()
    common = dict(
        name="Bolt",
        version="1.0.0",
        summary="Test.",
        sources=(Source(title="Test source", license_status="own_derivation"),),
        outputs=(Output("d", "Diameter.", "mm"), Output("p", "Pitch or zero.", "mm")),
        formula=lambda v, ctx: {"d": v["diameter"], "p": v.get("pitch") or 0.0},
    )
    hole = Param("hole", "Hole diameter.", unit="mm", required=False, **POSITIVE)
    plain = Param("diameter", "Bolt diameter.", unit="mm", metric_thread=True, hard_max=100.0, **POSITIVE)
    both = Param(
        "diameter", "Bolt diameter.", unit="mm", metric_thread=True, thread_pitch_input="pitch", hard_max=100.0, **POSITIVE
    )  # fmt: skip
    pitch = Param("pitch", "Thread pitch.", unit="mm", required=False, **POSITIVE)
    registry.register(Calculation(id="test/plain", inputs=(plain, hole), **common))
    registry.register(Calculation(id="test/pitch", inputs=(pitch, both), **common))
    return registry


def values(reg, calc_id, **inputs):
    out = run(calc_id, inputs, registry=reg)["results"]
    return out["d"]["value"], out["p"]["value"]


def refusal(reg, calc_id, **inputs):
    with pytest.raises(CalcError) as exc:
        run(calc_id, inputs, registry=reg)
    return exc.value


@pytest.mark.parametrize(
    "size", ["M12", "m12", " M 12 ", "M12.0", {"value": "M12"}, {"value": "M12", "unit": "mm"}, "M12x1.75"]
)
def test_a_thread_size_is_its_nominal_diameter(reg, size):
    assert values(reg, "test/plain", diameter=size)[0] == 12.0


def test_a_thread_size_and_the_length_are_the_same_input(reg):
    size = run("test/plain", {"diameter": "M12"}, registry=reg)
    length = run("test/plain", {"diameter": "12 mm"}, registry=reg)
    assert size["result_hash"] == length["result_hash"]
    assert size["inputs"]["diameter"]["given"] == {"value": 12.0, "unit": "mm", "thread_size": "M12"}
    assert "thread_size" not in length["inputs"]["diameter"]["given"]


@pytest.mark.parametrize("size", ["M12x1.5", "M12X1.5", "M12 x 1.5", "M12×1.5", "M12*1.5"])
def test_the_pitch_goes_to_the_pitch_input(reg, size):
    assert values(reg, "test/pitch", diameter=size) == (12.0, 1.5)
    assert values(reg, "test/pitch", diameter=size, pitch="1.5 mm") == (12.0, 1.5)
    assert values(reg, "test/pitch", diameter=size, pitch=None) == (12.0, 1.5)


def test_a_size_without_pitch_leaves_the_pitch_to_the_calculation(reg):
    assert values(reg, "test/pitch", diameter="M12") == (12.0, 0.0)
    assert values(reg, "test/pitch", diameter="M12", pitch="1.25 mm") == (12.0, 1.25)


def test_a_contradicting_pitch_is_refused(reg):
    error = refusal(reg, "test/pitch", diameter="M12x1.5", pitch="1.75 mm")
    assert error.code == "invalid_value" and "1.75" in error.message


def test_a_pitch_that_would_be_ignored_is_refused(reg):
    error = refusal(reg, "test/plain", diameter="M12x1.5")
    assert error.code == "invalid_value" and '"M12"' in error.hint


@pytest.mark.parametrize("size", ["M12x50", "M12x0", "M12x1.75x50", "M12-8.8", "M12-6g", "M12 mm", "M12x1,5"])
def test_other_things_after_the_size_are_refused(reg, size):
    for calc_id in ("test/plain", "test/pitch"):
        error = refusal(reg, calc_id, diameter=size)
        assert error.code == "invalid_value" and error.details["param"] == "diameter" and '"M12"' in error.hint


def test_a_thread_size_in_inches_is_refused(reg):
    assert refusal(reg, "test/plain", diameter={"value": "M12", "unit": "in"}).code == "invalid_value"


def test_limits_hold_for_a_thread_size(reg):
    assert refusal(reg, "test/plain", diameter="M0").code == "out_of_scope"
    assert refusal(reg, "test/plain", diameter="M120").code == "out_of_scope"


def test_a_length_that_is_no_thread_size_stays_refused(reg):
    error = refusal(reg, "test/plain", diameter="M12", hole="M12")
    assert error.code == "invalid_value" and error.details["param"] == "hole" and "thread size" in error.hint


def test_a_bare_number_stays_refused_and_the_hint_names_the_thread_size(reg):
    error = refusal(reg, "test/plain", diameter=12)
    assert error.code == "missing_unit" and '"M12"' in error.hint


def test_all_problems_are_still_reported_together(reg):
    error = refusal(reg, "test/pitch", diameter="M12-8.8", pitch=1.5)
    assert [p["details"]["param"] for p in error.details["problems"]] == ["diameter", "pitch"]


def test_declaration_rules():
    with pytest.raises(ValueError, match="only a quantity in mm"):
        Param("d", "D.", unit="in", metric_thread=True)
    with pytest.raises(ValueError, match="needs metric_thread"):
        Param("d", "D.", unit="mm", thread_pitch_input="p")
    with pytest.raises(ValueError, match="table field"):
        Param("rows", "R.", kind="table", fields=(Param("d", "D.", unit="mm", metric_thread=True),))


def test_coarse_pitch():
    assert coarse_pitch(12.0) == 1.75 and coarse_pitch(13.0) is None
    assert all(pitch <= 0.3 * d for d, pitch in ISO_COARSE_PITCH_MM.items())
