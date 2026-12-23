"""mechanical/D-2402 — wetting of the tubes of a falling film evaporator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import WETTING, positive, scope_error

CALC_ID = "mechanical/D-2402"


def _formula(v, ctx):
    tubes, passes = v["tube_count"], v["passes"]
    if passes > tubes:
        raise scope_error(CALC_ID, "there are more passes than tubes.", "Give the tubes of all passes together.")
    feed, steam = v["liquid_flow"], v["evaporation"]
    if steam >= feed:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: more water evaporates than liquid is fed.",
            hint="Both are flows of the whole evaporator body.",
        )
    perimeter = math.pi * v["tube_id"] / 1000.0
    each = tubes / passes
    least = v["least_wetting"]
    top = feed / 3600.0 / (perimeter * each)
    bottom = (feed - steam) / 3600.0 / (perimeter * each)
    need = least * perimeter * tubes * 3600.0  # kg/h at the bottom of one pass with all tubes
    out = {
        "tubes_per_pass": each,
        "top_wetting": top,
        "bottom_wetting": bottom,
        "wetting_ratio": bottom / least,
        "least_passes": max(1, math.ceil(need / (feed - steam) - 1e-9)),
        "recirculation": max(need / passes - (feed - steam), 0.0),
        "greatest_tubes": (feed - steam) / 3600.0 / (least * perimeter),
        "film_reynolds": None,
    }
    if out["least_passes"] > tubes:
        ctx.warn("small_flow", "Even one tube per pass would not be wetted; the liquid must be recirculated.")
    if v["viscosity"] is not None:
        out["film_reynolds"] = 4.0 * bottom / (v["viscosity"] / 1000.0)
    else:
        del out["film_reynolds"]
    if bottom < least * (1.0 - 1e-9):
        ctx.warn("dry_tubes", "The film at the lower end is thinner than required; the tubes can run dry and foul.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid distribution and wetting of falling film tubes",
        version="1.0.0",
        summary=(
            "Liquid per perimeter at the top and the bottom of the tubes of a falling film evaporator, with the "
            "passes or the recirculation needed to keep them wet."
        ),
        keywords=(
            "falling film evaporator wetting rate",
            "tube wetting",
            "liquid distribution",
            "number of passes",
            "recirculation rate falling film",
            "降膜蒸发器",
            "布液",
            "周边润湿流量",
            "最小润湿量",
            "降膜管程数",
        ),
        inputs=(
            positive("liquid_flow", "Liquid that enters the first pass.", "kg/h", "F"),
            Param("evaporation", "Water evaporated in the body.", unit="kg/h", symbol="V", hard_min=0.0),
            Param("tube_count", "Number of tubes of all passes together.", symbol="n_t", hard_min=1, whole=True),
            positive("tube_id", "Inner diameter of the tubes.", "mm", "d_i"),
            Param(
                "passes",
                "Passes that the liquid goes through one after the other.",
                symbol="n_p",
                hard_min=1,
                whole=True,
                required=False,
                default=1,
                default_reason="all tubes side by side",
            ),
            positive(
                "least_wetting",
                "Least flow per perimeter at the lower end, from a test or from mechanical/V-9309.",
                "kg/(m*s)",
                "Γ_min",
            ),
            positive(
                "viscosity",
                "Viscosity of the liquid at the lower end, for the Reynolds number.",
                "mPa*s",
                "μ",
                required=False,
            ),
        ),
        outputs=(
            Output("tubes_per_pass", "Tubes per pass.", "1", "n_1"),
            Output("top_wetting", "Flow per perimeter at the top of the first pass.", "kg/(m*s)", "Γ_1"),
            Output("bottom_wetting", "Flow per perimeter at the lower end of the last pass.", "kg/(m*s)", "Γ_2"),
            Output("wetting_ratio", "Flow at the lower end over the least one.", "1", "R_Γ"),
            Output("least_passes", "Passes needed to keep the tubes wet without recirculation.", "1", "n_r"),
            Output("recirculation", "Concentrate to be pumped back for the chosen passes.", "kg/h", "F_r"),
            Output("greatest_tubes", "Most tubes side by side that stay wet.", "1", "n_max"),
            Output("film_reynolds", "Reynolds number of the film at the lower end.", "1", "Re"),
        ),
        formulas=(
            "n_1 = n_t/n_p",
            "Γ_1 = F/(3600·π·d_i/1000·n_1), Γ_2 = (F − V)/(3600·π·d_i/1000·n_1)",
            "R_Γ = Γ_2/Γ_min, Re = 4·Γ_2/(μ/1000)",
            "n_max = (F − V)/(3600·Γ_min·π·d_i/1000), n_r = ⌈n_t/n_max⌉",
            "F_r = max{3600·Γ_min·π·d_i/1000·n_1 − (F − V), 0}",
        ),
        assumptions=(
            (
                "The liquid is spread evenly over the tubes of a pass, and the tubes are divided evenly among the "
                "passes."
            ),
            ("The lower end of the last pass has the least liquid."),
        ),
        limitations=(
            ("Uneven spreading is common, so keep the ratio well above 1."),
            (
                "The recirculated liquid makes the solution in the tubes stronger; the boiling point and the "
                "viscosity must be taken for it."
            ),
        ),
        sources=(WETTING,),
        related=(
            "mechanical/D-2001",
            "mechanical/D-2403",
            "mechanical/V-9309",
            "mechanical/S-4109",
        ),
        formula=_formula,
    )
)
