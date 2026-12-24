"""mechanical/C-9307 — Spacing of stone and sand columns to densify the ground (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, positive
from ._treated import FACTORS, SCOPE

CALC_ID = "mechanical/C-9307"


def _formula(v, ctx):
    d, e0 = v["diameter"], v["void_ratio"]
    loose, dense = v["loosest_void_ratio"], v["densest_void_ratio"]
    if v["target_void_ratio"] is not None:
        if v["target_density"] is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: give only one target.", hint="Either target_void_ratio or target_density."
            )
        target = v["target_void_ratio"]
    else:
        if v["target_density"] is None or loose is None or dense is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: target_density needs loosest_void_ratio and densest_void_ratio.",
                hint="Or enter target_void_ratio.",
            )
        if dense >= loose:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the densest void ratio must be below the loosest one.",
                hint="Check the test.",
            )
        target = loose - v["target_density"] / 100.0 * (loose - dense)
    if target >= e0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the soil is already as dense as the target.",
            hint="Then the columns need not make it denser.",
        )
    shape = {"triangle": 0.95, "square": 0.89}[v["pattern"]]
    xi = v["vibration_factor"]
    widest = shape * xi * d * math.sqrt((1.0 + e0) / (e0 - target))
    used = widest if v["spacing"] is None else v["spacing"]
    if used <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the columns touch at a spacing of {used:.4g} m.",
            hint="The target is too dense for this diameter, or the spacing is too small.",
        )
    reached = e0 - (1.0 + e0) * (shape * xi * d / used) ** 2
    if v["spacing"] is not None and used > widest * (1.0 + 1e-9):
        ctx.warn("too_far_apart", f"The columns may be {widest:.4g} m apart at most.")
    if v["method"] == "driven" and used > 4.5 * d * (1.0 + 1e-9):
        ctx.warn("above_usual_spacing", "Driven sand columns should be no more than 4.5 diameters apart.")
    share = (d / (FACTORS[v["pattern"]] * used)) ** 2
    result = {
        "largest_spacing": widest,
        "target_void_ratio_used": target,
        "spacing_used": used,
        "void_ratio_after": reached,
        "replacement_ratio": share,
        "fill_volume": math.pi * d**2 / 4.0,
    }
    if loose is not None and dense is not None and loose > dense:
        result["density_after"] = 100.0 * (loose - reached) / (loose - dense)
    if (v["soil_capacity"] is None) != (v["stress_ratio"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the capacity needs soil_capacity and stress_ratio.", hint="Or leave both out."
        )
    if v["soil_capacity"] is not None:
        if v["stress_ratio"] < 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: stress_ratio is below 1.",
                hint="Stress on the column over stress on the soil.",
            )
        result["composite_capacity"] = (1.0 + share * (v["stress_ratio"] - 1.0)) * v["soil_capacity"]
    if v["liquefiable_depth"] is not None:
        result["edge_extension"] = max(v["liquefiable_depth"] / 2.0, 5.0)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Spacing of stone and sand columns to densify the ground (JGJ 79)",
        version="1.0.0",
        summary="Spacing of vibrated or driven stone and sand columns so that loose sand reaches a wanted density, or the density for a given spacing, and the capacity of the treated ground, to JGJ 79-2012, 7.2.2.",
        keywords=(
            "stone column spacing",
            "sand column",
            "sand compaction pile",
            "vibro replacement",
            "densification",
            "relative density",
            "void ratio",
            "liquefaction treatment",
            "JGJ 79",
            "振冲碎石桩",
            "沉管砂石桩",
            "砂石桩间距",
            "挤密",
            "相对密实度",
            "孔隙比",
            "桩间距",
            "砂桩",
        ),
        inputs=(
            Param(
                "method",
                "vibro: stone columns with a vibrating probe. driven: sand or stone columns in a driven casing.",
                kind="choice",
                choices=("vibro", "driven"),
            ),
            positive(
                "diameter", "Mean diameter of the finished columns. Vibro 0.8 to 1.2 m, driven 0.3 to 0.8 m.", "m", "d"
            ),
            Param("pattern", "Pattern of the columns in plan.", kind="choice", choices=("triangle", "square")),
            positive("void_ratio", "Void ratio of the soil before the treatment.", "1", "e_0"),
            positive("target_void_ratio", "Void ratio that you want.", "1", "e_1t", False),
            Param(
                "target_density",
                "Relative density that you want, 70 to 85 %.",
                unit="percent",
                symbol="D_r1",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            positive("loosest_void_ratio", "Largest void ratio of the sand.", "1", "e_max", False),
            positive("densest_void_ratio", "Smallest void ratio of the sand.", "1", "e_min", False),
            Param(
                "vibration_factor",
                "Factor for the vibration from above: 1.1 to 1.2 with vibration, 1.0 without.",
                unit="1",
                symbol="ξ",
                hard_min=1.0,
                hard_max=1.2,
                default=1.0,
                default_reason="without the gain from vibration, on the safe side",
            ),
            positive("spacing", "Spacing that you chose. Leave out to use the largest one.", "m", "s", False),
            positive(
                "soil_capacity",
                "Characteristic capacity of the soil between the columns after the treatment.",
                "kPa",
                "f_sk",
                False,
            ),
            positive(
                "stress_ratio",
                "Stress on the column over stress on the soil: 2.0 to 4.0 in clay, 1.5 to 3.0 in sand and silt.",
                "1",
                "n",
                False,
            ),
            positive(
                "liquefiable_depth",
                "Thickness of the soil that may liquefy below the base, for the width of the treatment.",
                "m",
                "h_l",
                False,
            ),
        ),
        outputs=(
            Output("largest_spacing", "Largest spacing that reaches the target.", "m", "s_max"),
            Output("target_void_ratio_used", "Void ratio after the treatment that is needed.", "1", "e_1"),
            Output("spacing_used", "Spacing that was used.", "m", "s_u"),
            Output("void_ratio_after", "Void ratio with this spacing.", "1", "e_a"),
            Output("density_after", "Relative density with this spacing.", "percent", "D_ra"),
            Output("replacement_ratio", "Share of the area that the columns take.", "1", "m"),
            Output("fill_volume", "Volume of one column per metre.", "m**2", "A_p"),
            Output("composite_capacity", "Capacity of the ground with columns.", "kPa", "f_spk"),
            Output("edge_extension", "Width of the treatment beyond the base in ground that may liquefy.", "m", "a_e"),
        ),
        formulas=(
            "e_1 = e_max − D_r1·(e_max − e_min)",
            "triangle: s_max = 0.95·ξ·d·√((1 + e_0)/(e_0 − e_1))",
            "square: s_max = 0.89·ξ·d·√((1 + e_0)/(e_0 − e_1))",
            "e_a from the same formula with s_u",
            "D_ra = (e_max − e_a)/(e_max − e_min)",
            "m = d²/d_e², d_e = 1.05·s_u triangle, 1.13·s_u square",
            "f_spk = [1 + m·(n − 1)]·f_sk",
            "a_e = max(h_l/2, 5 m)",
        ),
        assumptions=("The columns push the soil aside and the ground does not rise.",),
        limitations=(
            SCOPE,
            "The formula for the spacing is for loose sand and silt. In clay the columns do not make the soil denser; use C-9302 there.",
            "The standard also gives usual spacings: 1.3 to 2.0 m for a 30 kW probe, 1.4 to 2.5 m for 55 kW and 1.5 to 3.0 m for 75 kW.",
            "Columns should be at least 4 m long, and in ground that may liquefy as long as C-2502 asks.",
            "Put 300 to 500 mm of coarse fill over the columns.",
        ),
        sources=(
            jgj79("7.1.5, 7.2.2", "Spacing for a wanted density, usual values, extent of the treatment and capacity."),
        ),
        related=(
            "mechanical/C-9302",
            "mechanical/C-9314",
            "mechanical/C-9304",
            "mechanical/C-2502",
        ),
        formula=_formula,
    )
)
