"""mechanical/D-4010 — drying time of the plant from a test."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DRYING_SCALE, positive

CALC_ID = "mechanical/D-4010"


def _pair(v, first: str, second: str) -> float:
    """Ratio of two inputs that belong together, 1 if neither is given."""
    a, b = v[first], v[second]
    if (a is None) != (b is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: {first} and {second} belong together.", hint="Give both or neither."
        )
    return 1.0 if a is None else a / b


def _formula(v, ctx):
    thick = v["plant_layer"] / v["test_layer"]
    power = 2.0 if v["regime"] == "diffusion" else 1.0
    if v["regime"] == "surface":
        outside = _pair(v, "test_velocity", "plant_velocity") ** v["velocity_exponent"]
        outside *= _pair(v, "test_difference", "plant_difference")
    else:
        outside = v["test_diffusivity_ratio"]
    ratio = thick**power * outside
    if thick > 5.0:
        ctx.warn("far_from_test", "The layer is more than five times that of the test: test a thicker layer first.")
    return {
        "plant_time": v["test_time"] * ratio,
        "time_ratio": ratio,
        "output_ratio": thick / ratio,
        "layer_for_test_time": v["test_layer"] * outside ** (-1.0 / power),
        "outside_factor": outside,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drying time of the plant from a small test",
        version="1.0.0",
        summary=(
            "Drying time for another thickness of the layer and other air than in the test, when either the "
            "surface or the diffusion inside sets the pace, with the output per area against the test."
        ),
        keywords=(
            "drying scale-up",
            "drying test",
            "layer thickness drying time",
            "tray drying test",
            "dryer scale up",
            "干燥放大",
            "小试放大",
            "料层厚度",
            "干燥时间换算",
            "烘干时间",
        ),
        inputs=(
            positive("test_time", "Drying time in the test between the same moistures.", "hour", "t_1"),
            positive("test_layer", "Thickness of the layer in the test.", "mm", "L_1"),
            positive("plant_layer", "Thickness of the layer in the plant.", "mm", "L_2"),
            Param(
                "regime",
                "What sets the pace: evaporation at the surface, or diffusion inside the layer.",
                kind="choice",
                choices=("surface", "diffusion"),
                required=True,
            ),
            positive(
                "test_velocity", "Air velocity in the test. Give both velocities or none.", "m/s", "u_1", required=False
            ),
            positive("plant_velocity", "Air velocity in the plant.", "m/s", "u_2", required=False),
            Param(
                "velocity_exponent",
                "Exponent of the velocity in the drying rate, from two tests.",
                unit="1",
                symbol="m_u",
                required=False,
                default=0.0,
                default_reason="velocity not counted",
                hard_min=0.0,
                hard_max=2.0,
            ),
            positive(
                "test_difference",
                "Air temperature less wet bulb temperature in the test. Give both differences or none.",
                "delta_degC",
                "Δt_1",
                required=False,
            ),
            positive(
                "plant_difference",
                "Air temperature less wet bulb temperature in the plant.",
                "delta_degC",
                "Δt_2",
                required=False,
            ),
            positive(
                "test_diffusivity_ratio",
                "Diffusivity in the test over that in the plant, if the material gets warmer or colder.",
                "1",
                "R_D",
                required=False,
                default=1.0,
                default_reason="same material temperature",
            ),
        ),
        outputs=(
            Output("plant_time", "Drying time in the plant.", "hour", "t_2"),
            Output("time_ratio", "Drying time over that of the test.", "1", "R_t"),
            Output("output_ratio", "Output per area and time over that of the test, without loading time.", "1", "R_o"),
            Output("layer_for_test_time", "Layer that would dry in the time of the test.", "mm", "L_e"),
            Output("outside_factor", "Part of the ratio that does not come from the thickness.", "1", "f_o"),
        ),
        formulas=(
            "R_t = (L_2/L_1)·f_o, f_o = (u_1/u_2)^m_u·Δt_1/Δt_2 (surface)",
            "R_t = (L_2/L_1)²·f_o, f_o = R_D (diffusion)",
            "t_2 = R_t·t_1",
            "R_o = (L_2/L_1)/R_t",
            "L_e = L_1/f_o (surface), L_e = L_1/f_o^0.5 (diffusion)",
        ),
        assumptions=(
            (
                "One mechanism sets the pace over the whole drying, and the start and end moisture are those of "
                "the test."
            ),
            ("The layer has the same density and is dried from the same side or sides."),
        ),
        limitations=(
            (
                "Two tests with different layers show the mechanism: twice the time for twice the layer points to "
                "the surface, four times to diffusion."
            ),
            ("Real products often start in one regime and end in the other: scale each part by itself."),
        ),
        sources=(DRYING_SCALE,),
        related=(
            "mechanical/D-4001",
            "mechanical/D-4004",
            "mechanical/D-4006",
        ),
        formula=_formula,
    )
)
