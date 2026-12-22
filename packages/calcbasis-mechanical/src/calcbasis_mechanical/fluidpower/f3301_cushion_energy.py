"""mechanical/F-3301 — energy, pressure and deceleration of a cylinder cushion."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS, efficiency
from ._oil import positive

CALC_ID = "mechanical/F-3301"
G = 9.81

DANFOSS_CUSHION = Source(
    title="Hydraulic cylinder catalogue BC458059250641: cushion selection",
    publisher="Danfoss",
    license_status="method_cited",
    section="Pages 34 to 38: energy formulas, cushion efficiency and two worked examples",
    url="https://assets.danfoss.com/documents/latest/283498/BC458059250641en-000101.pdf",
    note="Read for the energy with the share of the weight, the cushion efficiency (0.67 at 0.1 to 0.3 m/s, 0.5 at "
    "0.3 to 0.5 m/s) and the worked examples of 828 J and 545 J. The curves of the catalogue are not reproduced.",
)


def _formula(v, ctx):
    m, speed, s = v["mass"], v["speed"], v["cushion_length"] / 1000.0
    kinetic = 0.5 * m * speed**2
    weight = m * G * s * math.sin(math.radians(v["inclination"]))
    drive = v["driving_force"] * 1000.0 * s
    total = kinetic + weight + drive
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the weight stops the load before the end of the cushion ({total:.4g} J left), so the cushion "
            "has nothing to absorb. No result is returned.",
            hint="The inclination is positive when the load moves downwards, negative when it moves upwards.",
        )
    out = {
        "energy": total,
        "catalogue_energy": total / v["cushion_efficiency"],
        "kinetic_energy": kinetic,
        "weight_energy": weight,
        "drive_energy": drive,
        "mean_force": total / s / 1000.0,
        "deceleration": speed**2 / (2.0 * s),
        "cushion_time": 2.0 * s / speed,
    }
    if v["cushion_area"] is not None:
        out["mean_pressure"] = total / s / v["cushion_area"] / 10.0
        limit = v["allowable_pressure"]
        if limit is not None and out["mean_pressure"] > limit:
            ctx.warn(
                "cushion_pressure_high",
                f"The mean cushion pressure is {out['mean_pressure']:.4g} bar, above the allowable {limit:.4g} bar, "
                "and the peak is higher still. Use a longer cushion, a lower speed or an outside shock absorber.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic cylinder cushioning energy and pressure",
        version="1.0.0",
        summary=(
            "Energy the end cushion of a hydraulic cylinder has to absorb: motion, weight on a slope and the driving "
            "force over the cushion length. Returns the energy to compare with the catalogue, the mean cushion "
            "pressure, the deceleration and the time."
        ),
        keywords=(
            "cylinder cushion",
            "cushioning",
            "end of stroke",
            "kinetic energy",
            "deceleration",
            "cushion pressure",
            "cushion length",
            "stopping a load",
            "液压缸缓冲",
            "缓冲压力",
            "缓冲能量",
            "行程终点",
            "缓冲长度",
            "减速",
        ),
        inputs=(
            positive("mass", "Mass that is stopped, with the piston and rod if they matter.", "kg", "m"),
            positive(
                "speed",
                "Speed when the cushion begins.",
                "m/s",
                "v",
                soft_max=0.5,
                range_reason="the cushion data of the catalogue end at 0.5 m/s",
            ),
            positive("cushion_length", "Effective cushion length.", "mm", "s"),
            Param(
                "inclination",
                "Slope of the movement against the horizontal: positive when the load moves downwards into the "
                "cushion, negative when it moves upwards.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level movement",
                hard_min=-90.0,
                hard_max=90.0,
            ),
            Param(
                "driving_force",
                "Force that keeps pushing during the cushioning: pressure times area, less friction.",
                unit="kN",
                symbol="F_d",
                required=False,
                default=0.0,
                default_reason="the catalogue takes the driving pressure into its curves, not into the energy",
                hard_min=0.0,
            ),
            efficiency(
                "cushion_efficiency",
                "Cushion efficiency of the catalogue: Danfoss takes 0.67 at 0.1 to 0.3 m/s and 0.5 at 0.3 to 0.5 m/s.",
                "C_eff",
                required=False,
                default=1.0,
                default_reason="an ideal cushion; the energy to compare is then the energy itself",
            ),
            positive(
                "cushion_area",
                "Area on which the cushion pressure acts, for the mean pressure.",
                "cm**2",
                "A_c",
                required=False,
            ),
            positive("allowable_pressure", "Highest pressure allowed in the cushion.", "bar", "p_all", required=False),
        ),
        outputs=(
            Output("energy", "Energy the cushion absorbs.", "J", "E"),
            Output("catalogue_energy", "Energy to compare with the catalogue of the cylinder.", "J", "E_c"),
            Output("mean_pressure", "Mean pressure in the cushion (with the area).", "bar", "p_m"),
            Output("mean_force", "Mean braking force.", "kN", "F_m"),
            Output("deceleration", "Mean deceleration.", "m/s**2", "a"),
            Output("cushion_time", "Time from the start of the cushion to standstill.", "s", "t"),
            Output("kinetic_energy", "Energy of the motion.", "J", "E_k", intermediate=True),
            Output("weight_energy", "Work of the weight, negative when moving upwards.", "J", "E_g", intermediate=True),
            Output("drive_energy", "Work of the driving force.", "J", "E_d", intermediate=True),
        ),
        formulas=(
            "E_k = m·v²/2",
            "E_g = m·g·s·sin α",
            "E_d = F_d·s",
            "E = E_k + E_g + E_d, E_c = E/C_eff",
            "F_m = E/s, p_m = F_m/A_c",
            "a = v²/(2·s), t = 2·s/v",
        ),
        assumptions=(
            "The load stops at the end of the cushion with an even deceleration.",
            "g = 9.81 m/s².",
        ),
        limitations=(
            "The peak pressure of a real cushion is above the mean; only the maker's data or a test give it.",
            "The pressure on the driving side adds to the load of the cushion: give it as driving_force, or read it in "
            "the catalogue curves, not both.",
        ),
        sources=(DANFOSS_CUSHION, MECHANICS),
        related=("mechanical/F-3009", "mechanical/F-3003", "mechanical/F-3001"),
        formula=_formula,
    )
)
