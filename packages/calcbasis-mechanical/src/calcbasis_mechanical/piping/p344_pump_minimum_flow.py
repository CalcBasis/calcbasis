"""mechanical/P-344 — liquid temperature rise through a centrifugal pump and thermal minimum flow."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p808_fluid_temperature_drop import SPECIFIC_HEAT

CALC_ID = "mechanical/P-344"
G = 9.80665

ENERGY_BALANCE = Source(
    title="Energy balance on the liquid in a pump: losses appear as heat in the liquid",
    license_status="own_derivation",
    note="Per unit mass the shaft work is g·H/η, of which g·H is useful; the rest, g·H·(1/η − 1), heats the "
    "liquid, so ΔT = g·H·(1/η − 1)/c_p. At low flow nearly all the shaft power P becomes heat, so the flow "
    "that limits the rise to ΔT_allow is Q_min = P/(ρ·c_p·ΔT_allow). The same relations are given in pump "
    "handbooks (for example Karassik, Pump Handbook), which were not consulted. The small heating from "
    "compression of the liquid is neglected.",
)


def _formula(v, ctx):
    cp = v["specific_heat"]
    out = {}
    head, eta = v["head"], v["efficiency"]
    if (head is None) != (eta is None):
        raise CalcError(
            "missing_input",
            "Head and efficiency are needed together for the temperature rise at an operating point.",
            hint="Give both head and efficiency, or neither and only the low-flow power inputs.",
        )
    low = [v["power_at_low_flow"], v["density"], v["allowable_temperature_rise"]]
    if any(x is not None for x in low) and not all(x is not None for x in low):
        raise CalcError(
            "missing_input",
            "The thermal minimum flow needs the shaft power at low flow, the density and the allowable rise.",
            hint="Give power_at_low_flow, density and allowable_temperature_rise together.",
        )
    if head is None and low[0] is None:
        raise CalcError(
            "missing_input",
            "Nothing to calculate.",
            hint="Give head and efficiency for the temperature rise, or the low-flow power, density and "
            "allowable rise for the minimum flow.",
        )
    if head is not None:
        rise = G * head * (1.0 / eta - 1.0) / cp
        out["temperature_rise"] = rise
        if v["allowable_temperature_rise"] is not None and rise > v["allowable_temperature_rise"]:
            ctx.warn(
                "rise_exceeds_allowable",
                f"The rise at this operating point, {rise:.1f} K, is above the allowable value.",
            )
    if low[0] is not None:
        power, rho, allow = low
        out["thermal_minimum_flow"] = power * 1e3 / (rho * cp * allow) * 3600.0
        ctx.warn(
            "thermal_limit_only",
            "This is the thermal minimum flow only. The minimum continuous stable flow set by the maker for "
            "recirculation, vibration and bearing load is usually higher and governs.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump temperature rise and thermal minimum flow",
        version="1.0.0",
        summary=(
            "Temperature rise of the liquid through a centrifugal pump from the head and efficiency at the "
            "operating point, ΔT = g·H·(1/η − 1)/c_p, and the minimum flow that keeps the rise within an "
            "allowable value when the pump runs near shut-off, Q_min = P/(ρ·c_p·ΔT_allow)."
        ),
        keywords=(
            "pump temperature rise",
            "thermal minimum flow",
            "minimum flow recirculation",
            "pump running against closed valve",
            "boiler feed pump minimum flow",
            "泵最小流量",
            "泵内液体温升",
            "最小回流",
        ),
        inputs=(
            SPECIFIC_HEAT,
            Param(
                "head",
                "Total head of the pump at the operating point considered.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Pump efficiency at that operating point, from the pump curve, as a fraction. No default: it "
                "falls steeply towards low flow.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "power_at_low_flow",
                "Shaft power absorbed near shut-off, from the pump curve.",
                unit="kW",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Liquid density at pumping temperature.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_temperature_rise",
                "Largest temperature rise accepted through the pump. No default: it depends on the margin to "
                "the vapour pressure at suction (NPSH) and on the maker's limit; values of roughly 8 to 15 K "
                "are common for cold liquids and much less for liquids near boiling.",
                unit="delta_degC",
                symbol="ΔT_allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("temperature_rise", "Temperature rise at the operating point.", "delta_degC", "ΔT"),
            Output("thermal_minimum_flow", "Flow that keeps the rise at the allowable value.", "m**3/h", "Q_min"),
        ),
        formulas=(
            "ΔT = g·H·(1/η − 1)/c_p",
            "Q_min = P/(ρ·c_p·ΔT_allow)",
        ),
        assumptions=(
            "All losses in the pump end up as heat in the pumped liquid; none leaves through the casing.",
            "Near shut-off the whole shaft power heats the liquid.",
            "Constant specific heat and density.",
        ),
        limitations=(
            "Gives the thermal limit only; the maker's minimum continuous stable flow usually governs.",
            "With the discharge fully closed there is no through-flow and the temperature climbs with time; "
            "that transient is not calculated here.",
            "Balance-drum leak-off and seal flush flows returned to suction add heat that is not included.",
        ),
        sources=(ENERGY_BALANCE,),
        related=("mechanical/P-338", "mechanical/P-337", "mechanical/P-341"),
        formula=_formula,
    )
)
