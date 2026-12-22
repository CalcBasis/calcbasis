"""mechanical/S-5010 — helical ribbon mixer in laminar flow."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, register

from ._common import BLENDING, positive

CALC_ID = "mechanical/S-5010"


def _formula(v, ctx):
    n, d, tank = v["speed"] / 60.0, v["ribbon_diameter"], v["tank_diameter"]
    mu = v["viscosity"]
    gap = 0.5 * (tank - d)
    constant = (
        82.8
        * v["ribbon_height"]
        / d
        * (gap / d) ** -0.38
        * (v["pitch"] / d) ** -0.35
        * (v["blade_width"] / 1000.0 / d) ** 0.20
        * v["ribbons"] ** 0.78
    )
    power = constant * mu * n**2 * d**3
    time = 896e3 * constant**-1.69 / n
    return {
        "power": power,
        "torque": power / (2.0 * math.pi * n),
        "power_constant": constant,
        "mixing_time": time,
        "revolutions": n * time,
        "reynolds": v["density"] * n * d**2 / mu,
        "wall_gap": gap * 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Helical ribbon mixer for thick liquids: power and mixing time",
        version="1.0.0",
        summary=(
            "Power, torque and mixing time of a helical ribbon impeller that sweeps the wall of the tank, for "
            "very viscous liquids in laminar flow. From the proportions of the ribbon and its gap to the wall."
        ),
        keywords=(
            "helical ribbon mixer",
            "viscous mixing power",
            "laminar mixing",
            "high viscosity agitator",
            "ribbon impeller power",
            "螺带搅拌",
            "螺带式搅拌器功率",
            "高粘度搅拌",
            "层流搅拌功率",
            "粘稠液体混合",
        ),
        inputs=(
            positive("speed", "Speed of the ribbon.", "rpm", "N"),
            positive("ribbon_diameter", "Outside diameter of the ribbon.", "m", "D"),
            positive("tank_diameter", "Inside diameter of the tank.", "m", "T_k"),
            positive("ribbon_height", "Height of the ribbon.", "m", "H"),
            positive("pitch", "Height of one full turn of the ribbon.", "m", "p"),
            positive("blade_width", "Width of the ribbon.", "mm", "b"),
            positive(
                "ribbons",
                "Number of ribbons on the shaft.",
                "1",
                "z",
                required=False,
                default=2.0,
                default_reason="double ribbon, as in the example of the source",
                whole=True,
            ),
            positive("viscosity", "Dynamic viscosity of the liquid.", "Pa*s", "μ"),
            positive("density", "Density of the liquid.", "kg/m**3", "ρ"),
        ),
        checks=(
            Check(
                "ribbon_fits",
                "hard",
                "The ribbon must be smaller than the tank",
                lambda v: v["ribbon_diameter"] < v["tank_diameter"],
                hint="The formula needs a gap between the ribbon and the wall.",
            ),
        ),
        outputs=(
            Output("power", "Power into the liquid.", "W", "P"),
            Output("torque", "Torque on the shaft.", "N*m", "T"),
            Output("mixing_time", "Time until the contents are uniform.", "s", "t_m"),
            Output("power_constant", "Power number times Reynolds number.", "1", "K_p"),
            Output("revolutions", "Turns of the ribbon in that time.", "1", "n_t"),
            Output("reynolds", "Reynolds number; the flow must be laminar.", "1", "Re"),
            Output("wall_gap", "Gap between the ribbon and the wall.", "mm", "s_w"),
        ),
        formulas=(
            "s_w = (T_k − D)/2",
            "K_p = 82.8·(H/D)·(s_w/D)^−0.38·(p/D)^−0.35·(b/D)^0.20·z^0.78",
            "P = K_p·μ·N²·D³, T = P/(2·π·N)",
            "t_m = 896000·K_p^−1.69/N, n_t = N·t_m",
            "Re = ρ·N·D²/μ",
        ),
        assumptions=(("Laminar flow and a Newtonian liquid; the ribbon is fully covered."),),
        limitations=(
            ("The constant power number times Reynolds number holds only in laminar flow; check the Reynolds number."),
            ("Shear-thinning liquids take less power; use the viscosity at the shear rate near the wall."),
            ("The source does not name the degree of uniformity behind the mixing time."),
        ),
        sources=(BLENDING,),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5005",
        ),
        formula=_formula,
    )
)
