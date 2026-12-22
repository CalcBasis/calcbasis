"""mechanical/M-3403 — capillary and orifice restrictors of hydrostatic bearings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import exactly_one, positive
from ._film import rp1255, viscosity

CALC_ID = "mechanical/M-3403"


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "flow", "bore")
    drop = (v["supply_pressure"] - v["recess_pressure"]) * 1e6
    if drop <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the recess pressure is not below the supply pressure.",
            hint="Give recess_pressure below supply_pressure; the restrictor needs a pressure drop.",
        )
    eta, density, capillary = v["viscosity"] / 1e3, v["density"], v["restrictor"] == "capillary"
    if capillary:
        if v["capillary_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: capillary_length is needed for a capillary.",
                hint="Give capillary_length, more than 20 times the bore.",
            )
        long = v["capillary_length"] / 1e3
        factor = math.pi * drop / (128.0 * eta * long)
        power = 4
    else:
        factor = v["discharge_coefficient"] * math.pi / 4.0 * math.sqrt(2.0 * drop / density)
        power = 2
    if given == "bore":
        bore = v["bore"] / 1e3
        flow = factor * bore**power
    else:
        flow = v["flow"] / 6e4
        bore = (flow / factor) ** (1.0 / power)
    if capillary:
        reynolds = 4.0 * density * flow / (math.pi * bore * eta)
    else:
        reynolds = bore * math.sqrt(2.0 * density * drop) / eta
    out = {
        "restrictor_flow": flow * 6e4,
        "restrictor_bore": bore * 1e3,
        "pressure_drop": drop / 1e6,
        "pressure_ratio": v["recess_pressure"] / v["supply_pressure"],
        "mean_velocity": 4.0 * flow / (math.pi * bore**2),
        "reynolds_number": reynolds,
        "heat_loss": drop * flow,
    }
    if capillary:
        out["length_ratio"] = long / bore
        if reynolds >= 2000.0:
            ctx.warn("turbulent_capillary", "The Reynolds number is 2000 or more; the flow is no longer laminar.")
        if out["length_ratio"] < 20.0:
            ctx.warn(
                "short_capillary", "The capillary is shorter than 20 bores; the inlet then takes part of the drop."
            )
    elif reynolds < 15.0:
        ctx.warn("low_reynolds_orifice", "Below a Reynolds number of about 15 the discharge coefficient gets smaller.")
    if bore < (0.6e-3 if capillary else 0.5e-3) * (1.0 - 1e-9):
        ctx.warn("clogging", f"Bores below {0.6 if capillary else 0.5} mm clog easily.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capillary and orifice restrictor for hydrostatic bearings",
        version="1.0.0",
        summary="Bore of the capillary or orifice that gives a hydrostatic recess its oil flow, or the flow of a given restrictor, "
        "with checks of the Reynolds number, length and danger of clogging.",
        keywords=(
            "hydrostatic restrictor",
            "capillary restrictor",
            "orifice compensation",
            "bearing capillary bore",
            "毛细管节流器",
            "小孔节流器",
            "静压节流器",
        ),
        inputs=(
            Param(
                "restrictor",
                "Kind of restrictor.",
                kind="choice",
                choices=("capillary", "orifice"),
                default="capillary",
                default_reason="its flow follows the viscosity like the bearing film",
            ),
            positive("supply_pressure", "Pressure before the restrictor.", "MPa", "p_s"),
            positive("recess_pressure", "Pressure in the recess.", "MPa", "p_r"),
            positive("flow", "Wanted oil flow. Give either flow or bore.", "L/min", "Q", required=False),
            positive("bore", "Bore of the restrictor, in place of the flow.", "mm", "d", required=False),
            positive("capillary_length", "Length of the capillary.", "mm", "l", required=False),
            viscosity("Dynamic viscosity of the oil in the restrictor."),
            positive("density", "Density of the oil.", "kg/m**3", "ρ"),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the orifice.",
                symbol="C_d",
                default=0.6,
                default_reason="sharp edge, bore below a tenth of the pipe, Reynolds number above 15",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                range_reason="the jet cannot carry more than the ideal flow",
            ),
        ),
        outputs=(
            Output("restrictor_bore", "Bore of the restrictor.", "mm", "d_0"),
            Output("restrictor_flow", "Oil flow through the restrictor.", "L/min", "Q_0"),
            Output("pressure_drop", "Pressure drop.", "MPa", "Δp"),
            Output("pressure_ratio", "Recess pressure over supply pressure.", "1", "β"),
            Output("mean_velocity", "Mean speed of the oil in the bore.", "m/s", "v"),
            Output("reynolds_number", "Reynolds number.", "1", "Re"),
            Output("length_ratio", "Length over bore of the capillary.", "1", "l/d"),
            Output("heat_loss", "Power lost in the restrictor.", "W", "P_v"),
        ),
        formulas=(
            "Δp = p_s − p_r, β = p_r/p_s",
            "capillary: Q_0 = π·d_0⁴·Δp/(128·μ·l), Re = 4·ρ·Q_0/(π·d_0·μ)",
            "orifice: Q_0 = C_d·π·d_0²/4·√(2·Δp/ρ), Re = d_0·√(2·ρ·Δp)/μ",
            "v = 4·Q_0/(π·d_0²), P_v = Δp·Q_0",
        ),
        assumptions=(
            "Laminar flow in the capillary, without losses at its inlet and outlet.",
            "Sharp-edged orifice in a pipe with at least ten times its bore.",
        ),
        limitations=(
            "Tolerances of small bores count a lot: 5 % more bore gives 22 % more flow in a capillary. Measure the flow.",
            "Membrane valves and flow dividers are not covered.",
        ),
        sources=(
            rp1255(
                "sections 14.6.1 and 14.6.2, equations 14-28 to 14-34",
                "Flow of capillary and orifice, limits of Reynolds number, length and bore, and discharge coefficient.",
            ),
        ),
        related=("mechanical/M-3401",),
        formula=_formula,
    )
)
