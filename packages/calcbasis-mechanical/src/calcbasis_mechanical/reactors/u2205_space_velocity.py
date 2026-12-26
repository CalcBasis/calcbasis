"""mechanical/U-2205 — space velocity and contact time."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DESIGN_EQUATIONS, ZERO, missing, one_of, own, positive, temperature

CALC_ID = "mechanical/U-2205"


def _formula(v, ctx):
    gas = v["phase"] == "gas"
    given = one_of(CALC_ID, v, ("standard_flow", "actual_flow"))
    if not gas and given == "standard_flow":
        raise CalcError("invalid_value", f"{CALC_ID}: a liquid takes actual_flow.", hint="Give actual_flow.")
    standard, actual = v["standard_flow"], v["actual_flow"]
    if gas and v["temperature"] is not None and v["pressure"] is not None:
        factor = v["pressure"] / v["standard_pressure"] * (v["standard_temperature"] + ZERO) / (v["temperature"] + ZERO)
        if standard is None:
            standard = actual * factor
        else:
            actual = standard / factor
    elif gas and standard is None:
        raise missing(CALC_ID, "the actual flow of a gas needs temperature and pressure.", "Give both.")
    basis = standard if gas else actual
    if one_of(CALC_ID, v, ("bed_volume", "space_velocity")) == "bed_volume":
        volume = v["bed_volume"]
    else:
        volume = basis / v["space_velocity"]
    out = {"space_velocity_result": basis / volume, "bed_volume_result": volume}
    if gas:
        out["standard_flow_result"] = standard
    if actual is not None:
        out["actual_flow_result"] = actual
        out["space_time"] = 3600.0 * volume / actual
        if v["voidage"] is not None:
            out["void_time"] = v["voidage"] * out["space_time"]
    if v["bulk_density"] is not None:
        out["catalyst_mass"] = v["bulk_density"] * volume
        if v["mass_flow"] is not None:
            out["mass_space_velocity"] = v["mass_flow"] / out["catalyst_mass"]
    elif v["mass_flow"] is not None:
        raise missing(CALC_ID, "the space velocity by mass needs bulk_density.", "Give it or leave mass_flow out.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Space velocity, space time and contact time of a catalyst bed",
        version="1.0.0",
        summary=(
            "Gas or liquid hourly space velocity by volume and by mass, space time at the conditions of the "
            "reactor and the time in the voids, or the bed volume for a wanted space velocity."
        ),
        keywords=(
            "space velocity",
            "GHSV",
            "LHSV",
            "WHSV",
            "space time",
            "contact time catalyst",
            "bed volume from space velocity",
            "空速",
            "体积空速",
            "质量空速",
            "空时",
            "接触时间",
            "催化剂装量",
        ),
        inputs=(
            Param(
                "phase",
                "Gas, with the flow at standard conditions as basis, or liquid.",
                kind="choice",
                choices=("gas", "liquid"),
                default="gas",
                default_reason="most catalyst beds",
            ),
            positive(
                "bed_volume",
                "Volume of the bed, voids included. Give this or the wanted space velocity.",
                "m**3",
                "V_b",
                required=False,
            ),
            positive(
                "space_velocity",
                "Wanted space velocity, at standard conditions for a gas.",
                "1/h",
                "S_g",
                required=False,
            ),
            positive(
                "standard_flow",
                "Gas flow at the standard conditions. Give this or the actual flow.",
                "m**3/h",
                "q_n",
                required=False,
            ),
            positive(
                "actual_flow",
                "Flow at the conditions of the reactor inlet; for a liquid the flow of the liquid.",
                "m**3/h",
                "q_a",
                required=False,
            ),
            temperature("temperature", "Temperature of the gas at the reactor inlet.", "t", required=False),
            positive("pressure", "Absolute pressure of the gas at the reactor inlet.", "kPa", "p", required=False),
            temperature(
                "standard_temperature",
                "Temperature of the standard conditions; other common values are 15 °C, 60 °F and 20 °C.",
                "t_n",
                required=False,
                default=0.0,
                default_reason="normal cubic metre",
            ),
            positive(
                "standard_pressure",
                "Pressure of the standard conditions.",
                "kPa",
                "p_n",
                required=False,
                default=101.325,
                default_reason="normal cubic metre",
            ),
            positive(
                "mass_flow", "Mass flow of the feed, for the space velocity by mass.", "kg/h", "m_f", required=False
            ),
            positive("bulk_density", "Bulk density of the catalyst.", "kg/m**3", "ρ_b", required=False),
            Param(
                "voidage",
                "Share of the voids between the particles.",
                unit="1",
                symbol="ε_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "space_velocity_result",
                "Space velocity by volume: at standard conditions for a gas (GHSV), actual for a liquid (LHSV).",
                "1/h",
                "S_v",
            ),
            Output("bed_volume_result", "Volume of the bed.", "m**3", "V"),
            Output("standard_flow_result", "Gas flow at standard conditions.", "m**3/h", "q_s"),
            Output("actual_flow_result", "Flow at the conditions of the reactor inlet.", "m**3/h", "q_r"),
            Output("space_time", "Space time at the conditions of the reactor inlet.", "s", "τ"),
            Output("void_time", "Time in the voids of the bed.", "s", "τ_v"),
            Output("catalyst_mass", "Mass of the catalyst.", "kg", "W_c"),
            Output("mass_space_velocity", "Space velocity by mass (WHSV).", "1/h", "S_m"),
        ),
        formulas=(
            "q_s = q_r·(p/p_n)·(T_n/T) (gas)",
            "S_v = q_s/V (gas), S_v = q_r/V (liquid)",
            "τ = 3600·V/q_r, τ_v = ε_b·τ",
            "W_c = ρ_b·V, S_m = m_f/W_c",
        ),
        assumptions=("Ideal gas. The flow is that of the feed, before the reaction changes the moles.",),
        limitations=(
            (
                "Space velocities can only be compared at the same standard conditions and the same basis: some count "
                "the wet, some the dry gas, some only one reactant."
            ),
            "For water treatment with activated carbon see mechanical/S-6306.",
        ),
        sources=(
            own(
                "Definitions of space velocity and space time",
                "Definitions: feed per hour over the volume or mass of the bed, and the inverse at the conditions of the reactor.",
            ),
            DESIGN_EQUATIONS,
        ),
        related=(
            "mechanical/U-3206",
            "mechanical/S-6301",
            "mechanical/P-401",
        ),
        formula=_formula,
    )
)
