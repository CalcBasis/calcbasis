"""mechanical/F-4409 — open-centre (underlapped) four-way valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import DENSITY, SHARP_EDGE_CD, UFL_ORIFICE, positive

CALC_ID = "mechanical/F-4409"

UNDERLAP = Source(
    title="CalcBasis derivation: four open edges of an underlapped spool",
    license_status="own_derivation",
    note="Each side of the load has one opening and one closing edge; the load flow is the difference of the two.",
)


def _formula(v, ctx):
    lap, x, ps, pl = v["underlap"], v["spool_position"], v["supply_pressure"], v["load_pressure"]
    if abs(x) > lap:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: beyond the underlap only two edges are open. No result is returned.",
            hint="Use mechanical/F-4402 for larger openings, with the opening from the edge.",
        )
    if abs(pl) >= ps:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load pressure must stay below the supply pressure. No result is returned.",
            hint="The load pressure is the difference between the two ports of the cylinder or motor.",
        )
    # flow of one edge per mm of opening, L/min, at 1 bar of "ps ∓ pL"
    unit = 60.0 * v["discharge_coefficient"] * v["area_gradient"] / 1000.0 * math.sqrt(1e5 / v["density"])
    forward = unit * (lap + x) * math.sqrt(ps - pl)
    back = unit * (lap - x) * math.sqrt(ps + pl)
    centre = 2.0 * unit * lap * math.sqrt(ps)
    return {
        "load_flow": forward - back,
        "supply_flow": forward + back,
        "centre_flow": centre,
        "centre_loss": centre * ps / 600.0,
        "flow_gain": 2.0 * unit * math.sqrt(ps),
        "flow_pressure_coefficient": unit * lap / math.sqrt(ps),
        "pressure_gain": 2.0 * ps / lap,
        "blocked_pressure": ps * 2.0 * lap * x / (lap**2 + x**2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Open-centre servo valve: load flow, centre flow and gains",
        version="1.0.0",
        summary=(
            "Load flow, supply flow and valve coefficients of a four-way valve whose edges are all open in the "
            "centre, and the power it wastes at rest compared with the stiffness it gives."
        ),
        keywords=(
            "open center valve",
            "underlapped spool",
            "underlap valve",
            "open centre servo valve",
            "valve coefficients underlap",
            "正开口阀",
            "正开口四边滑阀",
            "负遮盖",
            "零位泄漏流量",
            "阀系数",
        ),
        inputs=(
            positive("underlap", "Opening of every edge in the centre.", "mm", "U"),
            Param(
                "spool_position", "Way of the spool from the centre, not more than the underlap.", unit="mm", symbol="x"
            ),
            positive(
                "area_gradient", "Opening width of an edge: circumference of the spool for a full ring.", "mm", "w"
            ),
            positive("supply_pressure", "Supply pressure, less the return pressure.", "bar", "p_S"),
            Param(
                "load_pressure",
                "Pressure difference at the load.",
                unit="bar",
                symbol="p_L",
                required=False,
                default=0.0,
                default_reason="load without resistance",
            ),
            DENSITY,
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the edges.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp edge",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("load_flow", "Flow to the load.", "L/min", "Q_L"),
            Output("supply_flow", "Flow taken from the supply.", "L/min", "Q_S"),
            Output("centre_flow", "Flow through the valve at rest.", "L/min", "Q_c"),
            Output("centre_loss", "Power lost at rest.", "kW", "P_c"),
            Output("flow_gain", "Load flow per way of the spool.", "L/min/mm", "K_q"),
            Output(
                "flow_pressure_coefficient",
                "Load flow lost per bar of load pressure, in the centre.",
                "L/min/bar",
                "K_c",
            ),
            Output(
                "pressure_gain", "Load pressure per way of the spool with closed ports, in the centre.", "bar/mm", "K_p"
            ),
            Output("blocked_pressure", "Load pressure with closed ports at this position.", "bar", "p_L0"),
        ),
        formulas=(
            "Q_1 = C_d·w·(U + x)·√[(p_S − p_L)/ρ], Q_2 = C_d·w·(U − x)·√[(p_S + p_L)/ρ]",
            "Q_L = Q_1 − Q_2, Q_S = Q_1 + Q_2",
            "Q_c = 2·C_d·w·U·√(p_S/ρ), P_c = p_S·Q_c",
            "K_q = 2·C_d·w·√(p_S/ρ), K_c = C_d·w·U/√(p_S·ρ), K_p = 2·p_S/U",
            "p_L0 = p_S·2·U·x/(U² + x²)",
        ),
        assumptions=(
            ("All four edges are equal and have the same underlap; the load has equal areas."),
            ("The flow at the edges is turbulent."),
        ),
        limitations=(
            ("At very small openings the flow turns laminar and is lower than shown."),
            ("For single-rod cylinders the two sides differ, see mechanical/F-4405."),
        ),
        sources=(
            UNDERLAP,
            UFL_ORIFICE,
        ),
        related=(
            "mechanical/F-4402",
            "mechanical/F-4403",
            "mechanical/F-4006",
            "mechanical/F-8306",
        ),
        formula=_formula,
    )
)
