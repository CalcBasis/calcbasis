"""mechanical/P-419 — time to depressurize a gas-filled vessel or pipe section through an orifice."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import COMPRESSIBILITY, HEAT_CAPACITY_RATIO, MOLAR_MASS, T0, TEMPERATURE, gas_constant_term
from .p404_speed_of_sound import ISENTROPIC, critical_pressure_ratio

CALC_ID = "mechanical/P-419"

# Gauss-Legendre nodes and weights on [-1, 1], five points.
_GL = (
    (0.0, 0.5688888888888889),
    (-0.5384693101056831, 0.4786286704993665),
    (0.5384693101056831, 0.4786286704993665),
    (-0.9061798459386640, 0.2369268850561891),
    (0.9061798459386640, 0.2369268850561891),
)

BLOWDOWN = Source(
    title="Blowdown of a gas volume through an orifice: mass balance with isentropic nozzle flow",
    license_status="own_derivation",
    note="Mass balance V·dρ/dt = −ṁ with ṁ from the isentropic nozzle equations times a discharge coefficient. "
    "While the flow is choked the pressure follows closed forms: isothermal p = p₁·exp(−t/τ); adiabatic "
    "(isentropic expansion of the gas left in the vessel) t = τ·(2/(k−1))·[(p₁/p₂)^((k−1)/(2k)) − 1], with "
    "τ = V/(C_d·A·ψ·c₁), c₁ = √(Z·R·T₁/M) and ψ = √k·(2/(k+1))^((k+1)/(2(k−1))). Below the critical "
    "pressure the same balance is integrated numerically. These closed forms appear in process safety "
    "texts, which were not consulted; the validation cases compare them with an independent numerical "
    "solution of the differential equation.",
)

PROCESSES = ("isothermal", "adiabatic")


def choked_function(k: float) -> float:
    return math.sqrt(k) * (2.0 / (k + 1.0)) ** ((k + 1.0) / (2.0 * (k - 1.0)))


def flow_function(k: float, ratio: float) -> float:
    """ṁ·c/(C_d·A·p) for back pressure over vessel pressure equal to ratio."""
    if ratio <= critical_pressure_ratio(k):
        return choked_function(k)
    if ratio >= 1.0:
        return 0.0
    return math.sqrt(2.0 * k / (k - 1.0) * (ratio ** (2.0 / k) - ratio ** ((k + 1.0) / k)))


def _formula(v, ctx):
    k = v["heat_capacity_ratio"]
    p1, p2, pb = v["initial_pressure"], v["final_pressure"], v["back_pressure"]
    if not pb <= p2 < p1:
        raise CalcError(
            "invalid_value",
            "The pressures must satisfy back pressure ≤ final pressure < initial pressure (all absolute).",
            hint="Give absolute pressures; the vessel cannot fall below the pressure it discharges to.",
        )
    adiabatic = v["process"] == "adiabatic"
    c1 = math.sqrt(gas_constant_term(v["compressibility_factor"], v["temperature"], v["molar_mass"]))
    area = math.pi / 4.0 * (v["orifice_diameter"] * 1e-3) ** 2
    rate = v["discharge_coefficient"] * area * c1 / v["vessel_volume"]  # 1/s
    psi = choked_function(k)
    tau = 1.0 / (rate * psi)
    n = k if adiabatic else 1.0
    e = (k - 1.0) / (2.0 * k) if adiabatic else 0.0
    p_crit = pb / critical_pressure_ratio(k)

    time = 0.0
    # Choked part, from p1 down to max(p2, p_crit).
    if p1 > p_crit:
        p_low = max(p2, p_crit)
        if adiabatic:
            time += tau * 2.0 / (k - 1.0) * ((p1 / p_low) ** e - 1.0)
        else:
            time += tau * math.log(p1 / p_low)
    # Subcritical part, from min(p1, p_crit) down to p2, with p = pb + (p_up − pb)·s² to remove the
    # square-root singularity at p = pb.
    p_up = min(p1, p_crit)
    if p2 < p_up:
        span = p_up - pb
        s_low = math.sqrt((p2 - pb) / span)
        panels = 400
        width = (1.0 - s_low) / panels
        total = 0.0
        for i in range(panels):
            mid = s_low + (i + 0.5) * width
            for node, weight in _GL:
                s = mid + 0.5 * width * node
                p = pb + span * s * s
                f = flow_function(k, pb / p)
                total += weight * 2.0 * span * s / (n * rate * (p / p1) ** e * p * f)
        time += total * 0.5 * width
        ctx.warn(
            "subcritical_tail",
            f"Below {p_crit:.0f} kPa absolute the flow is no longer choked; that part of the time was "
            "integrated numerically and is sensitive to the back pressure, including any pressure drop in "
            "the vent line.",
        )

    t1 = v["temperature"] + T0
    t2 = t1 * (p2 / p1) ** ((k - 1.0) / k) if adiabatic else t1
    rho1 = p1 * 1e3 / c1**2
    rho2 = rho1 * (p2 / p1) * (t1 / t2)
    out = {
        "blowdown_time": time,
        "time_constant": tau,
        "initial_mass_flow": v["discharge_coefficient"] * area * p1 * 1e3 * flow_function(k, pb / p1) / c1,
        "final_temperature": t2 - T0,
        "critical_pressure": p_crit,
        "mass_released": (rho1 - rho2) * v["vessel_volume"],
    }
    if adiabatic and t2 - T0 < -29.0:
        ctx.warn(
            "low_gas_temperature",
            f"The gas left in the vessel cools to about {t2 - T0:.0f} °C if no heat reaches it. The wall "
            "stays warmer than that, but check the minimum design metal temperature of the vessel and "
            "the vent line.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas vessel blowdown time",
        version="1.0.0",
        summary=(
            "Time for the pressure in a gas-filled vessel or isolated pipe section to fall from one value to "
            "another when it vents through an orifice or valve of known flow area, for the isothermal and the "
            "adiabatic limit. Closed forms while the flow is choked, numerical integration below the critical "
            "pressure. Also gives the initial mass flow, the gas mass released and the final gas temperature."
        ),
        keywords=(
            "blowdown time",
            "depressuring time",
            "vessel venting time through orifice",
            "pipeline section blowdown",
            "choked flow depressurization",
            "放空时间",
            "泄压时间",
            "容器放空",
        ),
        inputs=(
            Param(
                "vessel_volume",
                "Gas volume of the vessel or pipe section (mechanical/P-420 gives the volume of a pipeline section).",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "orifice_diameter",
                "Diameter of the restriction that limits the flow: orifice bore, valve seat or equivalent "
                "circle of the smallest flow area.",
                unit="mm",
                symbol="d_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the restriction. About 0.6 to 0.85 for a sharp-edged orifice in "
                "choked flow, close to 1 for a well-rounded nozzle. No default.",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "initial_pressure",
                "Absolute pressure in the vessel at the start.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "final_pressure",
                "Absolute pressure in the vessel at the end.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "back_pressure",
                "Absolute pressure downstream of the restriction.",
                unit="kPa",
                symbol="p_b",
                default=101.325,
                default_reason="discharge straight to atmosphere at sea level; a vent or flare header raises it",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TEMPERATURE,
            MOLAR_MASS,
            HEAT_CAPACITY_RATIO,
            COMPRESSIBILITY,
            Param(
                "process",
                "Thermal limit for the gas left in the vessel: isothermal (heat from the wall keeps the gas "
                "at its initial temperature; slow blowdown of a long pipe section) or adiabatic (no heat "
                "reaches the gas; fast blowdown of a compact vessel). A real blowdown lies between them. "
                "No default.",
                kind="choice",
                choices=PROCESSES,
            ),
        ),
        outputs=(
            Output("blowdown_time", "Time to fall from the initial to the final pressure.", "s", "t"),
            Output("initial_mass_flow", "Mass flow at the start.", "kg/s", "ṁ_1"),
            Output("mass_released", "Gas mass released.", "kg", "Δm"),
            Output("final_temperature", "Temperature of the gas left in the vessel at the end.", "degC", "T_2"),
            Output("time_constant", "V/(C_d·A·ψ·c₁).", "s", "τ", intermediate=True),
            Output(
                "critical_pressure",
                "Vessel pressure below which the flow is not choked.",
                "kPa",
                "p_c",
                intermediate=True,
            ),
        ),
        formulas=(
            "τ = V/(C_d·A·ψ·c₁), c₁ = √(Z·R·T₁/M), ψ = √k·(2/(k+1))^((k+1)/(2(k−1)))",
            "t = τ·ln(p₁/p₂) (isothermal, choked)",
            "t = τ·(2/(k−1))·[(p₁/p₂)^((k−1)/(2k)) − 1] (adiabatic, choked)",
            "T₂ = T₁·(p₂/p₁)^((k−1)/k) (adiabatic)",
            "p_c = p_b·((k+1)/2)^(k/(k−1))",
            "ṁ₁ = C_d·A·p₁·ψ/c₁",
        ),
        assumptions=(
            "One well-mixed gas volume with constant k, Z and molar mass; no liquid, no condensation.",
            "The restriction is the only significant resistance; the back pressure is constant.",
            "Isothermal: gas temperature constant. Adiabatic: the gas left in the vessel expands isentropically.",
        ),
        limitations=(
            "Long pipelines blown down from one end have a pressure gradient along the line and take "
            "longer than a single volume.",
            "Real gases at high pressure change Z as the pressure falls; use an average Z and treat the "
            "result as approximate.",
            "A depressuring study for fire relief (API 521) also needs heat input, liquid inventory and "
            "wall temperature; this calculation gives none of those.",
            "The adiabatic limit gives the lowest gas temperature and the shorter time; the isothermal "
            "limit gives the longer time.",
        ),
        sources=(BLOWDOWN, ISENTROPIC),
        related=("mechanical/P-408", "mechanical/P-420", "mechanical/P-404"),
        formula=_formula,
    )
)
