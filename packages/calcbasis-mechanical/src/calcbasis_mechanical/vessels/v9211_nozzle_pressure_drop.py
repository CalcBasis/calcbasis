"""mechanical/V-9211 — pressure drop and momentum flux in exchanger inlet and outlet nozzles."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9211"

VELOCITY_HEADS = Source(
    title="Velocity-head method for sudden expansion and contraction (Borda-Carnot); TEMA Standards, RCB-4.6 "
    "(impingement protection limits on ρv²)",
    license_status="method_cited",
    note="The loss in a nozzle is taken as K velocity heads of the nozzle flow, ΔP = K·ρ·v²/2. A sudden "
    "expansion into a large space loses one head and a sharp-edged contraction from one about half a head, "
    "so 1.0 at the inlet and 0.5 at the outlet are common; some texts use other totals, so K is an input. The "
    "TEMA limits on the momentum flux ρv² in the inlet nozzle, above which an impingement plate is required, "
    "are restated from memory in SI units: 2230 kg/(m·s²) (1500 lb/(ft·s²)) for non-abrasive single-phase "
    "fluids, 740 kg/(m·s²) (500 lb/(ft·s²)) for other liquids including a liquid at its boiling point; "
    "gases, vapours and two-phase mixtures always need protection. On 2026-12-22 the same limits, 1500 (2232) and "
    "500 (744), and the rule for gases and vapours were found quoted from TEMA RCB-4.61 on a public page; TEMA "
    "itself was not read. On 2026-12-17 the two "
    "limits were checked against GB/T 151-2026 clause 7.8.1.1, which gives the same 2230 and 740 kg/(m·s²); "
    "that clause requires protection regardless of ρv² for erosive gases, vapours and gas-liquid mixtures. "
    "V-8307 applies the GB/T 151 rule with the fluid kind as an input.",
)


def _formula(v, ctx):
    rho_in = v["inlet_density"]
    rho_out = v["outlet_density"] if v["outlet_density"] is not None else rho_in
    flow = v["mass_flow"]

    def nozzle(diameter_mm: float, rho: float) -> tuple[float, float]:
        area = math.pi / 4.0 * (diameter_mm / 1000.0) ** 2
        velocity = flow / (rho * area)
        return velocity, rho * velocity * velocity

    v_in, flux_in = nozzle(v["inlet_diameter"], rho_in)
    v_out, flux_out = nozzle(v["outlet_diameter"], rho_out)
    dp_in = v["inlet_loss_coefficient"] * flux_in / 2.0
    dp_out = v["outlet_loss_coefficient"] * flux_out / 2.0
    if flux_in > 2230.0:
        ctx.warn(
            "impingement_protection",
            f"ρv² in the inlet nozzle is {flux_in:.0f} kg/(m·s²), above 2230: on the shell side an impingement "
            "plate or a larger nozzle is needed even for a clean single-phase liquid.",
        )
    elif flux_in > 740.0:
        ctx.warn(
            "impingement_check",
            f"ρv² in the inlet nozzle is {flux_in:.0f} kg/(m·s²), above 740: on the shell side impingement "
            "protection is needed unless the fluid is a non-abrasive, non-corrosive single-phase liquid.",
        )
    return {
        "nozzle_pressure_drop": (dp_in + dp_out) / 1000.0,
        "inlet_pressure_drop": dp_in / 1000.0,
        "outlet_pressure_drop": dp_out / 1000.0,
        "inlet_velocity": v_in,
        "outlet_velocity": v_out,
        "inlet_momentum_flux": flux_in,
        "outlet_momentum_flux": flux_out,
    }


def _positive(name: str, text: str, unit: str, symbol: str, **kw) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


def _loss(name: str, text: str, symbol: str) -> Param:
    return Param(name, text + " No default.", unit="1", symbol=symbol, hard_min=0.0, hard_max=5.0)


register(
    Calculation(
        id=CALC_ID,
        name="Exchanger nozzle pressure drop and ρv²",
        version="1.0.1",
        summary=(
            "Velocity, momentum flux ρv² and pressure loss in the inlet and outlet nozzles of one side of a "
            "heat exchanger, by velocity heads, with the momentum-flux limits for impingement protection."
        ),
        keywords=(
            "nozzle pressure drop",
            "rho v squared",
            "impingement plate",
            "velocity head",
            "inlet nozzle",
            "exchanger nozzle sizing",
            "接管压降",
            "进出口压降",
            "防冲板",
            "动量通量",
            "接管流速",
        ),
        inputs=(
            _positive("mass_flow", "Mass flow through the nozzles.", "kg/s", "ṁ"),
            _positive("inlet_diameter", "Inside diameter of the inlet nozzle.", "mm", "d_in"),
            _positive("outlet_diameter", "Inside diameter of the outlet nozzle.", "mm", "d_out"),
            _positive("inlet_density", "Fluid density at the inlet.", "kg/m**3", "ρ_in"),
            _positive(
                "outlet_density",
                "Fluid density at the outlet (optional; the inlet density if omitted).",
                "kg/m**3",
                "ρ_out",
                required=False,
            ),
            _loss(
                "inlet_loss_coefficient",
                "Velocity heads lost at the inlet nozzle (1.0 for a sudden expansion into the shell or channel).",
                "K_in",
            ),
            _loss(
                "outlet_loss_coefficient",
                "Velocity heads lost at the outlet nozzle (0.5 for a sharp-edged contraction).",
                "K_out",
            ),
        ),
        outputs=(
            Output("nozzle_pressure_drop", "Loss in the two nozzles together.", "kPa", "ΔP_n"),
            Output("inlet_pressure_drop", "Loss at the inlet nozzle.", "kPa", "ΔP_in"),
            Output("outlet_pressure_drop", "Loss at the outlet nozzle.", "kPa", "ΔP_out"),
            Output("inlet_momentum_flux", "ρv² in the inlet nozzle.", "kg/(m*s**2)", "ρv²_in"),
            Output("outlet_momentum_flux", "ρv² in the outlet nozzle.", "kg/(m*s**2)", "ρv²_out"),
            Output("inlet_velocity", "Velocity in the inlet nozzle.", "m/s", "v_in", intermediate=True),
            Output("outlet_velocity", "Velocity in the outlet nozzle.", "m/s", "v_out", intermediate=True),
        ),
        formulas=(
            "v = ṁ/(ρ·π·d²/4)",
            "ΔP_n = K_in·ρ_in·v_in²/2 + K_out·ρ_out·v_out²/2",
        ),
        assumptions=("Single-phase flow with the density given at each nozzle; turbulent flow.",),
        limitations=(
            "The loss between the nozzle and the tube bundle (bundle entrance and exit areas, impingement "
            "plate, vapour belt) is not included.",
            "The impingement limits apply to shell-side inlet nozzles; erosion and vibration limits on velocity "
            "are separate.",
        ),
        sources=(VELOCITY_HEADS,),
        related=("mechanical/V-9103", "mechanical/V-9202", "mechanical/V-9101"),
        formula=_formula,
    )
)
