"""mechanical/G-7146 — Type II (perforated) shear wall of cold-formed framing, AISI S240-20 B5.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s240

CALC_ID = "mechanical/G-7146"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    length, h, opening = v["wall_length"], v["wall_height"], v["opening_height"]
    segments = [row["length"] for row in v["segments"]]
    total = sum(segments)
    if total > length * (1 + 1e-6) or opening > h * (1 + 1e-6):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the segments are longer than the wall, or the opening is higher than it. No result is returned.",
            hint="wall_length includes the openings, segments are the parts sheathed over the full height.",
        )
    slender = max(h / s for s in segments)
    if slender > 4.0 * (1 + 1e-6):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a segment has a height of {slender:.2f} times its length, the limit is 4. No result is returned.",
            hint="Leave this segment out and count it as an opening.",
        )
    area = opening * (length - total)
    r = 1.0 / (1.0 + area / (h * total))
    share = r / (3.0 - 2.0 * r)
    ca = min(share * length / total, 1.0)
    reduced = sum(s * min(1.0, 2.0 * s / h) for s in segments)
    nominal = ca * v["unit_strength"] * reduced
    strength = available(nominal, v["design_basis"], (0.65, 2.00, 0.70))
    out = {
        "available_strength": strength,
        "nominal_strength": nominal,
        "adjustment_factor": ca,
        "full_height_share": total / length,
        "opening_ratio": opening / h,
        "area_ratio": r,
        "effective_length": reduced,
    }
    if slender > 2.0 * (1 + 1e-6):
        ctx.warn(
            "slender_segment",
            "A segment is higher than twice its length: allowed only where the sheathing table permits it.",
        )
    if v["shear"] is not None:
        out["utilisation"] = v["shear"] / strength
        out["unit_shear"] = v["shear"] / (ca * total)
        out["end_uplift"] = v["shear"] * h / (ca * total)
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The shear is greater than the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear wall with openings in cold-formed steel framing, Type II (AISI S240)",
        version="1.0.0",
        summary=(
            "Shear strength of a sheathed cold-formed steel wall with door and window openings and hold-downs at its ends only: "
            "the adjustment factor for the openings, the unit shear along the plates and the uplift at the wall ends."
        ),
        keywords=(
            "perforated shear wall cold-formed steel",
            "Type II shear wall adjustment factor Ca",
            "shear wall with openings hold-down uplift",
            "percent full-height sheathing",
            "AISI S240 B5.2.2.2",
            "开洞剪力墙 冷弯薄壁型钢 折减系数",
            "轻钢龙骨 剪力墙 门窗洞口 抗剪",
            "剪力墙 抗拔 锚固力 洞口 AISI S240",
        ),
        inputs=(
            basis_param(),
            Param("wall_length", "Length of the wall with its openings.", unit="m", symbol="L", **_POS),
            Param("wall_height", "Height of the wall.", unit="m", symbol="h", hard_max=6.1, **_POS),
            Param("opening_height", "Clear height of the tallest opening.", unit="m", symbol="h_o", hard_min=0.0),
            Param(
                "segments",
                "Parts of the wall that are sheathed over the full height, one at each end.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(Param("length", "Length of the segment.", unit="m", symbol="L_i", hard_min=0.305),),
            ),
            Param(
                "unit_strength",
                "Nominal shear strength per unit length of the sheathing on a wall without openings.",
                unit="kN/m",
                symbol="v_n",
                **_POS,
            ),
            Param("shear", "Shear in the plane of the wall.", unit="kN", symbol="V", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("available_strength", "Available shear strength of the wall.", "kN", "V_a"),
            Output("nominal_strength", "Nominal shear strength of the wall.", "kN", "V_n"),
            Output("utilisation", "Shear over available strength.", "1", "V/V_a"),
            Output(
                "unit_shear", "Unit shear in the plates and collectors, and unit uplift between the ends.", "kN/m", "v"
            ),
            Output("end_uplift", "Uplift at each end from the shear at this level.", "kN", "C"),
            Output("adjustment_factor", "Adjustment factor for the openings.", "1", "C_a", intermediate=True),
            Output(
                "full_height_share",
                "Share of the length sheathed over the full height.",
                "1",
                "ΣL_i/L",
                intermediate=True,
            ),
            Output(
                "opening_ratio", "Height of the opening over the height of the wall.", "1", "h_o/h", intermediate=True
            ),
            Output("area_ratio", "Sheathing area ratio.", "1", "r", intermediate=True),
            Output(
                "effective_length", "Length of the segments, reduced where slender.", "m", "L_eff", intermediate=True
            ),
        ),
        formulas=(
            "V_n = C_a·v_n·L_eff",
            "C_a = F·L/ΣL_i ≤ 1, F = r/(3 − 2·r)",
            "r = 1/(1 + A_o/(h·ΣL_i)), A_o = h_o·(L − ΣL_i)",
            "L_eff = Σ L_i·min(1, 2·L_i/h)",
            "V_a = 0.65·V_n (LRFD), 0.70·V_n (LSD), V_n/2.00 (ASD)",
            "v = V/(C_a·ΣL_i), C = V·h/(C_a·ΣL_i)",
        ),
        assumptions=(
            "Every opening counts with the height of the tallest one. C_a from the equations of the commentary gives the table "
            "of the standard, rounded there to two decimals.",
            "Sheathing is steel sheet or wood structural panel, with screws not closer than 100 mm.",
            "The top and the bottom of the wall are level, and collectors run over its full length.",
        ),
        limitations=(
            "For wind, and for earthquakes only where AISI S400 is not required. Its own factors apply otherwise.",
            "Uplift from storeys above and from the roof is added, dead load may be taken off. The compression at the ends is separate.",
            "The standard gives no deflection of a wall with openings.",
        ),
        sources=(s240("B5.2.1.2, B5.2.2.2, B5.2.3, B5.2.4 and commentary to B5.2.2.2"),),
        related=("mechanical/G-7133", "mechanical/G-7134", "mechanical/G-7135"),
        formula=_formula,
    )
)
