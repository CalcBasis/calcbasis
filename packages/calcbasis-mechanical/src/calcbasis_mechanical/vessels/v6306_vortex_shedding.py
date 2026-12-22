"""mechanical/V-6306 — critical wind speed for vortex shedding of a column or stack."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6306"

STROUHAL = Source(
    title="Vortex shedding from a circular cylinder (Strouhal relation); as used for columns and stacks in "
    "ASME STS-1 and tower design handbooks",
    license_status="method_cited",
    note="Vortices leave a cylinder of diameter D in a wind of speed V at the frequency St·V/D with a Strouhal "
    "number of about 0.2 over the Reynolds range of interest. Resonance across the wind occurs when this "
    "equals a natural frequency: V_c = f·D/St. The screening rule follows EN 1991-1-4, E.1.2, read on "
    "2026-12-22: vortex shedding need not be investigated when V_c exceeds 1.25 times the characteristic mean "
    "wind speed at the section where it occurs; ASME STS-1 and its criteria for mass and damping were not "
    "read.",
)

NU_AIR = 1.5e-5  # m²/s, air near 20 °C


def _formula(v, ctx):
    d, f, st = v["diameter"], v["natural_frequency"], v["strouhal_number"]
    critical = f * d / st
    out = {"critical_wind_speed": critical, "reynolds_number": critical * d / NU_AIR}
    if v["design_wind_speed"] is not None:
        wind = v["design_wind_speed"]
        out["shedding_frequency"] = st * wind / d
        out["speed_ratio"] = critical / wind
        if critical < wind:
            ctx.warn(
                "resonance_within_wind_range",
                f"The critical speed ({critical:.1f} m/s) is below the design wind speed ({wind:g} m/s): "
                "resonance across the wind can occur; check the amplitude or fit strakes or damping.",
            )
        elif critical < 1.25 * wind:
            ctx.warn("close_to_wind_range", "The critical speed is within 25 % of the design wind speed.")
    if 3.0e5 <= out["reynolds_number"] <= 3.5e6:
        ctx.warn(
            "transition_reynolds_range",
            f"Re = {out['reynolds_number']:.3g} lies in the transition range of about 3·10⁵ to 3.5·10⁶, where "
            "shedding from a smooth cylinder is irregular and the Strouhal number is not well defined.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vortex shedding: critical wind speed of a column or stack",
        version="1.0.0",
        summary=(
            "Wind speed at which vortices shed from a column, stack or tall vessel at its natural frequency, "
            "by the Strouhal relation, compared with the design wind speed at the top."
        ),
        keywords=(
            "vortex shedding",
            "critical wind speed",
            "Strouhal number",
            "wind induced vibration",
            "stack vibration",
            "column resonance",
            "涡激共振",
            "临界风速",
            "卡门涡街",
            "塔器共振",
            "横风向振动",
        ),
        inputs=(
            Param(
                "natural_frequency",
                "Natural frequency of the mode considered (first mode from mechanical/V-6305).",
                unit="Hz",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Outside diameter of the upper third of the column, insulation included.",
                unit="m",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strouhal_number",
                "Strouhal number.",
                unit="1",
                symbol="St",
                default=0.2,
                default_reason="the usual value for circular cylinders; codes use 0.18 to 0.2",
                hard_min=0.1,
                hard_max=0.3,
            ),
            Param(
                "design_wind_speed",
                "Mean design wind speed at the top of the column (optional; gives the comparison).",
                unit="m/s",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("critical_wind_speed", "Wind speed at which shedding matches the natural frequency.", "m/s", "V_c"),
            Output("speed_ratio", "Critical speed over design wind speed (with the wind speed).", "1", "V_c/V"),
            Output("shedding_frequency", "Shedding frequency at the design wind speed.", "Hz", "f_s"),
            Output("reynolds_number", "Reynolds number at the critical speed.", "1", "Re", intermediate=True),
        ),
        formulas=("V_c = f·D/St", "f_s = St·V/D", "Re = V_c·D/ν   (ν = 1.5·10⁻⁵ m²/s for air)"),
        assumptions=("Circular cross section; steady wind; air near 20 °C for the Reynolds number.",),
        limitations=(
            "A screening of whether resonance can occur, not of how large the vibration is: the amplitude "
            "depends on mass and damping (Scruton number) and needs the rules of the stack or tower code.",
            "For higher modes run it with their frequencies; groups of columns and ovalling of thin shells are "
            "not covered.",
        ),
        sources=(STROUHAL,),
        related=("mechanical/V-6305", "mechanical/V-6304", "mechanical/V-6308"),
        formula=_formula,
    )
)
