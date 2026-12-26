"""mechanical/N-2104 — cooling load of persons, light and machines."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_LOADS, NPTEL_LOADS, missing

CALC_ID = "mechanical/N-2104"


LATENT = 2501.0  # kJ/kg


def _formula(v, ctx):
    crowd, machines = v["persons"] * v["group_factor"], v["machines"] or ()
    if v["persons"] > 0.0 and (v["person_sensible"] is None or v["person_latent"] is None):
        raise missing(CALC_ID, "the persons need their heat.", "Give person_sensible and person_latent.")
    people = v["person_factor"] * crowd * (v["person_sensible"] or 0.0)
    light = v["lighting_factor"] * v["lighting_correction"] * v["lighting"]
    machine = sum(m["load_factor"] * m["correction"] * m["power"] for m in machines)
    latent = crowd * (v["person_latent"] or 0.0) + sum(m["latent"] for m in machines)
    latent += LATENT * v["other_moisture"] / 3.6
    sensible = people + light + machine
    total = sensible + latent
    out = {
        "sensible": sensible,
        "latent": latent,
        "total": total,
        "person_load": people,
        "lighting_load": light,
        "machine_load": machine,
        "moisture": 3.6 * latent / LATENT,
    }
    if total > 0.0:
        out["sensible_factor"] = sensible / total
    if v["floor_area"] is not None:
        out["load_per_area"] = total / v["floor_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling load and moisture of persons, light and machines",
        version="1.0.0",
        summary=(
            "Sensible and latent cooling load of the persons, the light and the machines in a room at one hour, "
            "with the moisture they give off, after clause 7.2.7 of GB 50736."
        ),
        keywords=(
            "internal heat gain",
            "occupant heat gain",
            "lighting heat gain",
            "equipment heat gain",
            "latent load persons",
            "moisture gain of a room",
            "人体散热",
            "照明散热",
            "设备散热",
            "散湿量",
            "群集系数",
            "室内冷负荷",
        ),
        inputs=(
            Param(
                "persons", "Number of persons.", symbol="n_p", hard_min=0.0, default=0.0, default_reason="nobody there"
            ),
            Param(
                "person_sensible",
                "Sensible heat of one person (adult man) for the work and temperature of the room.",
                unit="W",
                symbol="q_s",
                hard_min=0.0,
                required=False,
            ),
            Param("person_latent", "Latent heat of one person.", unit="W", symbol="q_l", hard_min=0.0, required=False),
            Param(
                "group_factor",
                "Factor for women (0.85) and children (0.75) among the persons.",
                symbol="φ",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="adult men",
            ),
            Param(
                "person_factor",
                "Cooling load factor of the persons at this hour.",
                symbol="C_p",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="1 when it is on all day or for crowded halls",
            ),
            Param(
                "lighting",
                "Installed power of the lamps.",
                unit="W",
                symbol="P_l",
                hard_min=0.0,
                default=0.0,
                default_reason="no light",
            ),
            Param(
                "lighting_correction",
                "Factor for lamps on at the same time, ballasts and heat that leaves with the exhaust air.",
                symbol="C_zm",
                hard_min=0.0,
                hard_max=1.5,
                default=1.0,
                default_reason="all heat enters the room",
            ),
            Param(
                "lighting_factor",
                "Cooling load factor of the light at this hour.",
                symbol="C_l",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="1 when it is on all day or for crowded halls",
            ),
            Param(
                "machines",
                "Machines and appliances.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param("power", "Heat or rated power.", unit="W", symbol="P_m", hard_min=0.0),
                    Param(
                        "correction",
                        "Factor for load, use at the same time, and heat caught by a hood.",
                        symbol="C_sb",
                        hard_min=0.0,
                        hard_max=2.0,
                    ),
                    Param(
                        "load_factor",
                        "Cooling load factor at this hour, 1 when on all day.",
                        symbol="C_m",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param("latent", "Latent heat.", unit="W", symbol="q_m", hard_min=0.0),
                ),
            ),
            Param(
                "other_moisture",
                "Other water vapour, such as from wet floors or water surfaces.",
                unit="kg/h",
                symbol="G_o",
                hard_min=0.0,
                default=0.0,
                default_reason="no wet surfaces",
            ),
            Param(
                "floor_area",
                "Floor area, for the load per area.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("sensible", "Sensible cooling load.", "W", "Q_s"),
            Output("latent", "Latent cooling load.", "W", "Q_l"),
            Output("total", "Both together.", "W", "Q_c"),
            Output("person_load", "Sensible load of the persons.", "W", "Q_p"),
            Output("lighting_load", "Load of the light.", "W", "Q_z"),
            Output("machine_load", "Sensible load of the machines.", "W", "Q_m"),
            Output("moisture", "Water vapour given off.", "kg/h", "G_w"),
            Output("sensible_factor", "Share of the sensible load.", "1", "x_s"),
            Output("load_per_area", "Total per floor area.", "W/m**2", "q_f"),
        ),
        formulas=(
            "Q_p = C_p·φ·n_p·q_s",
            "Q_z = C_l·C_zm·P_l",
            "Q_m = Σ C_m·C_sb·P_m",
            "Q_s = Q_p + Q_z + Q_m",
            "Q_l = φ·n_p·q_l + Σ q_m + r·G_o/3.6",
            "G_w = 3.6·Q_l/r, r = 2501 kJ/kg",
            "Q_c = Q_s + Q_l, x_s = Q_s/Q_c, q_f = Q_c/A_f",
        ),
        assumptions=("Latent heat is a load at once; only sensible heat is stored in walls and furniture.",),
        limitations=(
            "Take the heat of a person from the table of your code for the work and the temperature of the room.",
            "For the cooling load factors of the code see its annex H; they are not included.",
            "Machines with the motor outside the room give off less heat.",
        ),
        sources=(
            GB_50736_LOADS,
            NPTEL_LOADS,
        ),
        related=(
            "mechanical/N-2101",
            "mechanical/N-2109",
            "mechanical/N-5001",
        ),
        formula=_formula,
    )
)
