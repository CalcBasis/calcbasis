"""mechanical/G-7623 — radial forces between the deck and a curved composite girder, AASHTO LRFD 6.10.10 after design example 3 of the FHWA handbook."""

from __future__ import annotations

from math import hypot

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7623"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    if max(v["end_length"], v["pier_length"] or 0.0) > v["radius"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the region turns by more than 1 rad, so F = P·L/R does not hold. No result is returned.",
            hint="Check radius and the lengths, or find the radial force from a full model.",
        )
    radius, deck = v["radius"], v["effective_width"] * v["slab_thickness"] * v["concrete_strength"] / 1000.0
    range1 = v["flange_area"] * v["flange_stress_range"] * v["brace_spacing"] / (v["deck_length"] * radius) / 1000.0
    range2 = 0.0
    if v["frame_force_range"] is not None:
        range2 = v["frame_force_range"] / v["deck_length"]
    span_force = min(0.85 * deck, v["steel_force"])
    end_radial = span_force * v["end_length"] / radius
    out = {
        "radial_range": max(range1, range2),
        "end_radial_force": end_radial,
        "end_shear_force": hypot(span_force, end_radial),
        "bending_radial_range": range1,
        "deck_force": span_force,
    }
    if v["pier_length"] is not None:
        negative = min(0.45 * deck, v["pier_steel_force"] or v["steel_force"])
        total = span_force + negative
        radial = total * v["pier_length"] / radius
        out |= {
            "pier_radial_force": radial,
            "pier_shear_force": hypot(total, radial),
            "pier_deck_force": total,
        }
    if v["end_length"] / radius > 0.5 or (v["pier_length"] or 0.0) / radius > 0.5:
        ctx.warn(
            "tight_curve",
            "The region turns by more than 0.5 rad: the radial force F = P·L/R is then only a rough value.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radial forces on the shear studs of a curved composite girder (AASHTO LRFD)",
        version="1.0.0",
        summary="Radial fatigue shear range and radial deck forces that the shear studs of a horizontally curved composite girder carry on top of the longitudinal shear, for the end region and the region next to a pier.",
        keywords=(
            "AASHTO 6.10.10.1.2 radial fatigue shear range",
            "curved girder shear connector radial force",
            "horizontally curved composite girder studs",
            "total radial force concrete deck curved bridge",
            "曲线组合梁 径向力 剪力连接件",
            "弯桥 栓钉 径向剪力 疲劳",
            "曲线梁桥 桥面板 径向力",
        ),
        inputs=(
            Param("radius", "Smallest radius of the girder in the region.", unit="m", symbol="R", **_POS),
            Param("flange_area", "Area of the bottom flange.", unit="mm^2", symbol="A_bot", **_POS),
            Param(
                "flange_stress_range",
                "Range of the longitudinal stress in the bottom flange with the Fatigue I load factor, without lateral bending.",
                unit="MPa",
                symbol="Δσ",
                hard_min=0.0,
            ),
            Param("brace_spacing", "Distance between the cross-frames.", unit="m", symbol="l", **_POS),
            Param("effective_width", "Effective width of the deck.", unit="mm", symbol="b_s", **_POS),
            Param("slab_thickness", "Thickness of the deck.", unit="mm", symbol="t_s", **_POS),
            Param("concrete_strength", "Compressive strength of the deck concrete.", unit="MPa", symbol="f'_c", **_POS),
            Param(
                "steel_force",
                "Yield force of the steel section at the largest positive moment, ΣF_y·A.",
                unit="kN",
                symbol="P_2p",
                **_POS,
            ),
            Param(
                "end_length",
                "Arc length from the end of the girder to the largest positive live load moment.",
                unit="m",
                symbol="L_p",
                **_POS,
            ),
            Param(
                "pier_length",
                "Arc length from that point to the inner support.",
                unit="m",
                symbol="L_n",
                required=False,
                **_POS,
            ),
            Param(
                "pier_steel_force",
                "Yield force of the steel section at the inner support. Left out: as in the span.",
                unit="kN",
                symbol="P_1n",
                required=False,
                **_POS,
            ),
            Param(
                "frame_force_range",
                "Range of the net cross-frame force at the top flange, with the load factor. Needed for a skew above 20 degrees.",
                unit="kN",
                symbol="F_rc",
                required=False,
                **_POS,
            ),
            Param(
                "deck_length",
                "Length of deck that takes the force of one brace point.",
                unit="mm",
                symbol="w",
                default=1219.2,
                default_reason="48 in, the value in the example.",
                **_POS,
            ),
        ),
        outputs=(
            Output("radial_range", "Radial fatigue shear range per length.", "kN/mm", "F_fat"),
            Output("end_radial_force", "Radial deck force, end region.", "kN", "F_p"),
            Output("end_shear_force", "Total force for the studs, end region.", "kN", "P_e"),
            Output("pier_radial_force", "Radial deck force, region next to the pier.", "kN", "F_T"),
            Output("pier_shear_force", "Total force for the studs, region next to the pier.", "kN", "P_i"),
            Output("bending_radial_range", "Radial range from curvature alone.", "kN/mm", "F_fat1", intermediate=True),
            Output(
                "deck_force", "Longitudinal deck force at the largest positive moment.", "kN", "P_p", intermediate=True
            ),
            Output(
                "pier_deck_force",
                "Longitudinal force to anchor in the region next to the pier.",
                "kN",
                "P_T",
                intermediate=True,
            ),
        ),
        formulas=(
            "F_fat1 = A_bot·Δσ·l/(w·R), F_fat2 = F_rc/w",
            "F_fat = max(F_fat1, F_fat2)",
            "P_p = min(0.85·f'_c·b_s·t_s, P_2p), F_p = P_p·L_p/R",
            "P_e = √(P_p² + F_p²)",
            "P_n = min(0.45·f'_c·b_s·t_s, P_1n), P_T = P_p + P_n",
            "F_T = P_T·L_n/R, P_i = √(P_T² + F_T²)",
        ),
        assumptions=(
            "The bridge has a skew of at most 20 degrees when no cross-frame force is given.",
            "The girder is composite over its full length.",
        ),
        limitations=(
            "This gives the radial parts only. Put radial_range and the radial forces into mechanical/G-7189 for the pitch and the number of studs.",
            "At end diaphragms a shorter deck length than 48 in may apply. Check the specification.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "curved_i",
                "7.14 (pages 132 to 142)",
                "The example gives F_fat = 0.17 kip/in, F_p = 346.1 kip, F_T = 658 kip and totals of 3,415 and 5,237 kip.",
            ),
        ),
        related=(
            "mechanical/G-7189",
            "mechanical/G-7615",
            "mechanical/G-7183",
        ),
        formula=_formula,
    )
)
