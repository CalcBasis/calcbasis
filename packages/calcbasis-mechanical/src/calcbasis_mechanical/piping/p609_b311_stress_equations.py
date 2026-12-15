"""mechanical/P-609 — ASME B31.1 sustained, occasional and displacement stress equations."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p603_pressure_stresses import OUTSIDE_DIAMETER, section
from .p605_displacement_stress_range import NOMINAL_WALL

CALC_ID = "mechanical/P-609"

B311_STRESS = Source(
    title="ASME B31.1, Power Piping, para. 104.8, analysis of piping components",
    license_status="method_cited",
    note="Sustained: S_L = P·D_o/(4·t_n) + 0.75·i·M_A/Z ≤ S_h. Occasional: S_L + 0.75·i·M_B/Z ≤ k·S_h with "
    "k = 1.15 for loads acting less than 10 % of any 24 h period and 1.2 for less than 1 %. Displacement: "
    "S_E = i·M_C/Z ≤ S_A + f·(S_h − S_L). The product 0.75·i is not taken below 1.0. This is the long-standing "
    "form of the equations; editions from 2020 on restate them with separate stress indices for axial, "
    "bending and torsion. Restated from general knowledge of the code, not read against any edition.",
)


def _formula(v, ctx):
    sec = section(v["outside_diameter"], v["nominal_thickness"], CALC_ID)
    z = sec["modulus"]
    i = v["stress_intensification_factor"]
    index = max(0.75 * i, 1.0)
    s_h = v["allowable_stress_hot"]
    pressure_term = v["pressure"] * v["outside_diameter"] / (4.0 * v["nominal_thickness"])
    s_l = pressure_term + index * v["sustained_moment"] * 1e3 / z
    out = {
        "sustained_stress": s_l,
        "sustained_ratio": s_l / s_h,
        "pressure_stress": pressure_term,
        "section_modulus": z / 1e3,
    }
    if s_l > s_h:
        ctx.warn("sustained_exceeds_allowable", f"S_L ({s_l:.1f} MPa) exceeds S_h ({s_h:.1f} MPa).")
    m_b = v["occasional_moment"]
    if m_b is not None:
        s_o = s_l + index * m_b * 1e3 / z
        allow = v["occasional_factor"] * s_h
        out.update(occasional_stress=s_o, occasional_allowable=allow, occasional_ratio=s_o / allow)
        if s_o > allow:
            ctx.warn("occasional_exceeds_allowable", f"Occasional stress ({s_o:.1f} MPa) exceeds {allow:.1f} MPa.")
    m_c, s_a = v["displacement_moment"], v["allowable_stress_range"]
    if (m_c is None) != (s_a is None):
        raise CalcError(
            "missing_input",
            "displacement_moment and allowable_stress_range must be given together.",
            hint="S_A comes from mechanical/P-604. Leave both out to skip the displacement check.",
        )
    if m_c is not None:
        s_e = i * m_c * 1e3 / z
        allow = s_a + v["cycle_factor"] * max(s_h - s_l, 0.0)
        out.update(displacement_stress=s_e, displacement_allowable=allow, displacement_ratio=s_e / allow)
        if s_e > allow:
            ctx.warn("displacement_exceeds_allowable", f"S_E ({s_e:.1f} MPa) exceeds {allow:.1f} MPa.")
    return out


def _moment(name, text, symbol, required=False, default=None, reason=None):
    kwargs = {"unit": "N*m", "symbol": symbol, "hard_min": 0.0}
    if default is not None:
        kwargs.update(default=default, default_reason=reason)
    else:
        kwargs["required"] = required
    return Param(name, text, **kwargs)


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.1 sustained, occasional and displacement stresses",
        version="1.0.0",
        summary=(
            "Stress checks of ASME B31.1 para. 104.8 at one point of a power piping system: sustained stress "
            "S_L = P·D_o/(4·t_n) + 0.75·i·M_A/Z against S_h, occasional stress against k·S_h, and displacement "
            "stress range S_E = i·M_C/Z against S_A + f·(S_h − S_L), from resultant moments."
        ),
        keywords=(
            "B31.1 104.8",
            "power piping sustained stress",
            "occasional load stress",
            "thermal expansion stress range",
            "0.75 i",
            "动力管道应力",
            "持续应力",
            "偶然载荷应力",
        ),
        inputs=(
            Param("pressure", "Internal design gauge pressure.", unit="MPa", symbol="P", hard_min=0.0),
            OUTSIDE_DIAMETER,
            NOMINAL_WALL,
            Param(
                "stress_intensification_factor",
                "Stress intensification factor i of the component at this point.",
                symbol="i",
                default=1.0,
                default_reason="1.0 is the value for straight pipe; components come from mechanical/P-607",
                hard_min=1.0,
            ),
            Param(
                "allowable_stress_hot",
                "Basic allowable stress S_h at the design temperature. No default.",
                unit="MPa",
                symbol="S_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _moment(
                "sustained_moment",
                "Resultant moment M_A from weight and other sustained loads, √(M_x² + M_y² + M_z²).",
                "M_A",
                default=0.0,
                reason="no sustained moment: pressure stress only",
            ),
            _moment(
                "occasional_moment",
                "Resultant moment M_B from occasional loads (wind, earthquake, relief valve thrust). Optional.",
                "M_B",
            ),
            Param(
                "occasional_factor",
                "Factor k on S_h for occasional loads.",
                symbol="k",
                default=1.15,
                default_reason="1.15 applies to loads acting less than 10 % of any 24 h period; 1.2 may be "
                "used for less than 1 %",
                hard_min=1.0,
                hard_max=1.2,
            ),
            _moment(
                "displacement_moment",
                "Resultant moment range M_C from thermal expansion and anchor movements. Optional, with "
                "allowable_stress_range.",
                "M_C",
            ),
            Param(
                "allowable_stress_range",
                "Allowable displacement stress range S_A = f·(1.25·S_c + 0.25·S_h), mechanical/P-604.",
                unit="MPa",
                symbol="S_A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cycle_factor",
                "Cyclic stress range factor f applied to the unused sustained allowance.",
                symbol="f",
                default=1.0,
                default_reason="f is 1.0 up to 7000 equivalent full temperature cycles",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.2,
            ),
        ),
        outputs=(
            Output("sustained_stress", "Sustained longitudinal stress.", "MPa", "S_L"),
            Output("sustained_ratio", "S_L divided by S_h.", "", "U_L"),
            Output("occasional_stress", "Sustained plus occasional stress.", "MPa", "S_O"),
            Output("occasional_allowable", "k·S_h.", "MPa", "S_Oa"),
            Output("occasional_ratio", "Occasional stress divided by k·S_h.", "", "U_O"),
            Output("displacement_stress", "Displacement stress range.", "MPa", "S_E"),
            Output("displacement_allowable", "S_A plus the unused sustained allowance.", "MPa", "S_Ea"),
            Output("displacement_ratio", "S_E divided by its allowable.", "", "U_E"),
            Output("pressure_stress", "Longitudinal pressure stress.", "MPa", "S_lp", intermediate=True),
            Output("section_modulus", "Section modulus of the nominal pipe.", "cm**3", "Z", intermediate=True),
        ),
        formulas=(
            "S_L = P·D_o/(4·t_n) + 0.75·i·M_A/Z ≤ S_h",
            "S_O = S_L + 0.75·i·M_B/Z ≤ k·S_h",
            "S_E = i·M_C/Z ≤ S_A + f·(S_h − S_L)",
            "Z = π·(D_o⁴ − d⁴)/(32·D_o)",
        ),
        assumptions=(
            "The product 0.75·i is taken as at least 1.0.",
            "Stresses are on the nominal pipe section, as the code specifies; allowances are not deducted.",
            "Moments are resultants from a pipe stress analysis at the point checked.",
        ),
        limitations=(
            "This is the equation set of B31.1 editions before 2020; later editions use separate indices for "
            "axial force, bending and torsion, which may give different results at fittings.",
            "Reduced-outlet branch connections use an effective section modulus that is not implemented.",
            "It checks one point; finding the moments needs a flexibility analysis of the whole system.",
            "For process piping use mechanical/P-606 and mechanical/P-605.",
        ),
        sources=(B311_STRESS,),
        related=("mechanical/P-604", "mechanical/P-605", "mechanical/P-606", "mechanical/P-607"),
        formula=_formula,
    )
)
