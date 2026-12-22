"""mechanical/M-4702 — can a planetary gear set be assembled?"""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive, whole
from ._gear import ADDENDUM
from ._gear_train import PLANET, PLANET_RING, RING, SUN, nasa, planet_set

CALC_ID = "mechanical/M-4702"

SPACING = Source(
    title="Assembly of a planetary gear set with equally spaced planets",
    license_status="own_derivation",
    note="Between two neighbouring planet positions, 1/N of a turn apart, the sun has z_s/N and the ring gear z_r/N teeth. A "
    "planet fits if it can be turned so that both its meshes close: z_s·z_p2 + z_r·z_p has to be a multiple of "
    "N·gcd(z_p, z_p2). With one planet gear this is the known rule that z_s + z_r is a multiple of N.",
)


def _formula(v, ctx):
    s = planet_set(CALC_ID, v)
    count = whole(CALC_ID, v["planets"], "the number of planets", 1)
    stepped = v["planet_teeth_ring"] is not None
    m = v["module"]
    m2 = m if v["module_ring"] is None else v["module_ring"]
    if v["module_ring"] is not None and not stepped:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: a second module only makes sense for stepped planets.",
            hint="Leave module_ring out, or give planet_teeth_ring.",
        )
    step = math.gcd(int(s.planet_sun), int(s.planet_ring))
    quotient = (s.sun * s.planet_ring + s.ring * s.planet_sun) / (step * count)
    a_sun, a_ring = m * (s.sun + s.planet_sun) / 2.0, m2 * (s.ring - s.planet_ring) / 2.0
    a = a_sun if v["centre_distance"] is None else v["centre_distance"]
    tip = max(
        m * (s.planet_sun + 2.0 * v["addendum_coefficient"])
        if v["planet_tip_diameter"] is None
        else v["planet_tip_diameter"],
        m2 * (s.planet_ring + 2.0 * v["addendum_coefficient"]) if stepped else 0.0,
    )
    gap = 2.0 * a * math.sin(math.pi / count) - tip if count > 1 else None
    most = int(math.pi / math.asin(min(1.0, tip / (2.0 * a))) + 1e-9) if tip < 2.0 * a else 1
    if abs(quotient - round(quotient)) > 1e-9:
        ctx.warn(
            "does_not_assemble",
            f"The assembly number {quotient:g} is not whole: {count} equally spaced planets cannot be put in. Change a number of "
            "teeth or the number of planets.",
        )
    if gap is not None and gap <= 0.0:
        ctx.warn(
            "planets_touch", f"Neighbouring planets overlap by {-gap:.3g} mm. At most {most} planets fit side by side."
        )
    if abs(a_sun - a_ring) > 1e-9 * a_sun:
        ctx.warn(
            "not_coaxial",
            f"Without profile shift the sun mesh needs a centre distance of {a_sun:g} mm and the ring mesh {a_ring:g} mm. Both "
            "have to run at the same one: change a number of teeth or shift the profiles.",
        )
    result = {
        "assembly_number": quotient,
        "centre_distance_sun": a_sun,
        "centre_distance_ring": a_ring,
        "largest_planet_count": most,
        "mesh_phase": (s.sun / count) % 1.0,
        "spacing_step": 360.0 * step / (s.sun * s.planet_ring + s.ring * s.planet_sun),
    }
    if gap is not None:
        result["planet_gap"] = gap
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Assembly conditions of a planetary gear set",
        version="1.0.0",
        summary=(
            "Checks whether equally spaced planets can be assembled, whether neighbouring planets clear each other and whether sun, "
            "planets and ring gear share one axis, for plain and stepped planets."
        ),
        keywords=(
            "planetary gear assembly",
            "equal planet spacing",
            "number of planets",
            "planet clearance",
            "coaxial condition",
            "planet phasing",
            "行星轮装配条件",
            "同心条件",
            "邻接条件",
            "均布",
            "行星轮个数",
        ),
        inputs=(
            SUN,
            RING,
            PLANET,
            PLANET_RING,
            positive("planets", "Number of planets, equally spaced.", None, "N", hard_max=50.0),
            positive("module", "Module; transverse module for helical gears.", "mm", "m"),
            positive(
                "module_ring",
                "Stepped planets only: module of the ring mesh, if it differs.",
                "mm",
                "m_2",
                required=False,
            ),
            positive(
                "centre_distance",
                "Centre distance of sun and planet. Leave out for gears without profile shift.",
                "mm",
                "a",
                required=False,
            ),
            positive(
                "planet_tip_diameter",
                "Tip diameter of the planet that meshes with the sun. Leave out for a gear without profile shift.",
                "mm",
                "d_ap",
                required=False,
            ),
            ADDENDUM,
        ),
        outputs=(
            Output("assembly_number", "Has to be a whole number for equally spaced planets.", "1", "G"),
            Output("planet_gap", "Gap between the tip circles of neighbouring planets.", "mm", "s_p"),
            Output("largest_planet_count", "Most planets that clear each other.", "1", "N_max"),
            Output("centre_distance_sun", "Centre distance of the sun mesh without profile shift.", "mm", "a_sp"),
            Output("centre_distance_ring", "Centre distance of the ring mesh without profile shift.", "mm", "a_pr"),
            Output("mesh_phase", "Phase between the meshes of neighbouring planets, in mesh periods.", "1", "φ_z"),
            Output("spacing_step", "Smallest step in which planets can be placed around the sun.", "deg", "Δφ"),
        ),
        formulas=(
            "G = (z_s + z_r)/N; stepped planets: G = (z_s·z_p2 + z_r·z_p)/(N·gcd(z_p, z_p2))",
            "s_p = 2·a·sin(π/N) − d_ap, d_ap = m·(z_p + 2·h_a*)",
            "a_sp = m·(z_s + z_p)/2, a_pr = m_2·(z_r − z_p2)/2",
            "φ_z = frac(z_s/N), Δφ = 360°/(z_s + z_r)",
        ),
        assumptions=(
            "The planets of one set are alike; the two steps of a stepped planet are in the same position on every planet.",
            "The larger of the two steps of a planet decides the gap.",
        ),
        limitations=(
            "The gap has to leave room for the carrier webs and for oil; the least gap is a matter of design.",
            "Interference of the planet with the internal teeth is not checked.",
            "A mesh phase of zero means that all planets are in phase; other values cancel part of the vibration.",
        ),
        sources=(
            SPACING,
            nasa(
                "9.3",
                "Read for the rule of a simple train, (N_R + N_S)/q a whole number, and for the remark that sets with four "
                "planets reach a ratio of 6.8 and with five planets 4.8 before the planets touch. Its rule for compound "
                "planets, (N_R·N_P,S − N_S·N_P,R)/q, is not used: with equal steps it does not turn into the simple rule.",
            ),
        ),
        related=("mechanical/M-4701", "mechanical/M-4703", "mechanical/M-4005"),
        formula=_formula,
    )
)
