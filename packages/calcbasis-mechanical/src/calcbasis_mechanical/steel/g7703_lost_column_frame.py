"""mechanical/G-7703 — steel frame that bridges a lost column with plastic hinges, nonlinear static factor of UFC 4-023-03."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._collapse import collapse_manual, rotation_limit

CALC_ID = "mechanical/G-7703"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    left, right = v["left_span"], v["right_span"]
    limit = rotation_limit(CALC_ID, v["connection"], "primary", v["depth"])
    strength, modulus = v["expected_yield"], v["plastic_modulus"]
    beam = strength * modulus / 1.0e6  # kN m
    # End rotation of a beam in double bending when both ends just yield: M L / (6 E I)
    onset = beam * 1.0e6 * max(left, right) * 1000.0 / (6.0 * v["elastic_modulus"] * v["inertia"])
    ratio = limit / onset
    if v["least_ratio"] is not None:
        ratio = min(ratio, v["least_ratio"])
    increase = 1.08 + 0.76 / (ratio + 0.83)
    moment = v["resistance_factor"] * min(beam, v["connection_moment"] or beam)
    demand = increase * (float(v["dead_load_factor"]) * v["dead_load"] + 0.5 * v["live_load"])
    # Work of the load over both beams, drop d: w (L1 + L2) d / 2 = 2 M d (1/L1 + 1/L2)
    capacity = 4.0 * moment / (left * right)
    out = {
        "use": demand / capacity,
        "load_increase": increase,
        "load_demand": demand,
        "load_capacity": capacity,
        "rotation_limit": limit,
        "yield_rotation": onset,
        "rotation_ratio": ratio,
        "hinge_moment": moment,
        "drop_limit": (limit + onset) * min(left, right) * 1000.0,
        "end_shear": demand * max(left, right) / 2.0 + 2.0 * moment / min(left, right),
    }
    if v["plastic_rotation"] is not None:
        out["rotation_use"] = v["plastic_rotation"] / limit
        if out["rotation_use"] > 1.0:
            ctx.warn("too_much_rotation", "The plastic rotation is above the limit of the connection.")
    if out["use"] > 1.0:
        ctx.warn(
            "beams_too_weak",
            "The beams of one storey cannot carry their own load over the lost column. Use stronger beams or connections.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel frame over a lost column: plastic hinges and dynamic increase factor",
        version="1.0.0",
        summary="Load that the beams of a moment frame can carry in each storey after the column between two bays is lost, against the floor load with the dynamic increase factor from the rotation that the connections allow.",
        keywords=(
            "column removal moment frame plastic mechanism",
            "dynamic increase factor nonlinear static progressive collapse",
            "lost column steel frame bridging",
            "plastic rotation limit connection collapse",
            "抽柱 钢框架 塑性铰 承载力",
            "抗连续倒塌 动力放大系数 塑性转角",
            "失去一根柱 钢梁 跨越",
        ),
        inputs=(
            Param(
                "connection",
                "Connection of the beam to the column, with its weakest part for tees and angles. wuf: welded flanges and bolted web of the older kind.",
                kind="choice",
                choices=(
                    "improved_wuf_bolted_web",
                    "reduced_beam_section",
                    "wuf",
                    "side_plate",
                    "split_tee_bolt_shear",
                    "split_tee_bolt_tension",
                    "split_tee_tee_tension",
                    "split_tee_tee_flexure",
                    "double_angle_bolt_shear",
                    "double_angle_bolt_tension",
                    "double_angle_flexure",
                    "shear_tab",
                ),
            ),
            Param(
                "depth",
                "Depth of the beam. For double angles and shear tabs, the depth of the bolt group.",
                unit="mm",
                symbol="d",
                **_POS,
            ),
            Param("left_span", "Span of the beam on one side of the lost column.", unit="m", symbol="L_1", **_POS),
            Param("right_span", "Span on the other side.", unit="m", symbol="L_2", **_POS),
            Param(
                "dead_load", "Dead load on the beams of one storey, cladding included.", unit="kN/m", symbol="D", **_POS
            ),
            Param(
                "live_load",
                "Live load on these beams, reduced as the building code allows.",
                unit="kN/m",
                symbol="L",
                hard_min=0.0,
            ),
            Param(
                "dead_load_factor",
                "Factor of the dead load. Take 0.9 where the dead load helps.",
                kind="choice",
                choices=("1.2", "0.9"),
                default="1.2",
                default_reason="Dead load acts against the frame.",
            ),
            Param(
                "expected_yield",
                "Expected yield strength of the beam. The example of the manual takes 1.1 times the minimum for ASTM A992.",
                unit="MPa",
                symbol="f_ye",
                **_POS,
            ),
            Param("plastic_modulus", "Plastic section modulus of the beam.", unit="mm^3", symbol="Z", **_POS),
            Param("inertia", "Moment of inertia of the beam.", unit="mm^4", symbol="I", **_POS),
            Param(
                "connection_moment",
                "Expected moment strength of the connection, if it is below that of the beam.",
                unit="kN*m",
                symbol="M_c",
                required=False,
                **_POS,
            ),
            Param(
                "resistance_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ",
                default=0.9,
                default_reason="Bending of steel.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "least_ratio",
                "Smallest ratio of allowed plastic rotation to yield rotation of the other primary parts next to the lost column.",
                unit="1",
                symbol="ρ_o",
                required=False,
                **_POS,
            ),
            Param(
                "plastic_rotation",
                "Greatest plastic rotation from a nonlinear analysis.",
                unit="rad",
                symbol="θ_p",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("use", "Increased load over the plastic capacity. At most 1.", "1", "η"),
            Output("rotation_use", "Plastic rotation over its limit. At most 1.", "1", "η_θ"),
            Output("load_increase", "Dynamic increase factor.", "1", "Ω_N"),
            Output("load_demand", "Increased load per storey.", "kN/m", "G_N"),
            Output("load_capacity", "Load at which the beams of one storey form a mechanism.", "kN/m", "w_p"),
            Output("rotation_limit", "Greatest plastic rotation of the connection.", "rad", "θ_a"),
            Output("yield_rotation", "End rotation of the beam at yield.", "rad", "θ_y"),
            Output("rotation_ratio", "Ratio behind the increase factor.", "1", "ρ"),
            Output("hinge_moment", "Moment of a plastic hinge.", "kN*m", "M_h"),
            Output("drop_limit", "Movement of the point above the lost column at the rotation limit.", "mm", "δ_a"),
            Output("end_shear", "Shear at the beam ends in the mechanism, on the safe side.", "kN", "V"),
        ),
        formulas=(
            "θ_a = a − b·d, by connection, d in inches",
            "θ_y = f_ye·Z·max(L_1; L_2)/(6·E·I); ρ = min(θ_a/θ_y; ρ_o)",
            "Ω_N = 1.08 + 0.76/(ρ + 0.83)",
            "G_N = Ω_N·(γ·D + 0.5·L)",
            "M_h = φ·min(f_ye·Z; M_c)",
            "w_p = 4·M_h/(L_1·L_2)",
            "δ_a = (θ_a + θ_y)·min(L_1; L_2)",
            "V = G_N·max(L_1; L_2)/2 + 2·M_h/min(L_1; L_2)",
            "η = G_N/w_p; η_θ = θ_p/θ_a",
        ),
        assumptions=(
            "Every storey above the lost column has the same beams on both sides and carries its own floor.",
            "Hinges form at both ends of each beam. The connections over the lost column resist a moment from below as well.",
            "The columns and joints next to the lost column stay elastic.",
        ),
        limitations=(
            "This is a first check with a rigid-plastic mechanism. The manual asks for a model of the whole frame with small sideways loads.",
            "The tension that a deeply sagging beam develops is left out, on the safe side.",
            "A hinge between the ends of a beam forms only where the floor load is great against the hinge moment. Check it for long beams.",
            "Corner columns have a beam on one side only in each direction and are not covered.",
            "This is the edition of July 2009 as first issued. Later changes exist, so check the edition that your project uses.",
        ),
        sources=(
            collapse_manual(
                "Sections 3-2.12 and 5-4, Tables 3-5 and 5-2, pages 53 to 57 and 69 to 72; Table E-8, page 148",
                "The plastic mechanism and the yield rotation follow from statics.",
            ),
        ),
        related=(
            "mechanical/G-7702",
            "mechanical/G-7704",
        ),
        formula=_formula,
    )
)
