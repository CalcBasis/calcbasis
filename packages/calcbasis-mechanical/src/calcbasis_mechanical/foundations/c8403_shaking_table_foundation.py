"""mechanical/C-8403 — Foundation of a shaking table: weight and proportions (GB 50040)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import gb50040, positive

CALC_ID = "mechanical/C-8403"
SCOPE = "Follows GB 50040-2020, 9.1.9 and 9.2.6."
# weight over exciting force, least thickness in m, largest long side over short side, largest thickness over short side
RULES = {
    "hydraulic_vertical": (10.0, 2.0, 2.0, 2.0),
    "hydraulic_several_directions": (15.0, 2.0, 1.5, 1.5),
    "electrodynamic_vertical": (3.5, 1.0, 2.0, None),
    "electrodynamic_horizontal": (3.5, 1.0, None, None),
}


def _formula(v, ctx):
    ratio, least, sides, slim = RULES[v["table"]]
    a, b, h = v["length_along_force"], v["other_length"], v["thickness"]
    short, long = min(a, b), max(a, b)
    weight = v["unit_weight"] * a * b * h
    need = ratio * v["exciting_force"]
    result = {
        "block_weight": weight,
        "needed_weight": need,
        "weight_ratio": weight / v["exciting_force"],
        "weight_utilization": 100.0 * need / weight,
        "needed_thickness": max(least, need / (v["unit_weight"] * a * b)),
        "side_ratio": long / short,
        "thickness_ratio": h / short,
    }
    if weight < need * (1.0 - 1e-9):
        ctx.warn(
            "too_light",
            f"The block weighs {weight:.4g} kN. It needs {need:.4g} kN, {ratio:g} times the exciting force.",
        )
    if h < least * (1.0 - 1e-9):
        ctx.warn("too_thin", f"The block should be at least {least:g} m thick.")
    if h > short * (1.0 + 1e-9):
        ctx.warn("too_tall", "The sides of the base must not be shorter than the block is thick.")
    if sides is not None and long > sides * short * (1.0 + 1e-9):
        ctx.warn("too_long", f"The long side should be at most {sides:g} times the short side.")
    elif slim is not None and h > slim * short * (1.0 + 1e-9):
        ctx.warn("too_slim", f"The thickness should be at most {slim:g} times the short side.")
    if v["table"] == "electrodynamic_horizontal" and a < 1.5 * h * (1.0 - 1e-9):
        ctx.warn(
            "too_short", "Along the horizontal force the base must be at least 1.5 times as long as the block is thick."
        )
    if v["soil_class"] == "4":
        ctx.warn(
            "soft_ground",
            "A block for a shaking table must not stand directly on soil of class 4. Improve the ground or use piles.",
        )
    factor = v["dynamic_factor"]
    if factor is not None:
        result["design_force"] = factor * v["exciting_force"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Foundation of a shaking table: weight and proportions (GB 50040)",
        version="1.0.0",
        summary="Checks the block below a hydraulic or an electrodynamic vibration test table: its weight against the exciting force, its thickness and the ratios of its sides, to GB 50040-2020, chapter 9.",
        keywords=(
            "振动台下面的混凝土块",
            "block below a shaking table",
            "shaking table",
            "vibration test table",
            "shaker foundation",
            "earthquake simulator",
            "road simulator",
            "electrodynamic shaker",
            "reaction mass",
            "block foundation",
            "振动台基础",
            "液压振动台",
            "电动振动台",
            "地震模拟振动台",
            "道路模拟试验机",
            "激振力",
            "基础重量",
            "反力质量",
            "GB 50040",
        ),
        inputs=(
            Param(
                "table",
                "Kind of table. hydraulic_vertical: hydraulic with vertical force only, such as a road simulator. hydraulic_several_directions: earthquake simulator or multi-axis table. electrodynamic_vertical and electrodynamic_horizontal: electrodynamic shaker with vibration isolation, by the direction of its force.",
                kind="choice",
                choices=(
                    "hydraulic_vertical",
                    "hydraulic_several_directions",
                    "electrodynamic_vertical",
                    "electrodynamic_horizontal",
                ),
            ),
            positive(
                "exciting_force", "Largest exciting force; for several directions the largest total force.", "kN", "F_v"
            ),
            positive("length_along_force", "Side of the base along the horizontal force, or any side.", "m", "a"),
            positive("other_length", "Other side of the base.", "m", "b"),
            positive("thickness", "Thickness of the block.", "m", "h"),
            positive(
                "unit_weight",
                "Unit weight of the concrete.",
                "kN/m**3",
                "γ_c",
                default=24.0,
                default_reason="plain value on the low side, so the weight is not too high",
            ),
            Param(
                "soil_class",
                "Class of the ground in GB 50040: 1 for the stiffest, 4 for soft soil.",
                kind="choice",
                choices=("1", "2", "3", "4"),
            ),
            Param(
                "dynamic_factor",
                "Factor for the response of the tested object. For a road simulator that acts through tyres the standard gives 1.25.",
                unit="1",
                symbol="β_d",
                hard_min=1.0,
                hard_max=20.0,
                required=False,
            ),
        ),
        outputs=(
            Output("block_weight", "Weight of the block.", "kN", "G"),
            Output("needed_weight", "Least weight of the block.", "kN", "G_min"),
            Output("weight_ratio", "Weight over exciting force.", "1", "r_G"),
            Output("weight_utilization", "Needed over given weight.", "percent", "η_G"),
            Output("needed_thickness", "Least thickness for this base area.", "m", "h_min"),
            Output("side_ratio", "Long side over short side.", "1", "r_s"),
            Output("thickness_ratio", "Thickness over short side.", "1", "r_h"),
            Output("design_force", "Vibration load for the calculation of the movement.", "kN", "P_v"),
        ),
        formulas=(
            "G = γ_c·a·b·h",
            "G_min = 10·F_v (hydraulic, vertical), 15·F_v (hydraulic, several directions), 3.5·F_v (electrodynamic)",
            "h_min = max(2.0 m or 1.0 m, G_min/(γ_c·a·b))",
            "r_s = max(a, b)/min(a, b), r_h = h/min(a, b), P_v = β_d·F_v",
        ),
        assumptions=(
            "The block is a full rectangle.",
            "For tables with several directions the standard prints that both ratios must not be below 1.5. With sides that are not shorter than the thickness this cannot be met, so 1.5 is taken as the upper limit, like the 2.0 for the column type.",
        ),
        limitations=(
            SCOPE,
            "The rules replace no calculation of the vibration. Use C-8101 to C-8103 with the force P_v and compare with the limits of the maker.",
            "The factor for a test object that comes into resonance must be found from the test plan.",
            "Keep a joint of 50 mm or more around the block.",
        ),
        sources=(gb50040("9.1.1, 9.1.9 and 9.2.6", "Vibration load, weight, thickness and ratios of the block."),),
        related=(
            "mechanical/C-8101",
            "mechanical/C-8103",
            "mechanical/C-8108",
        ),
        formula=_formula,
    )
)
