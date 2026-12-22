"""mechanical/M-4701 — speeds and ratios of a planetary gear set."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gear_train import PLANET, PLANET_RING, RING, SPEEDS, SUN, WILLIS, nasa, planet_set, three_speeds

CALC_ID = "mechanical/M-4701"


def _formula(v, ctx):
    s = planet_set(CALC_ID, v)
    ratio = s.basic_ratio
    sun, ring, carrier = three_speeds(CALC_ID, v, ratio)
    spin = -(sun - carrier) * s.sun / s.planet_sun
    result = {
        "sun_speed_result": sun,
        "ring_speed_result": ring,
        "carrier_speed_result": carrier,
        "planet_speed": carrier + spin,
        "planet_bearing_speed": spin,
        "ratio_ring_held": 1.0 - ratio,
        "ratio_sun_held": 1.0 - 1.0 / ratio,
        "ratio_carrier_held": ratio,
        "mesh_frequency_sun": abs(sun - carrier) * s.sun / 60.0,
    }
    if s.planet_ring != s.planet_sun:
        result["mesh_frequency_ring"] = abs(ring - carrier) * s.ring / 60.0
    if s.planet_ring == s.planet_sun and s.ring != s.sun + 2 * s.planet_sun:
        ctx.warn(
            "needs_profile_shift",
            f"z_r = {s.ring} is not z_s + 2·z_p = {s.sun + 2 * s.planet_sun:g}: sun and ring gear only share an axis with "
            "profile shift. Check the set with mechanical/M-4702.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Planetary gear ratio and speeds",
        version="1.0.0",
        summary=(
            "Speeds of sun, ring gear, carrier and planets of a planetary gear set from any two of them (Willis equation), and "
            "the ratios with the ring, the sun or the carrier held, for plain and stepped planets."
        ),
        keywords=(
            "planetary gear ratio",
            "epicyclic gear train",
            "Willis equation",
            "sun gear speed",
            "ring gear held",
            "carrier speed",
            "differential gear speed",
            "stepped planet",
            "行星传动比",
            "行星齿轮",
            "太阳轮",
            "行星架",
            "差动轮系",
        ),
        inputs=(SUN, RING, PLANET, PLANET_RING, *SPEEDS),
        outputs=(
            Output("sun_speed_result", "Speed of the sun.", "rpm", "n_s"),
            Output("ring_speed_result", "Speed of the ring gear.", "rpm", "n_r"),
            Output("carrier_speed_result", "Speed of the carrier.", "rpm", "n_c"),
            Output("planet_speed", "Speed of the planets, seen from the housing.", "rpm", "n_p"),
            Output(
                "planet_bearing_speed", "Speed of the planets on their pins, relative to the carrier.", "rpm", "n_pc"
            ),
            Output("ratio_ring_held", "Sun to carrier speed, n_s/n_c, with the ring gear held.", "1", "i_sc"),
            Output("ratio_sun_held", "Ring to carrier speed, n_r/n_c, with the sun held.", "1", "i_rc"),
            Output("ratio_carrier_held", "Basic ratio n_s/n_r with the carrier held.", "1", "i_0"),
            Output("mesh_frequency_sun", "Mesh frequency; with stepped planets that of the sun mesh.", "Hz", "f_z"),
            Output("mesh_frequency_ring", "Mesh frequency of the ring mesh of stepped planets.", "Hz", "f_z2"),
        ),
        formulas=(
            "i_0 = −z_r/z_s; stepped planets: i_0 = −(z_p/z_s)·(z_r/z_p2)",
            "n_s − n_c = i_0·(n_r − n_c)",
            "i_sc = 1 − i_0, i_rc = 1 − 1/i_0",
            "n_pc = −(n_s − n_c)·z_s/z_p, n_p = n_c + n_pc",
            "f_z = |n_s − n_c|·z_s/60",
        ),
        assumptions=(
            "All speeds count in the same direction of rotation; a negative result turns the other way.",
            "Each planet meshes with the external sun and the internal ring gear.",
        ),
        limitations=(
            "Sets with two suns, two ring gears or meshing planet pairs are not covered.",
            "Whether the set can be assembled is checked by mechanical/M-4702.",
        ),
        sources=(
            WILLIS,
            nasa(
                "9.3, table 21",
                "Read for the ratios of a simple epicyclic train: arm 1 and sun fixed gives the ring 1 + N_S/N_R turns, arm 1 "
                "and ring fixed gives the sun 1 + N_R/N_S turns.",
            ),
        ),
        related=("mechanical/M-4702", "mechanical/M-4703", "mechanical/M-4704", "mechanical/M-4412"),
        formula=_formula,
    )
)
