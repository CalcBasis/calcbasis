"""mechanical/Y-5108 — springback of a bent sheet."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_SHEET, bisect, scope_error

CALC_ID = "mechanical/Y-5108"


def _formula(v, ctx):
    # radius over the radius at which the sheet starts to yield, halved
    unit = v["elastic_modulus"] * 1000.0 * v["thickness"] / v["yield_strength"]

    def ratio(x: float) -> float:
        return (1.0 - 2.0 * x) ** 2 * (1.0 + x)

    if v["radius_is"] == "under_load":
        x = v["bend_radius"] / unit
        if x >= 0.5:
            raise scope_error(
                CALC_ID, "the sheet stays elastic at this radius and springs back flat.", "Bend it to a smaller radius."
            )
        angle = v["bend_angle"]
    else:
        # x/ratio(x) rises from 0 without limit as x goes from 0 to 1/2
        target = v["bend_radius"] / unit
        x = bisect(lambda s: s - target * ratio(s), 0.0, 0.5)
        if ratio(x) <= 1.0e-6:
            raise scope_error(
                CALC_ID, "the finished radius is too large to be set by bending.", "Roll the sheet instead."
            )
        angle = v["bend_angle"] / ratio(x)
    share = ratio(x)
    out = {
        "loaded_radius": x * unit,
        "final_radius": x * unit / share,
        "loaded_angle": angle,
        "final_angle": angle * share,
        "springback_angle": angle * (1.0 - share),
        "springback_ratio": share,
    }
    if angle >= 180.0:
        ctx.warn("overbend_too_large", "The tool would have to bend beyond 180°: use another way to hold the angle.")
    if out["loaded_radius"] < v["thickness"]:
        ctx.warn("tight_bend", "Below one thickness the sheet thins and hardens a lot; the real springback differs.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Springback of a bent sheet",
        version="1.0.0",
        summary="Radius and angle of a bend after unloading from yield strength and elastic modulus, and the tool radius and angle that give the wanted bend.",
        keywords=(
            "springback",
            "overbending",
            "bend angle",
            "elastic recovery",
            "回弹",
            "折弯回弹",
            "过弯",
            "回弹角",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bend_radius",
                "Radius to the middle of the sheet: of the tool, or of the finished part.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius_is",
                "What the radius and the angle belong to.",
                kind="choice",
                choices=("under_load", "finished"),
            ),
            Param(
                "bend_angle",
                "Angle through which the sheet is bent (0° is flat).",
                unit="deg",
                symbol="θ",
                hard_max=179.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the sheet.",
                unit="MPa",
                symbol="Y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the sheet.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("loaded_radius", "Radius under load.", "mm", "R_1"),
            Output("final_radius", "Radius after unloading.", "mm", "R_2"),
            Output("loaded_angle", "Bend angle under load.", "deg", "θ_1"),
            Output("final_angle", "Bend angle after unloading.", "deg", "θ_2"),
            Output("springback_angle", "Difference of the angles.", "deg", "Δθ"),
            Output("springback_ratio", "Final angle over the angle under load.", "1", "K_s"),
        ),
        formulas=(
            "x = R_1·Y/(E·t)",
            "K_s = R_1/R_2 = 4·x³ − 3·x + 1",
            "θ_2 = K_s·θ_1",
        ),
        assumptions=(
            "The sheet is elastic and ideally plastic, the same in tension and compression, and bent by a pure moment.",
            "The length of the bend along the middle of the sheet does not change.",
            "The straight legs do not bend.",
        ),
        limitations=(
            "Hardening raises the springback: use the flow stress reached in the bend for sheet that hardens strongly.",
            "In air bending the legs also spring back, so the total is larger.",
            "For wide sheets the modulus over 1 − ν² is closer to reality.",
        ),
        sources=(MIT_SHEET,),
        related=(
            "mechanical/Y-5101",
            "mechanical/Y-5104",
            "mechanical/Y-5107",
        ),
        formula=_formula,
    )
)
