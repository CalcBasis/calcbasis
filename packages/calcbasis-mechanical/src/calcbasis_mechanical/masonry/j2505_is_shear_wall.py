"""mechanical/J-2505 — shear wall with vertical load and in-plane bending (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is1905, sp20, wrong

CALC_ID = "mechanical/J-2505"


def _formula(v, ctx):
    length, t = v["web_length"], v["thickness"] / 1000.0
    net = length - v["opening_length"]
    if net <= 0.0:
        raise wrong(CALC_ID, "the openings are as long as the wall.", "Check web_length and opening_length.")
    if v["dead_compression"] > v["compression"] * (1.0 + 1e-9):
        raise wrong(CALC_ID, "the dead loads press more than all loads together.", "Check the two stresses.")
    inertia = t * (length**3 - v["opening_length"] ** 3) / 12.0
    far, width = length / 2.0, t
    if v["flanges"] != "none":
        if v["flange_thickness"] is None or v["height_above"] is None:
            raise wrong(CALC_ID, "flanges need flange_thickness and height_above.", "Give both, or choose none.")
        side = v["flange_thickness"] / 1000.0
        both = v["flanges"] == "both_sides"
        reach = min(12.0 * side, v["height_above"] / 6.0) if both else min(6.0 * side, v["height_above"] / 16.0)
        if v["flange_available"] is not None:
            reach = min(reach, v["flange_available"])
        width = t + reach
        inertia += 2.0 * (width * side**3 / 12.0 + width * side * ((length + side) / 2.0) ** 2)
        far += side
    bending = v["moment"] * far / inertia / 1000.0
    high, low = v["compression"] + bending, v["compression"] - bending
    shear = 1.5 * v["shear"] / (t * net) / 1000.0
    allowed = min(0.1 + v["dead_compression"] / 6.0, 0.5)
    use = max(v["compression"] / v["permissible"], high / (1.25 * v["permissible"]), shear / allowed)
    if low < -1e-9:
        ctx.warn("tension", "The end of the wall is in tension, which the code does not permit for shear walls.")
        use = max(use, bending / v["compression"] if v["compression"] > 0.0 else 10.0)
    if use > 1.0 + 1e-9:
        ctx.warn("unsafe", "A stress is above its permissible value, or the wall is in tension.")
    return {
        "utilization": use,
        "largest_stress": high,
        "smallest_stress": low,
        "bending_stress": bending,
        "shear_stress": shear,
        "permissible_shear": allowed,
        "flange_width": width,
        "inertia": inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear wall with vertical load and in-plane bending (IS 1905)",
        version="1.0.0",
        summary="Stresses in a cross wall that stiffens a building: compression, no tension, and shear against the permissible stress that grows with the dead load.",
        keywords=(
            "shear wall",
            "cross wall",
            "in-plane bending",
            "flange width",
            "permissible shear stress",
            "剪力墙",
            "平面内受弯",
            "翼缘宽度",
            "容许剪应力",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "web_length",
                "Length of the wall between the flanges, or its full length without flanges.",
                unit="m",
                symbol="L_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("moment", "Bending moment in the plane of the wall.", unit="kN*m", symbol="M", hard_min=0.0),
            Param("shear", "Shear force in the plane of the wall.", unit="kN", symbol="V", hard_min=0.0),
            Param("compression", "Compressive stress from all vertical loads.", unit="MPa", symbol="f_a", hard_min=0.0),
            Param(
                "dead_compression", "Compressive stress from dead loads only.", unit="MPa", symbol="f_d", hard_min=0.0
            ),
            Param(
                "permissible",
                "Permissible compressive stress, from mechanical/J-1108.",
                unit="MPa",
                symbol="F_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flanges",
                "none, both_sides: long walls run past the cross wall on both sides (T or I shape). one_side: corner walls (L or U shape).",
                kind="choice",
                choices=("none", "both_sides", "one_side"),
                required=False,
                default="none",
                default_reason="a plain wall",
            ),
            Param(
                "flange_thickness",
                "Thickness of the long walls.",
                unit="mm",
                symbol="t_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height_above",
                "Height of the wall above the level that is checked.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_available",
                "Length of the long wall that is there up to the next openings, without the cross wall, both sides together.",
                unit="m",
                symbol="b_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_length",
                "Openings in the web at this level.",
                unit="m",
                symbol="l_o",
                required=False,
                default=0.0,
                default_reason="no openings",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("largest_stress", "Largest compression.", "MPa", "f_max"),
            Output("smallest_stress", "Smallest stress; negative is tension.", "MPa", "f_min"),
            Output("bending_stress", "Stress from bending at the ends.", "MPa", "f_bM"),
            Output("shear_stress", "Largest shear stress.", "MPa", "τ_max"),
            Output("permissible_shear", "Permissible shear stress.", "MPa", "F_v"),
            Output("flange_width", "Flange that acts with the wall, with the wall itself.", "m", "b_f"),
            Output("inertia", "Second moment of area.", "m**4", "I_w"),
        ),
        formulas=(
            "f = f_a ± M·y/I_w",
            "τ_max = 1.5·V/(t·(L_w − l_o))",
            "F_v = 0.1 + f_d/6 ≤ 0.5 MPa",
            "b_f = t + min(12·t_f, H/6, b_a), or t + min(6·t_f, H/16, b_a) at corners",
        ),
        assumptions=(
            "Plane sections; the same flange at both ends.",
            "The web alone carries the shear, with the parabolic peak of 1.5 times the mean, as in SP 20.",
            "Openings lie in the middle of the wall.",
            "With tension the utilization is at least the bending stress over the compression, or 10 without compression.",
        ),
        limitations=(
            IS_SCOPE,
            "The shear stress holds for mortar M1 or better (5.4.3).",
            "The 25 percent on the compressive stress holds only while the vertical load alone stays within the permissible stress.",
        ),
        sources=(
            is1905(
                "4.2.2.5, 5.4.1.4, 5.4.3, 5.5.4",
                "No tension, permissible shear and compression, and width of the flanges.",
            ),
            sp20("5.5.4 and design examples of buildings", "Worked example of a cross wall with flanges."),
        ),
        related=(
            "mechanical/J-1108",
            "mechanical/J-1407",
            "mechanical/J-2501",
        ),
        formula=_formula,
    )
)
