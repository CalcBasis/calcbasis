"""Air jets on a plate: source, inputs and relations shared by H-3301 and H-3302."""

from __future__ import annotations

import math

from calcbasis import Source

from ._common import positive, temperature
from ._convection import air, need_range

SURVEY_URL = "https://ntrs.nasa.gov/api/citations/19730016200/downloads/19730016200.pdf"


def survey(section: str, note: str) -> Source:
    return Source(
        title="NASA TM X-2778, Impingement heat transfer from turbulent air jets to flat plates: a literature survey",
        publisher="J. N. B. Livingood and P. Hrycak, NASA Lewis Research Center",
        year=1973,
        license_status="method_cited",
        section=section,
        url=SURVEY_URL,
        note=note,
    )


JET_VELOCITY = positive("velocity", "Velocity of the air at the exit of the nozzles.", "m/s", "U")
JET_DISTANCE = positive("distance", "Distance from the nozzle to the plate.", "mm", "z")
JET_TEMPERATURE = temperature("jet_temperature", "Temperature of the air of the jet.", "t_j")
PLATE_TEMPERATURE = temperature("plate_temperature", "Temperature of the plate.", "t_w")
JET_PRESSURE = positive(
    "pressure",
    "Absolute pressure of the air around the plate.",
    "kPa",
    "p",
    default=101.325,
    default_reason="standard atmosphere",
)

AIR_HEAT = 1005.0  # J/(kg·K)


class Jet:
    """Air of the jet at the mean of jet and plate temperature."""

    def __init__(self, calc_id: str, v: dict, ctx) -> None:
        self.film = (v["jet_temperature"] + v["plate_temperature"]) / 2.0
        need_range(calc_id, "the film temperature in °C", self.film, -50.0, 800.0)
        need_range(calc_id, "the pressure in kPa", v["pressure"], 20.0, 1000.0)
        p = air(self.film + 273.15, v["pressure"] * 1000.0)
        self.kinematic, self.k, self.pr = p["kinematic"], p["conductivity"], p["prandtl"]
        self.u = v["velocity"]
        cold = air(v["jet_temperature"] + 273.15, v["pressure"] * 1000.0)
        self.density = cold["density"]
        sound = math.sqrt(1.4 * v["pressure"] * 1000.0 / cold["density"])
        if self.u > 0.3 * sound:
            ctx.warn(
                "fast_jet", "The jet is faster than Mach 0.3: use its recovery temperature as the jet temperature."
            )

    def reynolds(self, velocity: float, length: float) -> float:
        return velocity * length / self.kinematic
