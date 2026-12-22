"""Shared sources, inputs and speeds of the planetary, bevel and worm gear calculations (M-44xx to M-47xx)."""

from __future__ import annotations

from typing import NamedTuple

from calcbasis import CalcError, Param, Source

from ._drive import positive, whole

RP_1152_URL = "https://ntrs.nasa.gov/citations/19860005142"


def nasa(section: str, note: str) -> Source:
    return Source(
        title="Coy, J. J.; Townsend, D. P.; Zaretsky, E. V.: Gearing, NASA Reference Publication 1152 (AVSCOM TR 84-C-15)",
        publisher="NASA, 1985",
        license_status="public_domain",
        section=section,
        url=RP_1152_URL,
        note=note,
    )


WILLIS = Source(
    title="Speeds of a planetary gear set (Willis)",
    license_status="own_derivation",
    note="Seen from the carrier the set is an ordinary gear train with the ratio i_0 = −z_r/z_s, so "
    "n_s − n_c = i_0·(n_r − n_c). With stepped planets i_0 = −(z_p1/z_s)·(z_r/z_p2).",
)


class PlanetSet(NamedTuple):
    sun: int
    ring: int
    planet_sun: float  # teeth of the planet that mesh with the sun
    planet_ring: float  # teeth of the planet that mesh with the ring
    basic_ratio: float  # n_s/n_r with the carrier at rest, negative


SUN = positive("sun_teeth", "Number of teeth of the sun gear.", None, "z_s")
RING = positive("ring_teeth", "Number of teeth of the internal ring gear, as a positive number.", None, "z_r")
PLANET = positive(
    "planet_teeth",
    "Number of teeth of a planet. Leave out for (z_r − z_s)/2, which fits without profile shift.",
    None,
    "z_p",
    required=False,
)
PLANET_RING = positive(
    "planet_teeth_ring",
    "Stepped planets only: teeth of the planet step that meshes with the ring; planet_teeth then meshes with the sun.",
    None,
    "z_p2",
    required=False,
)


def planet_set(calc_id: str, v: dict) -> PlanetSet:
    sun = whole(calc_id, v["sun_teeth"], "the number of teeth of the sun", 1)
    ring = whole(calc_id, v["ring_teeth"], "the number of teeth of the ring gear", 1)
    if ring <= sun:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the ring gear ({ring} teeth) has to be larger than the sun ({sun} teeth).",
            hint="Check whether sun_teeth and ring_teeth are swapped.",
        )
    first, second = v["planet_teeth"], v.get("planet_teeth_ring")
    if first is None:
        if second is not None:
            raise CalcError(
                "missing_input",
                f"{calc_id}: a stepped planet needs both numbers of teeth.",
                hint="Give planet_teeth, the step that meshes with the sun, as well.",
            )
        if (ring - sun) % 2:
            raise CalcError(
                "missing_input",
                f"{calc_id}: z_r − z_s = {ring - sun} is odd, so the planet cannot have (z_r − z_s)/2 teeth.",
                hint="Give planet_teeth; such a set needs profile shift.",
            )
        first = (ring - sun) // 2
    first = whole(calc_id, first, "the number of teeth of the planet", 1)
    second = first if second is None else whole(calc_id, second, "the number of teeth of the second planet step", 1)
    if second >= ring:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: a planet with {second} teeth does not fit into a ring gear with {ring} teeth.",
            hint="The planet has to be smaller than the ring gear.",
        )
    return PlanetSet(sun, ring, first, second, -(first / sun) * (ring / second))


def speed(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="rpm", symbol=symbol, required=False, hard_min=-1e6, hard_max=1e6)


SPEEDS = (
    speed("sun_speed", "Speed of the sun; zero if it is held. Give exactly two of the three speeds.", "n_s"),
    speed("ring_speed", "Speed of the ring gear; zero if it is held. Negative turns the other way.", "n_r"),
    speed("carrier_speed", "Speed of the planet carrier; zero if it is held.", "n_c"),
)


def three_speeds(calc_id: str, v: dict, ratio: float) -> tuple[float, float, float]:
    """Speeds of sun, ring and carrier from two of them."""
    sun, ring, carrier = v["sun_speed"], v["ring_speed"], v["carrier_speed"]
    if sum(x is not None for x in (sun, ring, carrier)) != 2:
        raise CalcError(
            "missing_input" if sum(x is not None for x in (sun, ring, carrier)) < 2 else "conflicting_inputs",
            f"{calc_id}: exactly two of sun_speed, ring_speed and carrier_speed are needed.",
            hint="Give zero for the member that is held, the speed of the driven or driving one, and leave out the third.",
        )
    if carrier is None:
        carrier = (sun - ratio * ring) / (1.0 - ratio)
    elif sun is None:
        sun = ratio * ring + (1.0 - ratio) * carrier
    else:
        ring = (sun - (1.0 - ratio) * carrier) / ratio
    return sun, ring, carrier
