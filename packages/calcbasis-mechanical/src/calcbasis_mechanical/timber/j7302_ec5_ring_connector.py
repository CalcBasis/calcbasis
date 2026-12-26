"""mechanical/J-7302 — split rings and shear plates in timber (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, GAMMA_JOINT, GRAIN_ANGLE, K_MOD, RHO_K, en1995, missing, scope_error

CALC_ID = "mechanical/J-7302"


def _formula(v, ctx):
    ring, deep, angle = v["connector_diameter"], v["embedment_depth"], v["angle"]
    outer, inner = v["outer_thickness"], v["inner_thickness"]
    if outer < 2.25 * deep * (1.0 - 1e-9) or (inner is not None and inner < 3.75 * deep * (1.0 - 1e-9)):
        raise scope_error(
            CALC_ID,
            f"the members are too thin: {2.25 * deep:.0f} mm outside and {3.75 * deep:.0f} mm inside are the least.",
            "Use thicker members or a connector that is not so deep.",
        )
    loaded, steep = v["end"] == "loaded", angle > 30.0
    single = v["in_row"] == 1 and v["rows"] == 1
    thick = min(1.0, outer / (3.0 * deep), 1.0 if inner is None else inner / (5.0 * deep))
    dense = min(1.75, v["density"] / 350.0)
    end = 1.0
    if loaded and not steep:
        if v["end_distance"] is None:
            raise missing(CALC_ID, "a loaded end needs end_distance.", "Give the distance to the end of the member.")
        if v["end_distance"] < 1.5 * ring * (1.0 - 1e-9):
            raise scope_error(
                CALC_ID,
                f"the end distance is below the least one of {1.5 * ring:.0f} mm.",
                "Move the connector inward.",
            )
        end = min(1.25 if single else 1.0, v["end_distance"] / (2.0 * ring))
    shear_out = thick * end * dense * (1.1 if v["side_member"] == "steel" else 1.0) * 35.0 * ring**1.5
    crush = thick * dense * deep * 31.5 * ring
    along = crush if single and not loaded and not steep else min(shear_out, crush)
    sine, cosine = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    slanted = along / ((1.3 + 0.001 * ring) * sine**2 + cosine**2)
    row = v["in_row"]
    counted = 1.0 if row == 1 else 2.0 + (1.0 - row / 20.0) * (row - 2.0)
    design = v["modification_factor"] / v["material_factor"] * (0.2 + 0.8 * v["spacing_factor"])
    design *= counted * v["rows"] * v["shear_planes"] * slanted / 1000.0
    if v["force"] > design * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joint is not strong enough.")
    return {
        "parallel_capacity": along / 1000.0,
        "connector_capacity": slanted / 1000.0,
        "thickness_factor": thick,
        "end_factor": end,
        "density_factor": dense,
        "effective_number": counted,
        "design_capacity": design,
        "utilization": v["force"] / design,
        "least_spacing": (1.2 + 0.8 * cosine) * ring * v["spacing_factor"],
        "least_row_spacing": 1.2 * ring,
        "least_end_distance": (1.5 if loaded else 1.2 if not steep else 0.4 + 1.6 * sine) * ring,
        "least_loaded_edge": (0.6 + 0.2 * sine) * ring,
        "least_free_edge": 0.6 * ring,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Split rings and shear plates in timber (Eurocode 5)",
        version="1.0.0",
        summary="Capacity of ring connectors of type A and shear plates of type B with end distance, member thickness, density, angle to the grain and connectors in a row.",
        keywords=(
            "split ring",
            "shear plate",
            "ring connector",
            "EN 912",
            "bolted timber joint",
            "裂环",
            "剪板",
            "环形连接件",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "connector_diameter",
                "Diameter of the connector.",
                unit="mm",
                symbol="d_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "embedment_depth",
                "Depth of the connector in the member.",
                unit="mm",
                symbol="h_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_thickness",
                "Thickness of the outer member.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_thickness",
                "Thickness of the inner member with connectors on both sides, if there is one.",
                unit="mm",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            RHO_K,
            GRAIN_ANGLE,
            Param(
                "end",
                "loaded: the force pushes toward the end of the member. unloaded: away from it.",
                kind="choice",
                choices=("loaded", "unloaded"),
            ),
            Param(
                "end_distance",
                "Distance of the connector from the loaded end.",
                unit="mm",
                symbol="a_3,t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_member",
                "What the member is joined to.",
                kind="choice",
                choices=("timber", "steel"),
                required=False,
                default="timber",
                default_reason="timber to timber",
            ),
            Param(
                "in_row",
                "Connectors in a row along the grain.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one connector",
                hard_min=1.0,
                whole=True,
                hard_max=20.0,
            ),
            Param(
                "rows",
                "Rows side by side.",
                symbol="n_r",
                required=False,
                default=1.0,
                default_reason="one row",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "shear_planes",
                "Shear planes with connectors.",
                symbol="n_s",
                required=False,
                default=1.0,
                default_reason="one plane",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "spacing_factor",
                "Share of the full spacing along the grain, if the connectors stand closer.",
                symbol="k_s,red",
                hard_min=0.5,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="full spacing",
            ),
            K_MOD,
            GAMMA_JOINT,
            Param(
                "force",
                "Design force on the joint.",
                unit="kN",
                symbol="F_d",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("parallel_capacity", "Characteristic capacity of one connector along the grain.", "kN", "F_v,0,Rk"),
            Output("connector_capacity", "The same at the angle of the force.", "kN", "F_v,α,Rk"),
            Output("thickness_factor", "Factor for the thickness of the members.", "1", "k_1"),
            Output("end_factor", "Factor for the end distance.", "1", "k_2"),
            Output("density_factor", "Factor for the density.", "1", "k_3"),
            Output("effective_number", "Connectors of a row that count.", "1", "n_ef"),
            Output("design_capacity", "Design capacity of the joint.", "kN", "F_Rd"),
            Output("utilization", "Utilization, 0 without a force.", "1", "U"),
            Output("least_spacing", "Spacing along the grain.", "mm", "a_1"),
            Output("least_row_spacing", "Spacing across the grain.", "mm", "a_2"),
            Output("least_end_distance", "Distance to the end, loaded or not.", "mm", "a_3"),
            Output("least_loaded_edge", "Distance to the edge that the force pushes to.", "mm", "a_4,t"),
            Output("least_free_edge", "Distance to the other edge.", "mm", "a_4,c"),
        ),
        formulas=(
            "F_v,0,Rk = min(k_1·k_2·k_3·k_4·35·d_c^1.5, k_1·k_3·h_e·31.5·d_c) in N and mm",
            "k_1 = min(1, t_1/(3·h_e), t_2/(5·h_e)), k_3 = min(1.75, ρ_k/350)",
            "k_2 = min(k_a, a_3,t/(2·d_c)) at a loaded end with α ≤ 30°, else 1; k_a = 1.25 for one connector per plane, else 1",
            "k_4 = 1.0 (timber), 1.1 (steel)",
            "F_v,α,Rk = F_v,0,Rk/((1.3 + 0.001·d_c)·sin²α + cos²α)",
            "F_Rd = k_mod/γ_M·(0.2 + 0.8·k_s,red)·n_ef·n_r·n_s·F_v,α,Rk, n_ef = 2 + (1 - n/20)·(n - 2)",
        ),
        assumptions=(
            "Connectors of type A or B to EN 912 and EN 14545, each with its bolt and washers.",
            "The effective number of a row counts for every direction of the force, which is safe across the grain.",
        ),
        limitations=(
            EC5_SCOPE,
            "Toothed plates of type C follow other rules.",
            "The bolt adds nothing to the capacity, but it must hold the members together: use washers at both ends.",
            "For a force at an angle to the grain check splitting with mechanical/J-7210, and the net section of the member behind the grooves.",
        ),
        sources=(en1995("8.9, Table 8.7", "Equations 8.61 to 8.71."),),
        related=(
            "mechanical/J-7505",
            "mechanical/J-7206",
            "mechanical/J-7210",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
