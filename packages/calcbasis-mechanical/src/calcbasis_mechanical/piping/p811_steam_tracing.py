"""mechanical/P-811 — steam tracing: number of tracers, pipe temperature and steam use."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-811"

HEAT_BALANCE = Source(
    title="Steady heat balance of a steam-traced, insulated pipe",
    license_status="own_derivation",
    note="Heat lost through the insulation, U_a·(T_p − T_a) per metre with U_a = q_m/(T_m − T_a), equals the "
    "heat passed from the tracers to the pipe, n·C_t·(T_s − T_p). This gives the number of tracers for a "
    "maintain temperature, the temperature the pipe settles at, and the steam condensed, q·L/h_fg. The "
    "tracer-to-pipe conductance C_t depends on tracer size, contact and heat transfer cement and comes from "
    "the tracing supplier or a company standard, so it is an input without a default.",
)


def _formula(v, ctx):
    t_m, t_a, t_s = v["maintain_temperature"], v["ambient_temperature"], v["steam_temperature"]
    if not t_a < t_m < t_s:
        raise CalcError(
            "invalid_value",
            "The maintain temperature must lie between the ambient temperature and the steam temperature.",
            hint="Tracing can only hold the pipe below the steam saturation temperature.",
        )
    u_a = v["heat_loss"] / (t_m - t_a)
    c_t = v["tracer_conductance"]
    exact = u_a * (t_m - t_a) / (c_t * (t_s - t_m))
    needed = max(1, math.ceil(exact - 1e-9))
    given = v["number_of_tracers"]
    if given is not None and abs(given - round(given)) > 1e-9:
        raise CalcError("invalid_value", "The number of tracers must be a whole number.")
    n = int(round(given)) if given is not None else needed
    t_p = (n * c_t * t_s + u_a * t_a) / (n * c_t + u_a)
    heat = u_a * (t_p - t_a)
    if given is not None and n < needed:
        ctx.warn(
            "too_few_tracers",
            f"{n} tracer(s) hold the pipe at {t_p:.1f} °C, below the maintain temperature of {t_m:g} °C; "
            f"{needed} are needed.",
        )
    return {
        "required_tracers": float(needed),
        "required_tracers_exact": exact,
        "pipe_temperature": t_p,
        "heat_input": heat,
        "steam_consumption": heat * v["length"] / (v["latent_heat"] * 1e3) * 3600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Steam tracing",
        version="1.0.0",
        summary=(
            "Number of steam tracers needed to hold an insulated pipe at a maintain temperature, the "
            "temperature the pipe settles at with a given number of tracers, and the steam they condense, "
            "from a steady heat balance."
        ),
        keywords=(
            "steam tracing",
            "number of tracers",
            "steam tracer heat balance",
            "tracing steam consumption",
            "maintain temperature",
            "winterization",
            "蒸汽伴热",
            "伴热管根数",
            "伴热蒸汽耗量",
            "维持温度",
        ),
        inputs=(
            Param(
                "heat_loss",
                "Heat loss of the insulated pipe per metre with the pipe at the maintain temperature and the "
                "ambient at its design low (mechanical/P-802 or P-810), including any allowance for the "
                "oversized insulation around the tracers.",
                unit="W/m",
                symbol="q_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "maintain_temperature",
                "Temperature the pipe must be kept at.",
                unit="degC",
                symbol="T_m",
                hard_min=-50.0,
                hard_max=400.0,
            ),
            Param(
                "ambient_temperature",
                "Design low ambient temperature.",
                unit="degC",
                symbol="T_a",
                hard_min=-70.0,
                hard_max=60.0,
            ),
            Param(
                "steam_temperature",
                "Saturation temperature of the tracing steam at the tracer pressure.",
                unit="degC",
                symbol="T_s",
                hard_min=100.0,
                hard_max=374.0,
            ),
            Param(
                "tracer_conductance",
                "Heat passed from one tracer to the pipe per metre and per kelvin of difference between "
                "steam and pipe. Bare tracers tied to the pipe pass little; tracers bedded in heat transfer "
                "cement pass several times more. From the supplier or company standard; no default.",
                unit="W/(m*K)",
                symbol="C_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.1,
                soft_max=50.0,
                range_reason="Published conductances lie roughly between a few tenths of a W/(m·K) for bare "
                "tracers with poor contact and some tens for cemented or channel tracers.",
            ),
            Param(
                "number_of_tracers",
                "Number of tracers installed. Optional: when left out, the required number is used for the "
                "pipe temperature and the steam consumption.",
                symbol="n",
                required=False,
                hard_min=1.0,
                hard_max=12.0,
            ),
            Param(
                "length",
                "Traced length served by the steam supply considered.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "latent_heat",
                "Latent heat of condensation of the steam at the tracer pressure (steam tables).",
                unit="kJ/kg",
                symbol="h_fg",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=1400.0,
                soft_max=2260.0,
                range_reason="Latent heat of steam falls from 2257 kJ/kg at atmospheric pressure to about "
                "1900 kJ/kg at 15 bar.",
            ),
        ),
        outputs=(
            Output("required_tracers", "Number of tracers needed, rounded up.", "", "n_req"),
            Output("pipe_temperature", "Temperature the pipe settles at with the tracers used.", "degC", "T_p"),
            Output("heat_input", "Heat delivered by the tracers per metre at that temperature.", "W/m", "q"),
            Output("steam_consumption", "Steam condensed in the traced length.", "kg/h", "W_s"),
            Output("required_tracers_exact", "Number of tracers before rounding.", "", "n_0", intermediate=True),
        ),
        formulas=(
            "U_a = q_m/(T_m − T_a)",
            "n_0 = q_m/(C_t·(T_s − T_m))",
            "T_p = (n·C_t·T_s + U_a·T_a)/(n·C_t + U_a)",
            "q = U_a·(T_p − T_a)",
            "W_s = q·L/h_fg",
        ),
        assumptions=(
            "Steady state with no flow in the pipe, or flow at the pipe temperature.",
            "Heat loss through the insulation is proportional to the difference between pipe and ambient temperature.",
            "All heat leaving the tracers passes into the pipe; the steam condenses at constant temperature "
            "and the condensate leaves saturated.",
        ),
        limitations=(
            "With the required number of tracers the pipe runs hotter than the maintain temperature in "
            "milder weather; temperature-sensitive fluids need controlled or isolated tracers.",
            "Heat lost directly from the tracers through the insulation, warm-up load and trap losses add to "
            "the steam consumption and are not included.",
            "The longest tracer run is limited by pressure drop and condensate drainage, which this "
            "calculation does not check.",
        ),
        sources=(HEAT_BALANCE,),
        related=("mechanical/P-802", "mechanical/P-810", "mechanical/P-417", "mechanical/P-809"),
        formula=_formula,
    )
)
