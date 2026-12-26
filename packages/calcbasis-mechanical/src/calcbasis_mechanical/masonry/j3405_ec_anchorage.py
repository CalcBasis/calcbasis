"""mechanical/J-3405 — bond strength, anchorage and laps of bars in masonry (EN 1996-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996, scope_error, wrong

CALC_ID = "mechanical/J-3405"


_CONFINED = {  # Table 3.5: plain and ribbed bars, MPa
    "C12": (1.3, 2.4),
    "C16": (1.5, 3.0),
    "C20": (1.6, 3.4),
    "C25": (1.8, 4.1),
}
_OPEN = {  # Table 3.6: plain and ribbed bars in mortar, or in concrete that is not confined, MPa
    "M2": (0.5, 0.5),
    "M5": (0.7, 1.0),
    "M10": (1.2, 1.5),
    "M15": (1.4, 2.0),
    "M20": (1.4, 3.4),
    "C12": (0.7, 1.0),
    "C16": (1.2, 1.5),
    "C20": (1.4, 2.0),
    "C25": (1.4, 3.4),
}


def _formula(v, ctx):
    bar, ribbed, grade = v["bar_diameter"], v["bar_surface"] == "ribbed", v["embedment"]
    pulled, bent = v["force"] == "tension", v["ending"] != "straight"
    if bar < 5.0:
        raise scope_error(CALC_ID, "bars must be at least 5 mm thick.", "Use thicker bars.")
    if v["confined"] == "yes" and grade not in _CONFINED:
        raise wrong(CALC_ID, "only concrete infill can count as confined.", "Set confined to no, or choose concrete.")
    if bent and not pulled:
        raise wrong(CALC_ID, "bends and hooks do not anchor a bar in compression.", "Use a straight anchorage.")
    if not ribbed and bar > 8.0 and v["ending"] != "hook" and pulled:
        raise wrong(CALC_ID, "plain bars above 8 mm need a hook or a loop.", "Set ending to hook, or use ribbed bars.")
    bond = (_CONFINED if v["confined"] == "yes" else _OPEN)[grade][1 if ribbed else 0]
    design = bond / v["material_factor"]
    straight = bar / 4.0 * v["bar_strength"] / design
    least = max(0.3 * straight if pulled else 0.0, 10.0 * bar, 100.0)
    flags = (v["many_lapped"] == "yes") + (v["close_lapped"] == "yes") if pulled else 0
    mortar = grade.startswith("M")
    out = {
        "anchorage_length": max(v["area_ratio"] * (0.7 if bent else 1.0) * straight, least),
        "lap_length": (1.0, 1.4, 2.0)[flags] * straight,
        "straight_length": straight,
        "bond_strength": design,
        "characteristic_bond": bond,
        "least_cover": 15.0 if mortar else max(20.0, bar),
    }
    if mortar:
        out["joint_thickness"] = bar + 5.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bond strength, anchorage and laps of bars in masonry (EN 1996-1-1)",
        version="1.0.0",
        summary="Bond strength of a bar in mortar or concrete infill, its anchorage length straight or with a hook, the length of a lap and the least cover.",
        keywords=(
            "bond strength",
            "anchorage length",
            "lap length",
            "hook",
            "concrete infill",
            "bed joint reinforcement",
            "embedded rebar length",
            "grouted masonry",
            "粘结强度",
            "锚固长度",
            "搭接长度",
            "弯钩",
            "灰缝钢筋",
            "保护层",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("bar_diameter", "Diameter of the bar.", unit="mm", symbol="φ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bar_strength",
                "Design strength of the bar: the characteristic strength over 1.15.",
                unit="MPa",
                symbol="f_yd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_surface",
                "plain or ribbed.",
                kind="choice",
                choices=("plain", "ribbed"),
                required=False,
                default="ribbed",
                default_reason="common for reinforcement",
            ),
            Param(
                "embedment",
                "Mortar or concrete round the bar, the grade or the next lower one: M2, M5, M10, M15 or M20, and C12, C16, C20 or C25.",
                kind="choice",
                choices=("M2", "M5", "M10", "M15", "M20", "C12", "C16", "C20", "C25"),
                required=False,
                default="C20",
                default_reason="common infill",
            ),
            Param(
                "confined",
                "yes: the infill lies inside masonry units, or the concrete section is at least 150 mm both ways.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="on the safe side",
            ),
            Param(
                "material_factor",
                "Partial factor for the anchorage of bars, from your National Annex: 1.7 to 2.7.",
                symbol="γ_M",
                hard_max=4.0,
                hard_min=1.0,
            ),
            Param(
                "ending",
                "straight, bend, or hook: a hook or a loop.",
                kind="choice",
                choices=("straight", "bend", "hook"),
                required=False,
                default="straight",
                default_reason="the plain case",
            ),
            Param(
                "force",
                "tension or compression in the bar.",
                kind="choice",
                choices=("tension", "compression"),
                required=False,
                default="tension",
                default_reason="the usual case",
            ),
            Param(
                "area_ratio",
                "Area of bars that the force needs over the area that is there.",
                symbol="r_A",
                required=False,
                default=1.0,
                default_reason="bars fully used",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "many_lapped",
                "yes: 30 % or more of the bars are lapped at this section.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="yes",
                default_reason="on the safe side",
            ),
            Param(
                "close_lapped",
                "yes: lapped bars less than 10 diameters apart, or cover below 5 diameters.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="yes",
                default_reason="on the safe side",
            ),
        ),
        outputs=(
            Output("anchorage_length", "Anchorage length that is needed.", "mm", "l_bd"),
            Output("lap_length", "Length of a lap.", "mm", "l_lap"),
            Output("straight_length", "Straight anchorage length of a bar that is fully used.", "mm", "l_b"),
            Output("bond_strength", "Design bond strength.", "MPa", "f_bod"),
            Output("characteristic_bond", "Characteristic bond strength.", "MPa", "f_bok"),
            Output(
                "least_cover",
                "Least cover: mortar from the bar to the face of the wall, or infill between bar and unit.",
                "mm",
                "c_min",
            ),
            Output("joint_thickness", "Least thickness of the bed joint for a bar in mortar.", "mm", "t_j"),
        ),
        formulas=(
            "f_bod = f_bok/γ_M",
            "l_b = φ/4·f_yd/f_bod",
            "bend or hook in tension: 0.7·l_b",
            "l_bd = r_A·l_b ≥ max(0.3·l_b, 10·φ, 100 mm)",
            "l_lap = l_b, 1.4·l_b or 2·l_b",
        ),
        assumptions=(
            "The bond stress is even along the bar.",
            "The least anchorage length holds for a bar that is not fully used, and here for every bar.",
            "The lap is measured with the straight length of a bar that is fully used.",
        ),
        limitations=(
            EC_SCOPE,
            "Prefabricated bed joint reinforcement needs the bond strength of its maker, from tests to EN 846-2.",
            "Cover against corrosion depends on the exposure class (4.3.3) and can be larger.",
            "Cross bars with a quarter of the area of an anchored bar are needed along the anchorage.",
        ),
        sources=(
            en1996("3.6.4, Tables 3.5 and 3.6", "Characteristic anchorage strength of bars."),
            en1996("8.2.2, 8.2.5", "Cover, anchorage length, equation 8.1, hooks and laps."),
        ),
        related=(
            "mechanical/J-3401",
            "mechanical/J-3403",
            "mechanical/J-3307",
        ),
        formula=_formula,
    )
)
