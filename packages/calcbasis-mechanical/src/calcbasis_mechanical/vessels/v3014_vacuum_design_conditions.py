"""mechanical/V-3014 — lowest internal pressure of a vessel that is not rated for vacuum by default."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p122_water_properties import vapour_pressure

CALC_ID = "mechanical/V-3014"
CASES = ("full_vacuum", "steam_condensing", "drain_without_vent")

CAUSES = Source(
    title="Common causes of vacuum in process vessels: condensation of steam in a closed vessel (saturation "
    "pressure of water, IAPWS-IF97) and removal of liquid without venting (Boyle's law)",
    license_status="public_domain_theory",
    note="A vessel filled with steam and then closed falls to the saturation pressure of water at the "
    "temperature it cools to (4.2 kPa absolute at 30 °C), which is practically full vacuum. A closed vessel "
    "from which liquid is pumped or drained expands its gas space at constant temperature: "
    "p2 = p1·V1/(V1 + ΔV). The external design pressure is the atmospheric pressure less this internal "
    "pressure. Physics only; which cases apply is the process designer's decision. Saturation pressure as in "
    "mechanical/P-122.",
)


def _need(v, name: str, case: str):
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {name} is needed for the case {case}.",
            hint="See the description of each input for the case it belongs to.",
        )
    return v[name]


def _formula(v, ctx):
    atmosphere, case = v["atmospheric_pressure"], v["case"]
    if case == "full_vacuum":
        internal = 0.0
    elif case == "steam_condensing":
        internal = vapour_pressure(_need(v, "cooled_temperature", case))
    else:
        p1 = _need(v, "initial_pressure", case)
        gas = _need(v, "initial_gas_volume", case)
        removed = _need(v, "liquid_removed", case)
        internal = p1 * gas / (gas + removed)
    differential = atmosphere - internal
    if differential <= 0.0:
        ctx.warn(
            "no_vacuum",
            f"The internal pressure ({internal:.1f} kPa absolute) stays at or above atmospheric: this case does "
            "not put the vessel under external pressure.",
        )
        differential = 0.0
    elif case != "full_vacuum" and differential > 0.9 * atmosphere:
        ctx.warn(
            "design_for_full_vacuum",
            f"The external pressure is {differential / atmosphere:.0%} of full vacuum: design for full vacuum.",
        )
    return {
        "external_design_pressure": differential,
        "minimum_internal_pressure": internal,
        "vacuum_fraction": differential / atmosphere,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum design condition of a vessel",
        version="1.0.0",
        summary=(
            "Lowest absolute pressure inside a vessel and the resulting external design pressure for three "
            "cases: full vacuum, steam condensing in a closed vessel, and liquid drained or pumped out without "
            "venting."
        ),
        keywords=(
            "vacuum design",
            "full vacuum",
            "steam-out vacuum",
            "steam condensing collapse",
            "drain without vent",
            "external design pressure",
            "真空设计条件",
            "全真空",
            "蒸汽冷凝抽真空",
            "排液抽空",
            "外压设计压力",
        ),
        inputs=(
            Param("case", "Cause of the vacuum.", kind="choice", choices=CASES),
            Param(
                "atmospheric_pressure",
                "Atmospheric pressure outside the vessel.",
                unit="kPa",
                symbol="p_atm",
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=50.0,
                hard_max=110.0,
            ),
            Param(
                "cooled_temperature",
                "Temperature the closed, steam-filled vessel cools to (case steam_condensing).",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=0.01,
                hard_max=350.0,
            ),
            Param(
                "initial_pressure",
                "Absolute pressure of the gas space before draining (case drain_without_vent).",
                unit="kPa",
                symbol="p_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "initial_gas_volume",
                "Volume of the gas space before draining (case drain_without_vent).",
                unit="m**3",
                symbol="V_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "liquid_removed",
                "Volume of liquid drained or pumped out with the vent closed (case drain_without_vent).",
                unit="m**3",
                symbol="ΔV",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("external_design_pressure", "Atmospheric less internal pressure.", "kPa", "p_e"),
            Output("minimum_internal_pressure", "Lowest absolute pressure inside.", "kPa", "p_min"),
            Output("vacuum_fraction", "External pressure as a fraction of full vacuum.", "1", "p_e/p_atm"),
        ),
        formulas=(
            "steam condensing:  p_min = p_sat(T)",
            "drain without vent:  p_min = p_1·V_1/(V_1 + ΔV)",
            "p_e = p_atm − p_min",
        ),
        assumptions=(
            "Steam case: no air or other gas in the vessel. Drain case: ideal gas at constant temperature, no "
            "vapour evolved from the liquid, no air drawn in.",
        ),
        limitations=(
            "Other causes (cooling of a gas-filled vessel, vacuum from downstream equipment, siphoning, "
            "absorption of the gas) are not covered.",
            "A volatile liquid keeps the pressure at its vapour pressure when drained; that raises p_min above "
            "the value given here.",
            "Use the result in the external pressure calculations (mechanical/V-3013, P-220).",
        ),
        sources=(CAUSES,),
        related=("mechanical/V-3013", "mechanical/P-220", "mechanical/P-122", "mechanical/V-3201"),
        formula=_formula,
    )
)
