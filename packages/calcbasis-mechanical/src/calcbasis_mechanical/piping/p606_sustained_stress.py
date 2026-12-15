"""mechanical/P-606 — ASME B31.3 sustained and occasional longitudinal stress."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p603_pressure_stresses import OUTSIDE_DIAMETER, PRESSURE, section
from .p605_displacement_stress_range import MOMENTS, NOMINAL_WALL, SIFS

CALC_ID = "mechanical/P-606"
OCCASIONAL_FACTOR = 1.33

B313_320 = Source(
    title="ASME B31.3, Process Piping, para. 320 (sustained loads) and 302.3.6 (occasional loads)",
    license_status="method_cited",
    note="S_L = √((|S_a| + S_b)² + (2·S_t)²) with S_b = √((I_i·M_i)² + (I_o·M_o)²)/Z, S_t = I_t·M_t/(2·Z), "
    "S_a = I_a·F_a/A_p, sustained stress indices I_i and I_o equal to 0.75·i but not less than 1, I_a = I_t = 1, "
    "and section properties on the nominal thickness less allowances. S_L may not exceed S_h; with occasional "
    "loads the sum may not exceed 1.33·S_h. Restated from general knowledge of the code, not read against the "
    "current edition.",
)


def _formula(v, ctx):
    wall = v["nominal_thickness"] - v["allowances"]
    if wall <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the allowances ({v['allowances']:g} mm) use up the "
            f"whole nominal wall ({v['nominal_thickness']:g} mm). No result is returned.",
            hint="Check the nominal thickness and the allowances.",
        )
    od = v["outside_diameter"]
    sec = section(od, wall, CALC_ID)
    z = sec["modulus"]
    index_i = max(0.75 * v["in_plane_sif"], 1.0)
    index_o = max(0.75 * v["out_plane_sif"], 1.0)
    sb = math.hypot(index_i * v["in_plane_moment"], index_o * v["out_plane_moment"]) * 1e3 / z
    st = abs(v["torsional_moment"]) * 1e3 / (2.0 * z)
    pressure_stress = v["pressure"] * sec["bore_area"] / sec["metal_area"]
    sa = abs(pressure_stress + v["axial_force"] / sec["metal_area"])
    sl = math.sqrt((sa + sb) ** 2 + (2.0 * st) ** 2)
    occasional = v["load_case"] == "occasional"
    allow = v["allowable_stress_hot"] * (OCCASIONAL_FACTOR if occasional else 1.0)
    if sl > allow:
        ctx.warn(
            "exceeds_allowable",
            f"S_L ({sl:.1f} MPa) exceeds the allowable ({allow:.1f} MPa) for the {v['load_case']} case.",
        )
    return {
        "longitudinal_stress": sl,
        "allowable_stress": allow,
        "stress_ratio": sl / allow,
        "bending_stress": sb,
        "axial_stress": sa,
        "torsional_stress": st,
        "pressure_stress": pressure_stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 sustained and occasional stress",
        version="1.0.0",
        summary=(
            "Longitudinal stress S_L of ASME B31.3 at one point from pressure, weight and other sustained "
            "loads, with the sustained stress indices 0.75·i, on the corroded section, compared with S_h. For "
            "an occasional case (wind, earthquake, relief) give the combined moments and the limit becomes "
            "1.33·S_h."
        ),
        keywords=(
            "sustained stress",
            "SL B31.3",
            "longitudinal stress pressure weight",
            "occasional stress 1.33 Sh",
            "primary stress piping",
            "持续应力",
            "一次应力",
            "偶然载荷应力",
        ),
        inputs=(
            PRESSURE,
            OUTSIDE_DIAMETER,
            NOMINAL_WALL,
            Param(
                "allowances",
                "Sum of corrosion, erosion and thread or groove allowances deducted from the nominal wall. "
                "Give 0 if there are none; there is no default.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
            ),
            Param(
                "allowable_stress_hot",
                "Basic allowable stress S_h at the metal temperature of the load case. No default.",
                unit="MPa",
                symbol="S_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            *MOMENTS,
            *SIFS,
            Param(
                "axial_force",
                "Axial force from weight and other sustained loads, tension positive; the pressure end force is "
                "added by the calculation.",
                unit="N",
                symbol="F_a",
                default=0.0,
                default_reason="no axial force besides pressure",
            ),
            Param(
                "load_case",
                "sustained (pressure and weight) or occasional (sustained plus wind, earthquake or relief "
                "loads; give the combined moments).",
                kind="choice",
                choices=("sustained", "occasional"),
                default="sustained",
                default_reason="the basic check; the occasional case uses the same equation with a 1.33 limit",
            ),
        ),
        outputs=(
            Output("longitudinal_stress", "Sustained (or occasional) longitudinal stress.", "MPa", "S_L"),
            Output("allowable_stress", "S_h, or 1.33·S_h for the occasional case.", "MPa"),
            Output("stress_ratio", "S_L over the allowable.", "1"),
            Output("bending_stress", "Resultant bending stress.", "MPa", "S_b", intermediate=True),
            Output("axial_stress", "Axial stress with the pressure term.", "MPa", "S_a", intermediate=True),
            Output("torsional_stress", "Torsional stress.", "MPa", "S_t", intermediate=True),
            Output("pressure_stress", "Longitudinal pressure stress P·A_i/A_m.", "MPa", intermediate=True),
        ),
        formulas=(
            "I_i = max(0.75·i_i, 1); I_o = max(0.75·i_o, 1)",
            "S_b = √((I_i·M_i)² + (I_o·M_o)²)/Z",
            "S_t = M_t/(2·Z)",
            "S_a = |P·A_i/A_m + F_a/A_m|",
            "S_L = √((S_a + S_b)² + (2·S_t)²)",
        ),
        assumptions=(
            "Section properties use the nominal wall less allowances; mill tolerance is not deducted.",
            "The moments are for the same support condition the line has in operation.",
        ),
        limitations=(
            "It evaluates one point; the weight analysis that gives the moments is separate.",
            "The 1.33 factor has conditions in the code (duration, material, temperature) that are not checked.",
            "Restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B313_320,),
        related=("mechanical/P-604", "mechanical/P-605", "mechanical/P-603", "mechanical/P-607"),
        formula=_formula,
    )
)
