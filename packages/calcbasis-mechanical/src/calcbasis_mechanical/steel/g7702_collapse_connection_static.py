"""mechanical/G-7702 — steel connection over a lost column, linear static procedure of UFC 4-023-03."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._collapse import collapse_manual, demand_factor

CALC_ID = "mechanical/G-7702"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    part, dead = v["part"], float(v["dead_load_factor"])
    factor = demand_factor(CALC_ID, v["connection"], part, v["depth"])
    least = v["least_factor"]
    if part == "secondary" and least is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: for a secondary connection, the load factor comes from the primary parts. No result is returned.",
            hint="Enter the smallest m-factor of the primary beams and connections next to the lost column.",
        )
    lowest = least if part == "secondary" else min(factor, least or factor)
    increase = 0.9 * lowest + 1.1
    near = dead * v["dead_moment"] + 0.5 * v["live_moment"]
    demand = increase * near + v["other_moment"]
    capacity = v["resistance_factor"] * factor * v["expected_moment"]
    out = {
        "moment_use": demand / capacity,
        "demand_factor": factor,
        "load_increase": increase,
        "moment_demand": demand,
        "moment_capacity": capacity,
    }
    if v["shear_strength"] is not None:
        out["shear_demand"] = 2.0 * (dead * v["dead_shear"] + 0.5 * v["live_shear"]) + v["other_shear"]
        out["shear_use"] = out["shear_demand"] / v["shear_strength"]
    worst = max(out["moment_use"], out.get("shear_use", 0.0))
    if worst > 1.0:
        ctx.warn(
            "connection_fails",
            "The connection cannot bridge the lost column in this procedure. Choose a stronger or more ductile connection, or a nonlinear analysis.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel beam connection over a lost column: linear static check with m-factors",
        version="1.0.0",
        summary="Check of a moment or shear connection of a steel frame after the loss of a column, with the ductility factor of the connection, the load increase factor and the separate check of the shear force.",
        keywords=(
            "alternate path method steel connection",
            "m-factor load increase factor progressive collapse",
            "column removal linear static procedure",
            "WUF reduced beam section shear tab collapse check",
            "拆除构件法 钢节点 线性静力",
            "抗连续倒塌 m 系数 荷载放大系数",
            "拆柱 梁柱连接 验算",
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
                "part",
                "primary: the connection carries the load over the lost column. secondary: it only follows the movement.",
                kind="choice",
                choices=("primary", "secondary"),
                default="primary",
                default_reason="Part of the moment frame.",
            ),
            Param(
                "depth",
                "Depth of the beam. For double angles and shear tabs, the depth of the bolt group.",
                unit="mm",
                symbol="d",
                **_POS,
            ),
            Param(
                "expected_moment",
                "Expected moment strength of the connection, or of the beam if that is lower, with the expected yield strength.",
                unit="kN*m",
                symbol="Q_CE",
                **_POS,
            ),
            Param(
                "resistance_factor",
                "Resistance factor for this strength.",
                unit="1",
                symbol="φ",
                default=0.9,
                default_reason="Bending of steel.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "dead_moment",
                "Moment from the dead load of the bays next to the lost column, from an elastic frame without the column.",
                unit="kN*m",
                symbol="M_D",
                **_POS,
            ),
            Param("live_moment", "The same for the live load.", unit="kN*m", symbol="M_L", hard_min=0.0),
            Param(
                "other_moment",
                "Factored moment from all other bays and the small sideways load.",
                unit="kN*m",
                symbol="M_o",
                default=0.0,
                default_reason="Bays next to the column only.",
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
                "least_factor",
                "Smallest m-factor of the other primary beams and connections next to the lost column.",
                unit="1",
                symbol="m_o",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "shear_strength",
                "Design shear strength of the connection, with the minimum material strength. Entered: the shear is checked.",
                unit="kN",
                symbol="V_c",
                required=False,
                **_POS,
            ),
            Param(
                "dead_shear",
                "Shear from the dead load, from the same frame.",
                unit="kN",
                symbol="V_D",
                default=0.0,
                default_reason="Not checked.",
                hard_min=0.0,
            ),
            Param(
                "live_shear",
                "Shear from the live load.",
                unit="kN",
                symbol="V_L",
                default=0.0,
                default_reason="Not checked.",
                hard_min=0.0,
            ),
            Param(
                "other_shear",
                "Factored shear from all other bays.",
                unit="kN",
                symbol="V_o",
                default=0.0,
                default_reason="Bays next to the column only.",
            ),
        ),
        outputs=(
            Output("moment_use", "Moment over the capacity. At most 1.", "1", "η_M"),
            Output("shear_use", "Shear over the shear strength. At most 1.", "1", "η_V"),
            Output("demand_factor", "m-factor of the connection.", "1", "m"),
            Output("load_increase", "Load increase factor for the moment.", "1", "Ω_LD"),
            Output("moment_demand", "Moment with the increased load.", "kN*m", "Q_UD"),
            Output("moment_capacity", "Capacity with the m-factor.", "kN*m", "M_c"),
            Output("shear_demand", "Shear with the load increase factor of 2.", "kN", "Q_UF"),
        ),
        formulas=(
            "m = m_a − m_b·d, by connection, d in inches",
            "m_LIF = min(m; m_o); secondary: m_LIF = m_o",
            "Ω_LD = 0.9·m_LIF + 1.1; Ω_LF = 2",
            "Q_UD = Ω_LD·(γ·M_D + 0.5·M_L) + M_o; M_c = φ·m·Q_CE",
            "Q_UF = Ω_LF·(γ·V_D + 0.5·V_L) + V_o",
            "η_M = Q_UD/M_c; η_V = Q_UF/V_c",
        ),
        assumptions=(
            "The forces come from an elastic model of the frame without the column.",
            "The frame is regular enough for a linear static analysis.",
        ),
        limitations=(
            "The table of the manual gives m between 1.5 and about 11. The factor holds for the connection. Check the beam with its own m-factor too, and enter it as the smallest one if it is lower.",
            "Columns are checked separately. Above half of their axial strength they count without ductility.",
            "The snow load may replace the live load, with 0.2 in place of 0.5. Enter 0.4 times the snow action as live action.",
            "A frame with irregular shape and high demand needs a nonlinear analysis.",
            "This is the edition of July 2009 as first issued. Later changes exist, so check the edition that your project uses.",
        ),
        sources=(
            collapse_manual(
                "Sections 3-2.11 and 5-4, Tables 3-4 and 5-1, pages 45 to 53 and 69 to 71; Tables E-2 and E-3, page 130"
            ),
        ),
        related=(
            "mechanical/G-7701",
            "mechanical/G-7703",
        ),
        formula=_formula,
    )
)
