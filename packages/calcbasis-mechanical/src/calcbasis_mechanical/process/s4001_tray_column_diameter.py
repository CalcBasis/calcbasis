"""mechanical/S-4001 — diameter of a tray column from flooding."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import NPTEL_TRAY, TRIESTE, liquid_heavier, positive, share

CALC_ID = "mechanical/S-4001"


def suggested_spacing(diameter: float) -> float:
    """Tray spacing (mm) by the diameter of the column (m)."""
    if diameter <= 1.0:
        return 500.0
    if diameter <= 3.0:
        return 600.0
    return 750.0 if diameter <= 4.0 else 900.0


def _formula(v, ctx):
    rv, rl = v["vapor_density"], v["liquid_density"]
    liquid_heavier(CALC_ID, rl, rv)
    qv, ql = v["vapor_flow"] / 3600.0, v["liquid_flow"] / 3600.0
    flood = v["capacity_factor"] * (v["surface_tension"] / 20.0) ** 0.2 * math.sqrt((rl - rv) / rv)
    design = v["flooding_share"] * flood
    net = qv / design
    if v["downcomer_share"] >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a downcomer_share of 1 leaves no area for the vapour. No result is returned.",
            hint="It is a fraction of the column area, usually 0.08 to 0.15.",
        )
    total = net / (1.0 - v["downcomer_share"])
    least = math.sqrt(4.0 * total / math.pi)
    diameter = v["column_diameter"] or least
    approach = qv / (flood * (1.0 - v["downcomer_share"]) * math.pi / 4.0 * diameter**2)
    if approach >= 1.0:
        ctx.warn("flooded", "The vapour is faster than the flooding velocity: the column does not work at this size.")
    elif approach > 0.85:
        ctx.warn("near_flooding", "Above 85 % of flooding little room is left; the usual design is 80 to 85 %.")
    return {
        "minimum_diameter": least,
        "flooding_velocity": flood,
        "design_velocity": design,
        "flow_parameter": ql / qv * math.sqrt(rl / rv),
        "net_area": net,
        "flooding_approach": approach,
        "suggested_spacing": suggested_spacing(diameter),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tray column diameter from the flooding velocity",
        version="1.0.1",
        summary=(
            "Inside diameter that a distillation or absorption column with trays needs so that the vapour stays "
            "below flooding. From the capacity factor of Fair's chart, corrected for surface tension. For a "
            "column you have, the approach to flooding."
        ),
        keywords=(
            "tray column diameter",
            "distillation column sizing",
            "flooding velocity",
            "Fair flooding correlation",
            "percent of flooding",
            "capacity factor Csb",
            "tray spacing",
            "flow parameter",
            "塔径计算",
            "板式塔塔径",
            "液泛气速",
            "液泛百分数",
            "板间距",
            "精馏塔直径",
        ),
        inputs=(
            positive("vapor_flow", "Vapour flow at the pressure and temperature of the tray.", "m**3/h", "Q_v"),
            positive("liquid_flow", "Liquid flow over the tray.", "m**3/h", "Q_l"),
            positive("vapor_density", "Density of the vapour on the tray.", "kg/m**3", "ρ_v"),
            positive("liquid_density", "Density of the liquid on the tray.", "kg/m**3", "ρ_l"),
            positive(
                "capacity_factor",
                "Capacity factor from Fair's chart for the tray spacing and the flow parameter, at 20 mN/m. "
                "Examples: 0.12 m/s at 0.6 m spacing and a flow parameter of 0.033.",
                "m/s",
                "C_sb",
            ),
            positive(
                "surface_tension",
                "Surface tension of the liquid.",
                "mN/m",
                "σ",
                required=False,
                default=20.0,
                default_reason="the value the chart is drawn for",
            ),
            share(
                "flooding_share",
                "Vapour velocity over the flooding velocity.",
                "x_f",
                required=False,
                default=0.8,
                default_reason="liquids that do not foam; use 0.75 or less for foaming ones",
            ),
            share(
                "downcomer_share",
                "Share of the cross-section taken by one downcomer.",
                "x_d",
                required=False,
                default=0.1,
                default_reason="share used in the design example of the source",
            ),
            positive(
                "column_diameter",
                "Inside diameter of a column to check; leave out for a new one.",
                "m",
                "D",
                required=False,
            ),
        ),
        outputs=(
            Output("minimum_diameter", "Least inside diameter for the chosen share of flooding.", "m", "D_min"),
            Output("flooding_velocity", "Vapour velocity in the net area at which the tray floods.", "m/s", "u_f"),
            Output("design_velocity", "Vapour velocity in the net area to design for.", "m/s", "u_n"),
            Output("flow_parameter", "Flow parameter, to read the capacity factor from the chart.", "1", "F_LG"),
            Output("net_area", "Net area needed: cross-section less one downcomer.", "m**2", "A_n"),
            Output("flooding_approach", "Vapour velocity over the flooding velocity at D or D_min.", "1", "x_n"),
            Output("suggested_spacing", "Usual tray spacing for this diameter.", "mm", "H_t"),
        ),
        formulas=(
            "F_LG = (Q_l/Q_v)·√(ρ_l/ρ_v)",
            "u_f = C_sb·(σ/20)^0.2·√[(ρ_l − ρ_v)/ρ_v], σ in mN/m",
            "u_n = x_f·u_f, A_n = Q_v/u_n",
            "D_min = √[4·A_n/(π·(1 − x_d))]",
            "x_n = Q_v/[u_f·(1 − x_d)·π·D²/4], D = D_min if not given",
            "H_t = 500 mm up to D = 1 m, 600 mm up to 3 m, 750 mm up to 4 m, 900 mm above",
        ),
        assumptions=(
            ("Cross-flow trays with one downcomer; the net area is the cross-section less one downcomer."),
            ("Liquid that does not foam."),
        ),
        limitations=(
            (
                "The capacity factor must come from the chart for your spacing; if the suggested spacing differs, "
                "read it again."
            ),
            ("Size the top and the bottom of the column separately and take the larger diameter."),
            ("Hole area below 10 % of the active area and holes above 6 mm lower the flooding velocity."),
        ),
        sources=(
            NPTEL_TRAY,
            TRIESTE,
        ),
        related=(
            "mechanical/S-4004",
            "mechanical/S-4003",
            "mechanical/S-4005",
            "mechanical/S-4013",
            "mechanical/S-1003",
        ),
        formula=_formula,
    )
)
