"""mechanical/T-5002 — unstiffened height of a tank shell and its intermediate wind girders."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import DIAMETER, OTHER_EDITIONS, WIND_SPEED, api650, courses, positive

CALC_ID = "mechanical/T-5002"


def _formula(v, ctx):
    d, rows = v["diameter"], v["courses"]
    thin = min(row["thickness"] for row in rows)
    wind = (v["wind_speed"] / 190.0) ** 2
    height = 9.47 * thin * math.sqrt((thin / d) ** 3) / wind
    if v["total_pressure"] is not None and v["total_pressure"] > 1.72:
        height *= 1.72 / v["total_pressure"]
    shrink = [math.sqrt((thin / row["thickness"]) ** 5) for row in rows]
    transformed = sum(k * row["height"] for k, row in zip(shrink, rows, strict=True))
    count = max(math.ceil(transformed / height * (1.0 - 1e-12)) - 1, 0)

    def below_top(depth: float) -> tuple[float, int]:
        """Real distance from the top for a distance on the transformed shell, and the course it falls in."""
        real = 0.0
        for number in range(len(rows) - 1, -1, -1):
            part = shrink[number] * rows[number]["height"]
            if depth <= part or number == 0:
                return real + depth / shrink[number], number
            depth -= part
            real += rows[number]["height"]
        raise AssertionError

    shell = sum(row["height"] for row in rows)
    result = {
        "maximum_height": height,
        "transformed_height": transformed,
        "girders": float(count),
        "shell_height": shell,
        "utilization": 100.0 * transformed / height,
    }
    if count:
        distance, number = below_top(transformed / (count + 1))
        # 5.9.7.6.1: the real distance may replace H_1 if the girder sits at the transposed place.
        spacing = min(height, distance)
        result.update(
            section_modulus=d**2 * height / 17.0 * wind,
            reduced_modulus=d**2 * spacing / 17.0 * wind,
            girder_depth=distance,
            girder_elevation=shell - distance,
            shell_width=13.4 * math.sqrt(d * rows[number]["thickness"]),
        )
        joints, z = [], 0.0
        for row in rows[:-1]:
            z += row["height"]
            joints.append(z)
        if any(abs(shell - distance - z) < 0.15 for z in joints):
            ctx.warn("near_joint", "The girder falls within 150 mm of a horizontal weld. Put it 150 mm below the weld.")
        if count > 1:
            ctx.warn(
                "several_girders",
                f"{count} girders are needed. The place shown is that of the top one, at equal distances on the transformed shell.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 intermediate wind girders",
        version="1.0.0",
        summary=(
            "Largest height of a tank shell without stiffening against wind, the transformed height of a shell with courses of "
            "different thickness, and the number, place and section modulus of intermediate wind girders."
        ),
        keywords=(
            "intermediate wind girder",
            "maximum unstiffened height",
            "transformed shell height",
            "transposed width",
            "tank shell buckling wind",
            "中间抗风圈",
            "罐壁当量高度",
            "加强圈间距",
            "罐壁风载失稳",
        ),
        inputs=(
            DIAMETER,
            courses(),
            WIND_SPEED,
            positive(
                "total_pressure",
                "Wind pressure and vacuum on the shell together, where the purchaser asks for more than 1.72 kPa. Wind speed is "
                "counted on top of it.",
                "kPa",
                "p",
                required=False,
            ),
        ),
        outputs=(
            Output("maximum_height", "Largest height without a girder, for the thinnest course.", "m", "H_1"),
            Output("transformed_height", "Height of the shell transformed to the thinnest course.", "m", "H_tr"),
            Output("girders", "Number of intermediate girders.", "1", "n"),
            Output("utilization", "Transformed over largest height.", "percent", "η"),
            Output("section_modulus", "Smallest section modulus of a girder.", "cm**3", "Z"),
            Output(
                "reduced_modulus",
                "Smallest section modulus if the girder sits at the place given here.",
                "cm**3",
                "Z_r",
            ),
            Output("girder_depth", "Distance of the top girder from the top of the shell.", "m", "z_g"),
            Output("girder_elevation", "Height of the top girder above the tank bottom.", "m", "h_g"),
            Output("shell_width", "Width of shell above and below the girder that counts with it.", "mm", "b"),
            Output("shell_height", "Height of the shell.", "m", "H_s"),
        ),
        formulas=(
            "H_1 = 9.47·t·√((t/D)³)·(190/V)², t in mm of the thinnest course, D in m, V in km/h",
            "H_1 is multiplied by 1.72/p for p > 1.72 kPa",
            "W_tr = W_i·√((t/t_i)⁵), H_tr = Σ W_tr",
            "n = smallest whole number with H_tr/(n + 1) ≤ H_1, η = H_tr/H_1",
            "z_g is the place of H_tr/(n + 1) on the real shell, h_g = H_s − z_g",
            "Z = D²·H_1/17·(V/190)², Z_r with min(H_1, z_g) in place of H_1, b = 13.4·√(D·t_g)",
        ),
        assumptions=(
            "The top of the shell is held by a roof, a top angle or a top wind girder.",
            "The basic pressure is 1.48 kPa of wind at 190 km/h and 0.24 kPa of vacuum or drag.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Use corroded thicknesses if the purchaser asks for the check in the corroded state.",
            "Vacuum above 0.25 kPa needs Appendix V of the standard.",
        ),
        sources=(
            api650(
                "5.9.7.1 to 5.9.7.6",
                "Unstiffened height, transposed width, place, section modulus and width of shell in SI units.",
            ),
        ),
        related=("mechanical/T-5001", "mechanical/T-5101", "mechanical/V-3013"),
        formula=_formula,
    )
)
