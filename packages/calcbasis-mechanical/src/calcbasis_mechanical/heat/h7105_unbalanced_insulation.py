"""mechanical/H-7105 — different insulation for each orientation to GB 50176."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB55016, coefficient, fraction, gb50176, scope_error, temperature

CALC_ID = "mechanical/H-7105"


GB_ORIENTATION = gb50176(
    "Section C.4, clauses 3.3.1 and 4.2.15, table B.4.1-2",
    "Read for the relation between the coefficients of the walls, the mean sol-air temperature and the surface "
    "coefficient in winter.",
)


def _formula(v, ctx):
    room, rise = v["indoor_temperature"], v["absorptance"] / v["outer_coefficient"]
    sol = {
        "south": v["outdoor_temperature"] + rise * v["south_irradiance"],
        "north": v["outdoor_temperature"] + rise * v["north_irradiance"],
        "east_west": v["outdoor_temperature"] + rise * (v["east_irradiance"] + v["west_irradiance"]) / 2.0,
    }
    if max(sol.values()) >= room:
        raise scope_error(
            CALC_ID, "a wall gains heat over the season instead of losing it.", "Check temperatures and irradiance."
        )
    flux = v["transmittance"] * (room - sol[v["given_wall"]])
    k = {name: flux / (room - t) for name, t in sol.items()}
    if k["north"] > k["south"] or k["east_west"] > k["south"]:
        ctx.warn("south_not_sunniest", "The code expects the south wall to gain the most sun: check the irradiance.")
    if v["largest_transmittance"] is not None and max(k.values()) > v["largest_transmittance"] * (1.0 + 1e-9):
        ctx.warn("limit_exceeded", "A wall has a larger K than allowed: start from a lower one.")
    return {
        "south_transmittance": k["south"],
        "north_transmittance": k["north"],
        "east_west_transmittance": k["east_west"],
        "north_factor": k["south"] / k["north"],
        "east_west_factor": k["south"] / k["east_west"],
        "heat_loss": flux,
        "south_sol_air": sol["south"],
        "north_sol_air": sol["north"],
        "east_west_sol_air": sol["east_west"],
        "north_added_resistance": 1.0 / k["north"] - 1.0 / k["south"],
        "east_west_added_resistance": 1.0 / k["east_west"] - 1.0 / k["south"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Different insulation of south, north, east and west walls (GB 50176 non-balanced insulation)",
        version="1.0.0",
        summary=(
            "Heat transfer coefficients of the north and the east and west walls that lose as much heat per area "
            "as the south wall in a sunny heating season, and the insulation this takes."
        ),
        keywords=(
            "non-balanced insulation",
            "insulation by orientation",
            "south wall insulation",
            "solar gain heating season wall",
            "GB 50176 C.4",
            "insulation of north wall",
            "非平衡保温",
            "不同朝向保温",
            "南向外墙传热系数",
            "非平衡传热系数",
            "北向保温加厚",
            "辐射温差比",
        ),
        inputs=(
            Param(
                "given_wall",
                "Wall whose heat transfer coefficient is given.",
                kind="choice",
                choices=("south", "north", "east_west"),
                default="south",
                default_reason="the south wall as a start",
            ),
            coefficient("transmittance", "Heat transfer coefficient K of the given wall.", "K_x"),
            temperature(
                "indoor_temperature",
                "Indoor design temperature in winter.",
                "t_i",
                default=18.0,
                default_reason="GB 50176-2016 clause 3.3.1: heated rooms",
            ),
            temperature("outdoor_temperature", "Mean outdoor temperature of the heating season, table A.0.1.", "t_e"),
            Param(
                "south_irradiance",
                "Mean solar irradiance on the south wall over the heating season.",
                unit="W/m**2",
                symbol="I_s",
                hard_min=0.0,
                hard_max=600.0,
            ),
            Param(
                "north_irradiance",
                "Mean solar irradiance on the north wall over the heating season.",
                unit="W/m**2",
                symbol="I_n",
                hard_min=0.0,
                hard_max=600.0,
            ),
            Param(
                "east_irradiance",
                "Mean solar irradiance on the east wall over the heating season.",
                unit="W/m**2",
                symbol="I_e",
                hard_min=0.0,
                hard_max=600.0,
            ),
            Param(
                "west_irradiance",
                "Mean solar irradiance on the west wall over the heating season.",
                unit="W/m**2",
                symbol="I_w",
                hard_min=0.0,
                hard_max=600.0,
            ),
            fraction("absorptance", "Solar absorptance of the walls, table B.5.", "ρ_s"),
            coefficient(
                "outer_coefficient",
                "Surface coefficient outside in winter.",
                "α_e",
                default=23.0,
                default_reason="GB 50176-2016 table B.4.1-2: outer walls and roofs in winter",
            ),
            coefficient(
                "largest_transmittance",
                "Largest K that the code allows for any of the walls, to compare.",
                "K_max",
                required=False,
            ),
        ),
        outputs=(
            Output("south_transmittance", "Coefficient K of the south wall.", "W/(m**2*K)", "K_s"),
            Output("north_transmittance", "Coefficient K of the north wall.", "W/(m**2*K)", "K_n"),
            Output("east_west_transmittance", "Coefficient K of the east and west walls.", "W/(m**2*K)", "K_ew"),
            Output("north_factor", "South over north.", "1", "x"),
            Output("east_west_factor", "South over east and west.", "1", "y"),
            Output("heat_loss", "Heat loss per area, the same for all walls.", "W/m**2", "q"),
            Output("south_sol_air", "Mean sol-air temperature south.", "degC", "t_ses"),
            Output("north_sol_air", "Mean sol-air temperature north.", "degC", "t_sen"),
            Output("east_west_sol_air", "Mean sol-air temperature east and west.", "degC", "t_sew"),
            Output(
                "north_added_resistance", "Resistance the north wall needs beyond the south wall.", "m**2*K/W", "ΔR_n"
            ),
            Output(
                "east_west_added_resistance",
                "Resistance the east and west walls need beyond the south wall.",
                "m**2*K/W",
                "ΔR_ew",
            ),
        ),
        formulas=(
            "t_se = t_e + ρ_s·I/α_e (C.4.2), t_sew = t_e + ρ_s·(I_e + I_w)/(2·α_e) (C.4.1-4)",
            "x = (t_i − t_sen)/(t_i − t_ses) (C.4.1-2)",
            "y = (t_i − t_sew)/(t_i − t_ses) (C.4.1-3)",
            "K_s = x·K_n = y·K_ew (C.4.1-1)",
            "q = K_s·(t_i − t_ses)",
            "ΔR_n = 1/K_n − 1/K_s, ΔR_ew = 1/K_ew − 1/K_s",
        ),
        assumptions=("All walls have the same finish; the means are taken over the whole heating season.",),
        limitations=(
            (
                "The code allows this method where the south gains much sun: in the south a ratio of solar radiation "
                "to temperature difference of 4 W/(m²·K) or more and at least 60 W/m² in January."
            ),
            (
                "The coefficients must still meet the limits of clauses 4.2.7 and 4.2.11 of the code, now in GB "
                "55016-2021, and of the energy codes."
            ),
            "A roof is treated the same way with the irradiance on a level surface; windows are not included.",
        ),
        sources=(
            GB_ORIENTATION,
            GB55016,
        ),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7006",
            "mechanical/H-7101",
            "mechanical/H-7102",
        ),
        formula=_formula,
    )
)
