"""mechanical/G-7301 — simply supported purlin on a sloping roof: biaxial bending with sag rods."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7301"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# sag rods -> (moment at a rod / (q·L²), largest span moment between rods / (q·L²), force per rod / (q·L))
MINOR_AXIS = {
    "none": (0.0, 1.0 / 8.0, 0.0),
    "one_at_midspan": (1.0 / 32.0, 9.0 / 512.0, 5.0 / 8.0),
    "two_at_third_points": (1.0 / 90.0, 0.08 / 9.0, 1.1 / 3.0),
}

MECHANICS = Source(
    title="Biaxial bending of purlins with sag rods (statics; continuous beam coefficients for two and three "
    "equal spans, as tabulated in structural analysis texts and steel design handbooks)",
    license_status="public_domain",
    note="The vertical load is resolved normal and parallel to the roof. Normal to the roof the purlin spans "
    "simply between frames. Parallel to the roof the sag rods act as rigid supports, so the purlin is a "
    "continuous beam of two or three equal spans: support moment q·l²/8 with one rod (l = L/2) and "
    "0.1·q·l² with two rods (l = L/3); rod reactions 1.25·q·l and 1.1·q·l.",
)


def minor_axis(sag_rods: str, load: float, span: float) -> tuple[float, float, float]:
    """Moment at a rod, largest moment between rods, and force per rod, for the load parallel to the roof."""
    at_rod, between, rod = MINOR_AXIS[sag_rods]
    return at_rod * load * span**2, between * load * span**2, rod * load * span


def _formula(v, ctx):
    span = v["span"]
    slope = math.radians(v["roof_slope"])
    q = v["vertical_load"]
    normal = q * math.cos(slope)
    parallel = q * math.sin(slope)
    major = normal * span**2 / 8.0
    at_rod, between, rod = minor_axis(v["sag_rods"], parallel, span)
    wx = v["section_modulus_major"]
    wy = v["section_modulus_minor"]
    if v["sag_rods"] == "none":
        checks = [(major, between)]
    elif v["sag_rods"] == "one_at_midspan":
        # at the rod (midspan) and at the largest minor-axis span moment, 3/16 of the span from the end
        x = 3.0 / 16.0
        checks = [(major, at_rod), (normal * span**2 * x * (1.0 - x) / 2.0, between)]
    else:
        # at a rod (third point), at midspan, and at the largest end-span moment, 0.4·l from the end
        x = 0.4 / 3.0
        checks = [
            (normal * span**2 / 9.0, at_rod),
            (major, parallel * span**2 / 360.0),
            (normal * span**2 * x * (1.0 - x) / 2.0, between),
        ]
    stress = max(mx * 1.0e6 / wx + my * 1.0e6 / wy for mx, my in checks)
    if v["sag_rods"] == "none" and parallel * span**2 / 8.0 * 1.0e6 / wy > major * 1.0e6 / wx:
        ctx.warn(
            "minor_axis_governs",
            "Without sag rods the bending about the weak axis causes more stress than the bending about the "
            "strong axis. Sag rods would reduce it by a factor of 4 or more.",
        )
    return {
        "load_normal": normal,
        "load_parallel": parallel,
        "moment_major": major,
        "moment_minor_at_rod": at_rod,
        "moment_minor_span": between,
        "sag_rod_force": rod,
        "max_stress": stress,
        "shear_major": normal * span / 2.0,
        "stress_major": major * 1.0e6 / wx,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Purlin on a sloping roof: biaxial bending with sag rods",
        version="1.0.0",
        summary=(
            "Bending moments about both axes of a simply supported purlin under a vertical line load on a "
            "sloping roof, with no sag rod, one at midspan or two at the third points. Returns the load "
            "components, the strong-axis moment, the weak-axis moments at and between the rods, the force in "
            "each sag rod from this purlin and the largest combined elastic bending stress."
        ),
        keywords=(
            "purlin",
            "sag rod",
            "biaxial bending",
            "roof slope",
            "purlin design",
            "tie rod force",
            "檩条",
            "拉条",
            "双向受弯",
            "檩条内力",
            "屋面坡度",
            "拉条拉力",
        ),
        inputs=(
            Param("span", "Span of the purlin between frames.", unit="m", symbol="L", **_POS),
            Param(
                "vertical_load",
                "Vertical line load on the purlin, including its own weight.",
                unit="kN/m",
                symbol="q",
                **_POS,
            ),
            Param(
                "roof_slope",
                "Slope of the roof from the horizontal.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "sag_rods",
                "Sag rods restraining the purlin in the plane of the roof.",
                kind="choice",
                choices=("none", "one_at_midspan", "two_at_third_points"),
            ),
            Param(
                "section_modulus_major",
                "Elastic section modulus about the strong axis (parallel to the roof).",
                unit="mm**3",
                symbol="W_x",
                **_POS,
            ),
            Param(
                "section_modulus_minor",
                "Elastic section modulus about the weak axis, for the flange tips.",
                unit="mm**3",
                symbol="W_y",
                **_POS,
            ),
        ),
        outputs=(
            Output("moment_major", "Largest moment about the strong axis, at midspan.", "kN*m", "M_x"),
            Output(
                "moment_minor_at_rod",
                "Moment about the weak axis at a sag rod (zero without rods).",
                "kN*m",
                "M_y,r",
            ),
            Output(
                "moment_minor_span", "Largest moment about the weak axis between supports or rods.", "kN*m", "M_y,s"
            ),
            Output("sag_rod_force", "Force each sag rod takes from this purlin.", "kN", "N_r"),
            Output("max_stress", "Largest sum of the two elastic bending stresses along the purlin.", "MPa", "σ_max"),
            Output("load_normal", "Load component normal to the roof.", "kN/m", "q_n", intermediate=True),
            Output("load_parallel", "Load component parallel to the roof.", "kN/m", "q_p", intermediate=True),
            Output("shear_major", "End reaction normal to the roof.", "kN", "V", intermediate=True),
            Output("stress_major", "Stress from the strong-axis moment alone.", "MPa", "σ_x", intermediate=True),
        ),
        formulas=(
            "q_n = q·cos α",
            "q_p = q·sin α",
            "M_x = q_n·L²/8",
            "no rod: M_y = q_p·L²/8",
            "one rod: M_y = q_p·L²/32 at the rod, 9·q_p·L²/512 between; N_r = 0.625·q_p·L",
            "two rods: M_y = q_p·L²/90 at the rods, q_p·L²/112.5 between; N_r = 0.367·q_p·L",
            "σ = M_x/W_x + M_y/W_y",
        ),
        assumptions=(
            "The load is vertical and acts through the shear centre, so there is no torsion. Wind normal to "
            "the roof can be handled by entering it with a slope of zero and adding the results.",
            "The purlin is simply supported at the frames and continuous over the sag rods, which are "
            "treated as rigid supports in the plane of the roof.",
            "The stresses are elastic and are added at the most stressed corner at each of the critical sections.",
        ),
        limitations=(
            "Purlins continuous over the frames, sleeved or lapped systems are not covered.",
            "The sag rod force is what one purlin delivers. Rods higher up the slope collect the forces of "
            "all purlins below them, and the ridge detail must anchor the total.",
            "No resistance check is made: lateral-torsional buckling under uplift, local buckling of "
            "cold-formed sections and restraint from sheeting depend on the design standard.",
            "Channels and Z-sections loaded away from the shear centre twist; that is not included.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3606", "mechanical/G-3603", "mechanical/G-3601"),
        formula=_formula,
    )
)
