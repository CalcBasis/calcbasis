"""mechanical/P-903 — required relief valve area for liquid (API 520 Part I form, certified capacity)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p901_relief_valve_gas import COMBINATION_FACTOR

CALC_ID = "mechanical/P-903"

API_520_LIQUID = Source(
    title="API Standard 520 Part I: sizing for liquid relief, valves requiring capacity certification",
    license_status="method_cited",
    note="A = Q/(K_d·K_w·K_c·K_v)·√(ρ/(2·ΔP)) is the incompressible orifice equation with the API coefficients; "
    "with L/min, kPa and mm² it is the API form with the constant 11.78 and relative density to water at "
    "1000 kg/m³. The viscosity correction K_v = (1 + 170/Re)^(−1/2) is the form given from the 10th edition "
    "(earlier editions used K_v = (0.9935 + 2.878/Re^0.5 + 342.75/Re^1.5)^(−1)). The constant, both K_v forms "
    "and the default K_d of 0.65 were compared with the MIT-licensed 'fluids' library (fluids.safety_valve), "
    "which cites API 520; the standard itself was not read.",
)


def _formula(v, ctx):
    dp = (v["relieving_pressure"] - v["back_pressure"]) * 1e3
    if dp <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the back pressure ({v['back_pressure']:g} kPa) is not "
            f"below the relieving pressure ({v['relieving_pressure']:g} kPa), so there is no flow. No result is "
            "returned.",
            hint="Give both pressures on the same basis, both gauge or both absolute.",
        )
    q = v["volume_flow"] / 3600.0
    rho = v["density"]
    base = (
        q
        / (v["discharge_coefficient"] * v["back_pressure_factor"] * v["combination_factor"])
        * math.sqrt(rho / (2.0 * dp))
    )
    out = {"pressure_difference": dp / 1e3}
    mu = v["viscosity"]
    if mu is None:
        area, kv = base, 1.0
    else:
        mu_si = mu * 1e-3
        area = base
        for _ in range(200):
            reynolds = 2.0 * rho * q / (mu_si * math.sqrt(math.pi * area))
            kv = (1.0 + 170.0 / reynolds) ** -0.5
            new = base / kv
            if abs(new - area) <= 1e-13 * new:
                area = new
                break
            area = new
        reynolds = 2.0 * rho * q / (mu_si * math.sqrt(math.pi * area))
        out["reynolds_number"] = reynolds
        if reynolds < 80.0:
            ctx.warn(
                "low_reynolds_number",
                f"The Reynolds number at the orifice is {reynolds:.0f}, below 80, where the viscosity correction "
                "is outside its stated range. Ask the valve maker.",
            )
    out["required_area"] = area * 1e6
    out["viscosity_correction"] = kv
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Relief valve sizing for liquid",
        version="1.0.0",
        summary=(
            "Required effective discharge area of a pressure relief valve for a liquid that does not flash, in "
            "the form of API 520 Part I for valves with certified liquid capacity. With a viscosity it applies "
            "the viscosity correction, solved together with the area."
        ),
        keywords=(
            "liquid relief valve sizing",
            "PSV liquid",
            "thermal relief valve size",
            "API 520 liquid",
            "viscosity correction Kv",
            "液体安全阀",
            "液体泄放面积",
        ),
        inputs=(
            Param(
                "volume_flow",
                "Required relieving rate at flowing temperature.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Liquid density at flowing temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=300.0,
                soft_max=2000.0,
                range_reason="most liquids lie between 300 and 2000 kg/m³; check the unit.",
            ),
            Param(
                "relieving_pressure",
                "Pressure at the valve inlet while relieving: set pressure plus allowable overpressure. Gauge or "
                "absolute, on the same basis as the back pressure.",
                unit="kPa",
                symbol="P_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "back_pressure",
                "Total back pressure at the valve outlet while relieving, on the same basis as the relieving pressure.",
                unit="kPa",
                symbol="P_2",
                default=0.0,
                default_reason="gauge pressures with discharge to atmosphere; if the relieving pressure is given "
                "as absolute, give the back pressure as absolute too",
                hard_min=0.0,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the liquid at flowing temperature. Optional: without it no viscosity "
                "correction is made, which is adequate for water-like liquids.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_coefficient",
                "Effective coefficient of discharge K_d.",
                symbol="K_d",
                default=0.65,
                default_reason="the API 520 value for preliminary sizing of a relief valve with certified liquid "
                "capacity; use 0.62 for a rupture disk sized this way, or the maker's certified value with the "
                "actual orifice area",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "back_pressure_factor",
                "Capacity correction for back pressure K_w, for balanced bellows valves, from the maker's curve.",
                symbol="K_w",
                default=1.0,
                default_reason="conventional and pilot-operated valves need no correction, and neither does a "
                "balanced bellows valve discharging to atmosphere",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            COMBINATION_FACTOR,
        ),
        outputs=(
            Output("required_area", "Required effective discharge area.", "mm**2", "A"),
            Output("viscosity_correction", "Viscosity correction K_v (1 when no viscosity is given).", "1", "K_v"),
            Output("reynolds_number", "Reynolds number at the required area (when a viscosity is given).", "1", "Re"),
            Output("pressure_difference", "Relieving pressure minus back pressure.", "kPa", "ΔP", intermediate=True),
        ),
        formulas=(
            "A = Q/(K_d·K_w·K_c·K_v)·√(ρ/(2·(P_1 − P_2)))",
            "Re = 2·ρ·Q/(μ·√(π·A))",
            "K_v = (1 + 170/Re)^(−1/2)",
        ),
        assumptions=(
            "Single-phase liquid that stays liquid through the valve.",
            "The viscosity correction uses the Reynolds number at the required area itself. API 520 evaluates "
            "it at the area of the selected standard orifice, which is larger, so this is slightly conservative.",
            "The area is the API effective area, for use with the lettered orifice sizes (P-905).",
        ),
        limitations=(
            "Not for flashing liquids or two-phase relief.",
            "Valves without certified liquid capacity (older designs sized at 25 % overpressure) use a "
            "different equation with K_d = 0.62 and an overpressure correction, not included here.",
            "API 520 suggests no viscosity correction is needed below about 100 mPa·s; this calculation applies "
            "it whenever a viscosity is given, which makes the area slightly larger.",
            "Final selection uses the maker's certified capacity and actual area.",
        ),
        sources=(API_520_LIQUID,),
        related=("mechanical/P-905", "mechanical/P-911", "mechanical/P-901"),
        formula=_formula,
    )
)
