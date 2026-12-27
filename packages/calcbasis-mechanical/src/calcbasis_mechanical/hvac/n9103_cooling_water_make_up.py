"""mechanical/N-9103 — make-up, blowdown, drift and side filter of a cooling system."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50050_BALANCE, GB_50050_SIDESTREAM

CALC_ID = "mechanical/N-9103"


def _formula(v, ctx):
    flow, drop = v["circulating_flow"], v["temperature_drop"]
    coefficient = v["evaporation_coefficient"]
    if coefficient is None:
        table = ((-10.0, 0.0008), (0.0, 0.0010), (10.0, 0.0012), (20.0, 0.0014), (30.0, 0.0015), (40.0, 0.0016))
        air = v["air_temperature"]
        coefficient = table[-1][1]
        for (t0, k0), (t1, k1) in zip(table, table[1:], strict=False):
            if t0 <= air <= t1:
                coefficient = k0 + (k1 - k0) * (air - t0) / (t1 - t0)
                break
    cycles, drift = v["cycles"], v["drift"]
    evaporation = coefficient * drop * flow
    make_up = evaporation * cycles / (cycles - 1.0)
    blowdown = make_up - evaporation - drift
    if cycles < 3.0:
        ctx.warn(
            "cycles_below_three",
            "Clause 3.1.11 does not let an open system be designed below three cycles of concentration.",
        )
    elif cycles < 5.0:
        ctx.warn(
            "cycles_below_five",
            "Clause 3.1.11 asks an indirect open system for five cycles of concentration where it can be done.",
        )
    if blowdown < 0.0:
        ctx.warn(
            "drift_above_bleed",
            "The drift alone takes more water out than the cycles of concentration allow, so the system "
            "cannot be bled and will stay below the cycles that were asked for.",
        )
        blowdown = 0.0
    out = {
        "evaporation": evaporation,
        "make_up": make_up,
        "blowdown": blowdown,
        "make_up_share": make_up / flow,
    }
    leaving = blowdown + drift
    solids = (v["make_up_solids"], v["circulating_solids"], v["filtered_solids"])
    if all(x is not None for x in solids):
        make_up_solids, circulating_solids, filtered_solids = solids
        if circulating_solids <= filtered_solids:
            raise CalcError(
                "out_of_scope",
                "The filtered water is not cleaner than the circulating water, so no side filter can hold the "
                "suspended solids down.",
                hint="Give a filtered value below the value the circulating water may hold.",
            )
        dust = v["settling_coefficient"] * v["air_flow"] * v["air_dust"]
        side = (make_up * make_up_solids + dust - leaving * circulating_solids) / (circulating_solids - filtered_solids)
        if side < 0.0:
            ctx.warn(
                "no_side_filter_needed",
                "The make-up and the dust bring in less than the blowdown and the drift carry out, so the "
                "water standard is held without a side filter.",
            )
            side = 0.0
        out["side_filter_flow"] = side
        out["side_filter_share"] = side / flow
        if 0.0 < out["side_filter_share"] < 0.01 or out["side_filter_share"] > 0.05:
            ctx.warn(
                "side_filter_outside_usual",
                "The side filter is outside the 1 % to 5 % of the circulating flow that clause 4.0.4 takes "
                "where the dust of the air is not known.",
            )
    substance = (v["make_up_substance"], v["circulating_substance"], v["treated_substance"])
    if all(x is not None for x in substance):
        make_up_substance, circulating_substance, treated_substance = substance
        if circulating_substance <= treated_substance:
            raise CalcError(
                "out_of_scope",
                "The treated water does not hold less of the substance than the circulating water, so no side "
                "stream can hold it down.",
                hint="Give a treated content below the content the circulating water may hold.",
            )
        stream = (make_up * make_up_substance - leaving * circulating_substance) / (
            circulating_substance - treated_substance
        )
        if stream < 0.0:
            ctx.warn(
                "no_side_stream_needed",
                "The make-up brings in less of the substance than the blowdown and the drift carry out, so no "
                "side stream is needed for it.",
            )
            stream = 0.0
        out["side_stream_flow"] = stream
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Make-up water, blowdown and drift of an open cooling system, and its side filter (GB/T 50050)",
        version="1.0.1",
        summary=(
            "Water balance of an open industrial recirculating cooling system after clauses 3.1.11, 5.0.6, 4.0.3 "
            "and 4.0.4 of GB/T 50050: the tower evaporates a share of the circulating water that grows with the "
            "range, the cycles of concentration fix how much make-up that evaporation needs, what is left over "
            "the drift has to leave as blowdown, and a side stream is filtered or treated to hold the suspended "
            "solids or another substance at the value the water standard allows."
        ),
        keywords=(
            "make-up water of a cooling tower",
            "cycles of concentration",
            "blowdown of a cooling system",
            "drift loss",
            "side stream filter flow",
            "循环冷却水补充水量",
            "浓缩倍数",
            "排污水量",
            "风吹损失水量",
            "旁滤水量",
        ),
        inputs=(
            Param(
                "circulating_flow",
                "Water the pumps move round the system.",
                unit="m**3/h",
                symbol="Q_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "temperature_drop",
                "Temperature the water loses over the tower, which is the range.",
                unit="K",
                symbol="Δt",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
            ),
            Param(
                "evaporation_coefficient",
                "Evaporation coefficient of table 5.0.6, which depends on the air temperature at the tower: 0.0008 at −10 °C, 0.0010 at 0 °C, 0.0012 at 10 °C, 0.0014 at 20 °C, 0.0015 at 30 °C and 0.0016 at 40 °C, with straight interpolation between them. Leave it out to have it taken from the air temperature below.",
                unit="1/K",
                symbol="k",
                hard_min=0.0001,
                hard_max=0.003,
                required=False,
            ),
            Param(
                "air_temperature",
                "Design dry bulb temperature of the air entering the tower, which sets the evaporation coefficient.",
                unit="degC",
                symbol="t_a",
                hard_min=-10.0,
                hard_max=40.0,
                default=30.0,
                default_reason="a warm summer design day, the 0.0015 line of table 5.0.6",
            ),
            Param(
                "cycles",
                "Cycles of concentration the system is designed for. Clause 3.1.11 wants 5.0 or more for an indirect open system and not less than 3.0.",
                unit="1",
                symbol="N",
                hard_min=1.01,
                hard_max=20.0,
                default=5.0,
                default_reason="the value clause 3.1.11 asks for",
            ),
            Param(
                "drift",
                "Water the tower throws out as drift, which the tower maker gives.",
                unit="m**3/h",
                symbol="Q_w",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="no drift given",
            ),
            Param(
                "make_up_solids",
                "Suspended solids of the make-up water. Leave this and the three below out not to work the side filter out.",
                unit="mg/L",
                symbol="C_ms",
                hard_min=0.0,
                hard_max=1e4,
                required=False,
            ),
            Param(
                "circulating_solids",
                "Suspended solids the circulating water may hold, from the water standard.",
                unit="mg/L",
                symbol="C_rs",
                hard_min=0.0,
                hard_max=1e4,
                required=False,
            ),
            Param(
                "filtered_solids",
                "Suspended solids of the water that leaves the side filter.",
                unit="mg/L",
                symbol="C_ss",
                hard_min=0.0,
                hard_max=1e4,
                required=False,
            ),
            Param(
                "air_flow",
                "Air the tower moves. Leave it out to drop the dust the tower washes out of the air.",
                unit="m**3/h",
                symbol="A",
                hard_min=0.0,
                hard_max=1e9,
                default=0.0,
                default_reason="the dust of the air is left out",
            ),
            Param(
                "air_dust",
                "Dust the air holds.",
                unit="g/m**3",
                symbol="C",
                hard_min=0.0,
                hard_max=10.0,
                default=0.0,
                default_reason="the dust of the air is left out",
            ),
            Param(
                "settling_coefficient",
                "Settling coefficient of the suspended solids. The formula multiplies the dust of the air by it, so it is the share that loads the side filter. Clause 4.0.4 takes 0.2 where there is no measurement.",
                unit="1",
                symbol="K_s",
                hard_min=0.0,
                hard_max=1.0,
                default=0.2,
                default_reason="the value of clause 4.0.4",
            ),
            Param(
                "make_up_substance",
                "Content of the substance in the make-up water. Leave this and the two below out not to work the side stream out.",
                unit="mg/L",
                symbol="C_mi",
                hard_min=0.0,
                hard_max=1e5,
                required=False,
            ),
            Param(
                "circulating_substance",
                "Content the circulating water may hold.",
                unit="mg/L",
                symbol="C_ri",
                hard_min=0.0,
                hard_max=1e5,
                required=False,
            ),
            Param(
                "treated_substance",
                "Content of the water that leaves the side stream plant.",
                unit="mg/L",
                symbol="C_si",
                hard_min=0.0,
                hard_max=1e5,
                required=False,
            ),
        ),
        outputs=(
            Output("evaporation", "Water the tower evaporates.", "m**3/h", "Q_e"),
            Output("make_up", "Water the system has to be given.", "m**3/h", "Q_m"),
            Output("blowdown", "Water that has to be bled off.", "m**3/h", "Q_b"),
            Output("make_up_share", "Make-up against the circulating flow.", "1", "x_m"),
            Output(
                "side_filter_flow", "Water a side filter has to take to hold the suspended solids.", "m**3/h", "Q_sf"
            ),
            Output(
                "side_filter_share",
                (
                    "Side filter flow against the circulating flow, which clause 4.0.4 keeps between 1 % and 5 % where "
                    "the dust is not known."
                ),
                "1",
                "x_f",
            ),
            Output(
                "side_stream_flow", "Water a side stream plant has to treat to hold the substance.", "m**3/h", "Q_si"
            ),
        ),
        formulas=(
            "Q_e = k·Δt·Q_r",
            "Q_m = Q_e·N/(N − 1)",
            "Q_b = Q_m − Q_e − Q_w",
            "N = Q_m/(Q_b + Q_w)",
            "Q_sf = [Q_m·C_ms + K_s·A·C − (Q_b + Q_w)·C_rs]/(C_rs − C_ss)",
            "Q_si = [Q_m·C_mi − (Q_b + Q_w)·C_ri]/(C_ri − C_si)",
        ),
        assumptions=(
            (
                "The system is open and runs steadily, so what comes in as make-up leaves as evaporation, blowdown "
                "and drift."
            ),
            (
                "The evaporation carries pure water away, which is what lets the cycles of concentration be written "
                "against the make-up."
            ),
            (
                "The dust of the air is washed into the water, and the share of the settling coefficient of clause 4.0.4 "
                "loads the side filter."
            ),
        ),
        limitations=(
            (
                "The coefficients of table 5.0.6 are for towers of the usual kind in the climate of China. A tower "
                "that works far from those conditions needs its own evaporation."
            ),
            (
                "The drift comes from the tower maker; the standard does not give it. A modern tower with drift "
                "eliminators is usually well below 0.01 % of the flow."
            ),
            (
                "Holding high cycles of concentration asks for a water standard the treatment can really reach, which "
                "is what section 3.1 is about and this calculation does not check."
            ),
            (
                "The side filter of clause 4.0.4 is for suspended solids. Removing hardness, alkalinity or oil is the "
                "side stream of clause 4.0.3 instead."
            ),
        ),
        sources=(
            GB_50050_BALANCE,
            GB_50050_SIDESTREAM,
        ),
        related=(
            "mechanical/N-9105",
            "mechanical/N-9106",
            "mechanical/N-9108",
            "mechanical/N-9001",
        ),
        formula=_formula,
    )
)
