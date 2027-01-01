"""mechanical/J-7303 — toothed-plate connector with a bolt (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, GAMMA_JOINT, K_MOD, RHO_K, en1995

CALC_ID = "mechanical/J-7303"


def _formula(v, ctx):
    size, tooth, cast = v["connector_size"], v["tooth_depth"], v["type"] == "c10_c11"
    least = max((1.5 if cast else 1.1) * size, 7.0 * v["bolt_diameter"], 80.0)
    end = least if v["end_distance"] is None else v["end_distance"]
    if end < least * (1.0 - 1e-9):
        ctx.warn("short_end", "The end distance is below the least one of the standard.")
    thin = min(1.0, v["side_thickness"] / (3.0 * tooth))
    if v["middle_thickness"] is not None:
        thin = min(thin, v["middle_thickness"] / (5.0 * tooth))
    near = min(1.0, end / ((2.0 if cast else 1.5) * size))
    dense = min(1.5, v["density"] / 350.0)
    one = (25.0 if cast else 18.0) * thin * near * dense * size**1.5 / 1000.0
    joint = v["connectors"] * (one + v["bolt_capacity"])
    design = v["modification_factor"] * joint / v["material_factor"]
    out = {
        "connector_capacity": one,
        "joint_capacity": joint,
        "design_capacity": design,
        "thickness_factor": thin,
        "end_factor": near,
        "density_factor": dense,
        "least_end_distance": least,
    }
    if v["force"] is not None:
        out["utilization"] = v["force"] / design
        if v["force"] > design * (1.0 + 1e-9):
            ctx.warn("overloaded", "The joint is not strong enough. Use more or larger connectors.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Toothed-plate connector with a bolt (Eurocode 5)",
        version="1.0.0",
        summary="Strength of a toothed-plate connector of type C1 to C11 pressed between timbers, added to the strength of its bolt.",
        keywords=(
            "toothed-plate connector",
            "bulldog connector",
            "shear connector",
            "齿盘",
            "齿环",
            "连接件",
            "EN 1995-1-1",
            "EN 912",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "type",
                "c1_to_c9: stamped plates with bent teeth. c10_c11: cast rings with spikes.",
                kind="choice",
                choices=("c1_to_c9", "c10_c11"),
            ),
            Param(
                "connector_size",
                "Diameter of a round connector, side of a square one, or the square root of both sides of an oval or rectangular one.",
                unit="mm",
                symbol="d_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tooth_depth",
                "Depth to which the teeth enter the timber.",
                unit="mm",
                symbol="h_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_thickness",
                "Thickness of the outer member.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "middle_thickness",
                "Thickness of the inner member with connectors on both sides, if there is one.",
                unit="mm",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_diameter",
                "Diameter of the bolt.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "end_distance",
                "Distance to the loaded end. Without it the least distance of the standard is used.",
                unit="mm",
                symbol="a_3,t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            RHO_K,
            Param(
                "bolt_capacity",
                "Characteristic capacity of the bolt in the same shear plane, from mechanical/J-7201 or J-7202.",
                unit="kN",
                symbol="F_b,Rk",
                required=False,
                default=0.0,
                default_reason="connector alone",
                hard_min=0.0,
            ),
            Param(
                "connectors",
                "Number of connectors with their bolts that act together.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one connector",
                hard_min=1.0,
                whole=True,
            ),
            K_MOD,
            GAMMA_JOINT,
            Param(
                "force",
                "Design force on the joint.",
                unit="kN",
                symbol="F_Ed",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("connector_capacity", "Characteristic capacity of one connector.", "kN", "F_v,Rk"),
            Output("joint_capacity", "Characteristic capacity of all connectors with bolts.", "kN", "F_Rk"),
            Output("design_capacity", "Design capacity of the joint.", "kN", "F_Rd"),
            Output("thickness_factor", "Factor for thin members.", "1", "k_1"),
            Output("end_factor", "Factor for the end distance.", "1", "k_2"),
            Output("density_factor", "Factor for the density.", "1", "k_3"),
            Output("least_end_distance", "Least distance to the loaded end.", "mm", "a_min"),
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
        ),
        formulas=(
            "F_v,Rk = c·k_1·k_2·k_3·d_c^1.5, c = 18 (C1 to C9) or 25 (C10, C11), in N and mm",
            "k_1 = min(1, t_1/(3·h_e), t_2/(5·h_e))",
            "k_2 = min(1, a_3,t/(1.5·d_c)) or min(1, a_3,t/(2·d_c)) for C10, C11",
            "a_min = max(1.1·d_c, 7·d, 80 mm), 1.5·d_c for C10, C11",
            "k_3 = min(1.5, ρ_k/350)",
            "F_Rd = k_mod·n·(F_v,Rk + F_b,Rk)/γ_M",
        ),
        assumptions=(
            "Connector and bolt reach their strength together, as the standard allows.",
            "The end distance that is given counts in k_2. The standard writes its least value there.",
        ),
        limitations=(
            EC5_SCOPE,
            "For several connectors in a row along the grain take the effective number of 8.9(12) (mechanical/J-7302).",
            "Keep the spacings of Tables 8.8 and 8.9 and the washers and bolts of 10.4.3.",
            "The standard mentions connectors of type C to EN 912 and EN 14545 only.",
        ),
        sources=(en1995("8.10", "Equations 8.72 to 8.78."),),
        related=(
            "mechanical/J-7302",
            "mechanical/J-7201",
            "mechanical/J-7202",
            "mechanical/J-7208",
        ),
        formula=_formula,
    )
)
