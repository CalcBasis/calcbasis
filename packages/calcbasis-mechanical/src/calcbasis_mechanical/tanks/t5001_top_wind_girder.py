"""mechanical/T-5001 — section modulus of the top wind girder of an open-top tank."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import DIAMETER, OTHER_EDITIONS, WIND_SPEED, api650, positive

CALC_ID = "mechanical/T-5001"


def _formula(v, ctx):
    d = v["diameter"]
    wind = (v["wind_speed"] / 190.0) ** 2
    modulus = d**2 * v["shell_height"] / 17.0 * wind
    result = {
        "section_modulus": modulus,
        "smallest_modulus": min(d, 61.0) ** 2 * v["shell_height"] / 17.0 * wind,
        "wind_factor": wind,
    }
    if v["shell_thickness"] is not None:
        result["shell_width"] = 16.0 * v["shell_thickness"]
    if v["given_modulus"] is not None:
        result["utilization"] = 100.0 * modulus / v["given_modulus"]
        if modulus > v["given_modulus"] * (1.0 + 1e-9):
            ctx.warn("too_weak", f"The girder needs {modulus:.4g} cm³, more than the given {v['given_modulus']:g} cm³.")
    if d > 61.0:
        ctx.warn(
            "large_diameter",
            "Above 60 m the purchaser and the manufacturer may agree on less, but not less than smallest_modulus.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 top wind girder section modulus",
        version="1.0.0",
        summary=(
            "Section modulus that the stiffening ring at the top of an open-top or external floating roof tank needs against wind."
        ),
        keywords=(
            "top wind girder",
            "wind girder section modulus",
            "stiffening ring open-top tank",
            "floating roof tank wind",
            "抗风圈",
            "顶部抗风圈",
            "抗风圈截面模量",
            "浮顶罐 风",
        ),
        inputs=(
            DIAMETER,
            positive(
                "shell_height",
                "Height of the tank shell with any freeboard above the highest filling level.",
                "m",
                "H_2",
            ),
            WIND_SPEED,
            positive(
                "shell_thickness",
                "Shell thickness at the ring, for the width that counts with it.",
                "mm",
                "t",
                required=False,
            ),
            positive("given_modulus", "Section modulus of the ring to check.", "cm**3", "Z_g", required=False),
        ),
        outputs=(
            Output("section_modulus", "Smallest section modulus of the ring.", "cm**3", "Z"),
            Output(
                "smallest_modulus",
                "Lower bound that may be agreed for large tanks, with D of at most 61 m.",
                "cm**3",
                "Z_61",
            ),
            Output("wind_factor", "Wind pressure over that at 190 km/h.", "1", "k_V"),
            Output(
                "shell_width",
                "Width of shell below the ring, and above it, that counts as part of the ring.",
                "mm",
                "b",
            ),
            Output("utilization", "Needed over given section modulus.", "percent", "η"),
        ),
        formulas=(
            "Z = D²·H_2/17·(V/190)², D and H_2 in m, V in km/h, Z in cm³",
            "Z_61 = Z with D = min(D, 61 m)",
            "k_V = (V/190)², b = 16·t, η = Z/Z_g",
        ),
        assumptions=("The ring sits at or near the top of the shell. V is a 3-second gust at 10 m height.",),
        limitations=(
            OTHER_EDITIONS,
            "The shell below the ring needs its own check, see mechanical/T-5002.",
            "A ring more than 0.6 m below the top also needs a top angle. Stair openings need the same section modulus around them.",
        ),
        sources=(
            api650(
                "5.9.6.1 and 5.9.6.2", "Section modulus in SI units, the note for large tanks and the width of shell."
            ),
        ),
        related=("mechanical/T-5002", "mechanical/T-5101", "mechanical/V-3201"),
        formula=_formula,
    )
)
