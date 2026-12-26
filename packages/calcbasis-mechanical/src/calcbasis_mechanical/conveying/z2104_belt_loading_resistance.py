"""mechanical/Z-2104 — resistance and acceleration length at the loading point of a belt."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import G, belt_code, density, scope_error

CALC_ID = "mechanical/Z-2104"


def _formula(v, ctx):
    speed, start = v["speed"], v["feed_speed"]
    if start > speed:
        raise scope_error(
            CALC_ID,
            "the material lands faster than the belt runs.",
            "It then pushes the belt and wears it; slow the feed.",
        )
    mass = v["flow"] / 3.6
    volume = mass / v["bulk_density"]
    inertia = mass * (speed - start)
    length = (speed**2 - start**2) / (2.0 * G * v["belt_friction"])
    skirt = 0.0
    if v["skirt_width"] is not None:
        mean = (speed + start) / 2.0
        width = v["skirt_width"] / 1000.0
        skirt = v["skirt_friction"] * volume**2 * v["bulk_density"] * G * length / (mean * width) ** 2
    return {
        "inertia_force": inertia,
        "acceleration_length": length,
        "skirt_force": skirt,
        "total_force": inertia + skirt,
        "power": (inertia + skirt) * speed / 1000.0,
        "acceleration_time": (speed - start) / (G * v["belt_friction"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Resistance and acceleration length at the loading point of a belt",
        version="1.0.0",
        summary="Force to bring the material up to belt speed, the friction on the skirts in that zone and the length it takes, with the power for it.",
        keywords=(
            "loading point resistance",
            "acceleration of material on a belt",
            "acceleration length",
            "skirt board length",
            "inertia resistance",
            "受料点阻力",
            "加速段长度",
            "导料槽长度",
            "惯性阻力",
            "给料速度",
        ),
        inputs=(
            Param("flow", "Mass flow.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            density(),
            Param(
                "speed", "Speed of the belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "feed_speed",
                "Speed of the material along the belt when it lands.",
                unit="m/s",
                symbol="V_0",
                required=False,
                default=0.0,
                default_reason="material drops straight down, the worst case",
                hard_min=0.0,
            ),
            Param(
                "skirt_width",
                "Clear width between the skirt plates; leave out if there are none.",
                unit="mm",
                symbol="b_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_friction",
                "Friction between material and belt, 0.5 to 0.7.",
                symbol="μ_1",
                required=False,
                default=0.5,
                default_reason="lowest value of the code, longest zone",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "skirt_friction",
                "Friction between material and skirt plates, 0.5 to 0.7.",
                symbol="μ_2",
                required=False,
                default=0.7,
                default_reason="highest value of the code, largest force",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("inertia_force", "Force that speeds the material up.", "N", "R_a"),
            Output("acceleration_length", "Length until the material has the speed of the belt.", "m", "l_a"),
            Output("skirt_force", "Friction on the skirts in this length.", "N", "R_sks"),
            Output("total_force", "Sum of both.", "N", "R_t"),
            Output("power", "Power for the total force.", "kW", "P"),
            Output("acceleration_time", "Time until the material has the speed of the belt.", "s", "t_a"),
        ),
        formulas=(
            "Q_v = Q/(3.6·ρ), R_a = Q_v·ρ·(V − V_0)",
            "l_a = (V² − V_0²)/(2·g·μ_1), t_a = (V − V_0)/(g·μ_1)",
            "R_sks = μ_2·Q_v²·ρ·g·l_a/[((V + V_0)/2)²·b_1²]",
            "R_t = R_a + R_sks, P = R_t·V",
        ),
        assumptions=(
            "The belt is level at the loading point; the material is speeded up by friction with a constant force.",
            "The skirts carry the side pressure of a liquid of the bulk density.",
        ),
        limitations=(
            "On a belt that goes up the zone is longer; load on a level part if possible.",
            "The code also asks for skirts of 0.6 to 1.0 m per 0.5 m/s of belt speed and at least 1.6 m, which is often longer than the length found here.",
        ),
        sources=(
            belt_code(
                "Clauses 8.5.1.3 and 8.13.2.2, equations 12, 13 and 17",
                "Read for the forces, the length and the friction values.",
            ),
        ),
        related=(
            "mechanical/Z-2101",
            "mechanical/Z-2106",
            "mechanical/Z-2108",
        ),
        formula=_formula,
    )
)
