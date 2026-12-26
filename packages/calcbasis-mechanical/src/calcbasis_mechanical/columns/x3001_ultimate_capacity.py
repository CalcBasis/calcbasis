"""mechanical/X-3001 — ultimate capacity of trays (system limit)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import inner_fraction, positive, value_error
from ._froth import handbook

CALC_ID = "mechanical/X-3001"


LIMIT = handbook("Equations 13.7 to 13.11 with units: ultimate capacity after W. L. Stupin and H. Z. Kister (2003).")
SHELL = Source(
    title="Paper 30 of the conference Distillation and Absorption 2006",
    publisher="Institution of Chemical Engineers",
    year=2006,
    license_status="method_cited",
    url="https://skoge.folk.ntnu.no/prost/proceedings/distillation06/CD-proceedings/paper030.pdf",
    note="Quotes the first equation with 0.445 and 1.4; the smaller of the two capacities counts.",
)


def _formula(v, ctx):
    if v["liquid_density"] <= v["vapor_density"]:
        raise value_error(CALC_ID, "the liquid must be denser than the vapour.", "Check the densities.")
    lift = v["liquid_density"] - v["vapor_density"]
    root = math.sqrt(lift / v["vapor_density"])
    base = (1.0 - 1.0 / (1.0 + 1.4 * root)) * (v["surface_tension"] / lift) ** 0.25
    ratio = v["liquid_flow"] / v["vapor_flow"]
    # The liquid velocity in the first equation grows with the vapour velocity
    first, second = 0.445 * base * root / (1.0 + 1.4 * ratio * root), 0.356 * base * root
    limit = min(first, second)
    flow, free = v["vapor_flow"] / 3600.0, 1.0 - v["downcomer_share"]
    out = {
        "ultimate_velocity": limit,
        "capacity_factor": limit / root,
        "least_diameter": math.sqrt(4.0 * flow / (math.pi * free * limit)),
        "liquid_part": 1.0 if first < second else 0.0,
    }
    if v["column_diameter"] is not None:
        out["use"] = 100.0 * flow / (free * math.pi / 4.0 * v["column_diameter"] ** 2) / limit
        if out["use"] >= 100.0:
            ctx.warn("beyond_limit", "The vapour is faster than the system limit: no tray works at this diameter.")
        elif out["use"] > 85.0:
            ctx.warn("near_limit", "Above 85 % of the system limit even high-capacity trays have little room left.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ultimate capacity of a tray column: vapour velocity at the system limit",
        version="1.0.0",
        summary=(
            "Vapour velocity above which gravity can no longer hold the liquid back, whatever the trays or the "
            "spacing, with the use of this limit in a column and the least diameter."
        ),
        keywords=(
            "ultimate capacity trays",
            "system limit",
            "limiting vapour velocity",
            "Souders-Brown limit",
            "high capacity trays limit",
            "极限气速",
            "最终能力",
            "系统极限",
            "塔板 极限负荷",
            "极限液泛",
        ),
        inputs=(
            positive("vapor_flow", "Vapour flow at the pressure and temperature of the tray.", "m**3/h", "Q_v"),
            positive("liquid_flow", "Liquid flow over the tray.", "m**3/h", "Q_l"),
            positive("vapor_density", "Density of the vapour on the tray.", "kg/m**3", "ρ_v"),
            positive("liquid_density", "Density of the liquid on the tray.", "kg/m**3", "ρ_l"),
            positive("surface_tension", "Surface tension of the liquid.", "mN/m", "σ", hard_max=1000.0),
            inner_fraction(
                "downcomer_share",
                "Share of the cross-section taken by one downcomer.",
                "x_d",
                default=0.1,
                default_reason="usual share for a single pass",
            ),
            positive("column_diameter", "Inside diameter of a column to check.", "m", "D", required=False),
        ),
        outputs=(
            Output(
                "ultimate_velocity",
                "Vapour velocity in the net area at the system limit, with this ratio of liquid to vapour.",
                "m/s",
                "u_u",
            ),
            Output("capacity_factor", "Capacity factor at the limit.", "m/s", "C_u"),
            Output("least_diameter", "Inside diameter at which the limit is reached.", "m", "D_u"),
            Output("liquid_part", "1 if the liquid load sets the limit, 0 if not.", "1", "i_L"),
            Output("use", "Vapour velocity in the column over the limit.", "%", "η_u"),
        ),
        formulas=(
            "F_u = 1/(1 + 1.4·√[(ρ_l − ρ_v)/ρ_v])",
            "C_1 = 0.445·(1 − F_u)·[σ/(ρ_l − ρ_v)]^0.25 − 1.4·u_L",
            "C_2 = 0.356·(1 − F_u)·[σ/(ρ_l − ρ_v)]^0.25",
            "C_u = min(C_1, C_2), u_u = C_u·√[(ρ_l − ρ_v)/ρ_v]",
            "u_L = u_u·Q_l/Q_v",
            "D_u = √[4·Q_v/(π·(1 − x_d)·u_u)]",
            "η_u = 100·Q_v/[(1 − x_d)·π·D²/4·u_u]",
        ),
        assumptions=(
            "Vapour and liquid keep their ratio up to the limit.",
            "Units inside: σ in mN/m, densities in kg/m³, velocities in m/s.",
        ),
        limitations=(
            (
                "This is a ceiling, not a design value. Usual trays flood well below it: size the column with "
                "mechanical/S-4001 and check here."
            ),
            "Foaming liquids flood earlier.",
        ),
        sources=(
            LIMIT,
            SHELL,
        ),
        related=(
            "mechanical/S-4001",
            "mechanical/X-3002",
            "mechanical/X-3004",
            "mechanical/S-4006",
        ),
        formula=_formula,
    )
)
