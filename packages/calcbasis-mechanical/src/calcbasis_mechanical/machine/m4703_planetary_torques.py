"""mechanical/M-4703 — torques and tooth forces in a planetary gear set."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive, whole
from ._gear import PRESSURE
from ._gear_train import PLANET, RING, SUN, planet_set

CALC_ID = "mechanical/M-4703"

STATICS = Source(
    title="Equilibrium of a planetary gear set",
    license_status="own_derivation",
    note="The planet turns freely on its pin, so the circumferential forces of its two meshes are equal and the pin carries both. "
    "Without friction the torques of sun, ring gear and carrier are therefore as z_s : z_r : −(z_s + z_r), and they add up "
    "to zero.",
)


def _torque(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="N*m", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


def _formula(v, ctx):
    s = planet_set(CALC_ID, v)
    count = whole(CALC_ID, v["planets"], "the number of planets", 1)
    given = exactly_one(CALC_ID, v, "sun_torque", "ring_torque", "carrier_torque")
    share = {"sun_torque": s.sun, "ring_torque": s.ring, "carrier_torque": s.sun + s.ring}
    unit = v[given] / share[given]
    m = v["module"]
    force = 2000.0 * unit / (m * count) * v["load_sharing_factor"]
    a = m * (s.sun + s.planet_sun) / 2.0
    result = {
        "sun_torque_result": unit * s.sun,
        "ring_torque_result": unit * s.ring,
        "carrier_torque_result": unit * (s.sun + s.ring),
        "tangential_force": force,
        "radial_force": force * math.tan(math.radians(v["pressure_angle"])),
        "normal_force": force / math.cos(math.radians(v["pressure_angle"])),
        "centre_distance": a,
    }
    pin = 2.0 * force
    if v["planet_mass"] is not None:
        omega = math.pi * v["carrier_speed"] / 30.0
        result["centrifugal_force"] = v["planet_mass"] * omega**2 * a / 1000.0
        pin = math.hypot(pin, result["centrifugal_force"])
    result["pin_force"] = pin
    if s.ring != s.sun + 2 * s.planet_sun:
        ctx.warn(
            "needs_profile_shift",
            f"z_r = {s.ring} is not z_s + 2·z_p = {s.sun + 2 * s.planet_sun:g}. The torques hold, but the working pressure angles "
            "of the two meshes differ, so radial and normal forces are only close.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Torques and tooth forces of a planetary gear set",
        version="1.0.0",
        summary=(
            "Torques on sun, ring gear and carrier from any one of them, the tooth forces at each planet with uneven load sharing, "
            "and the force on the planet pin with the centrifugal force."
        ),
        keywords=(
            "planetary gear torque",
            "ring gear torque reaction",
            "carrier torque",
            "planet pin load",
            "planet bearing force",
            "load sharing factor",
            "行星架扭矩",
            "行星齿轮受力",
            "行星轮轴受力",
            "均载系数",
            "齿圈反力矩",
        ),
        inputs=(
            SUN,
            RING,
            PLANET,
            positive("planets", "Number of planets.", None, "N", hard_max=50.0),
            positive("module", "Module of the spur gears.", "mm", "m"),
            PRESSURE,
            _torque("sun_torque", "Torque on the sun. Give one of the three torques.", "T_s"),
            _torque("ring_torque", "Torque on the ring gear.", "T_r"),
            _torque("carrier_torque", "Torque on the carrier.", "T_c"),
            Param(
                "load_sharing_factor",
                "Load on the most loaded planet over the mean load.",
                unit="1",
                symbol="K_γ",
                default=1.0,
                default_reason="load shared evenly, as three planets with a floating member do",
                hard_min=1.0,
                hard_max=10.0,
            ),
            positive(
                "planet_mass",
                "Mass of one planet with its bearing, for the centrifugal force.",
                "kg",
                "m_p",
                required=False,
            ),
            Param(
                "carrier_speed",
                "Speed of the carrier, for the centrifugal force.",
                unit="rpm",
                symbol="n_c",
                default=0.0,
                default_reason="centrifugal force left out",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "carrier_torque_result", "Torque on the carrier, against the direction of the other two.", "N*m", "T_c"
            ),
            Output("sun_torque_result", "Torque on the sun.", "N*m", "T_s"),
            Output("ring_torque_result", "Torque on the ring gear, in the direction of the sun torque.", "N*m", "T_r"),
            Output("tangential_force", "Circumferential force at each mesh of the most loaded planet.", "N", "F_t"),
            Output("radial_force", "Radial force at each mesh; the two cancel in the planet.", "N", "F_rad"),
            Output("normal_force", "Force normal to the flank.", "N", "F_n"),
            Output("pin_force", "Force on the pin of the most loaded planet.", "N", "F_p"),
            Output("centrifugal_force", "Centrifugal force of one planet.", "N", "F_c"),
            Output("centre_distance", "Centre distance of sun and planet without profile shift.", "mm", "a"),
        ),
        formulas=(
            "T_s/z_s = T_r/z_r = T_c/(z_s + z_r)",
            "F_t = K_γ·2·T_s/(N·m·z_s)",
            "F_rad = F_t·tan α_n, F_n = F_t/cos α_n",
            "F_c = m_p·(2·π·n_c/60)²·a",
            "F_p = √((2·F_t)² + F_c²)",
        ),
        assumptions=(
            "Spur gears with plain planets that mesh with sun and ring gear on their reference circles.",
            "Torques are the outer torques on the members and are free of friction losses.",
        ),
        limitations=(
            "Losses shift the torques by a few percent; mechanical/M-4704 gives them.",
            "Helical planets also get a tilting moment from their axial forces, which is not covered.",
        ),
        sources=(STATICS,),
        related=("mechanical/M-4701", "mechanical/M-4704", "mechanical/M-4201", "mechanical/M-3101"),
        formula=_formula,
    )
)
