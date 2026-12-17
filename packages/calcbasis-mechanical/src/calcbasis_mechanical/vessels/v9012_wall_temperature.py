"""mechanical/V-9012 — tube wall and film temperatures in a heat exchanger."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9008_overall_coefficient import _coefficient, _fouling

CALC_ID = "mechanical/V-9012"

SERIES = Source(
    title="Temperature drop across thermal resistances in series (standard heat transfer theory)",
    license_status="own_derivation",
    note="The same heat flows through the outside film, the outside deposit, the tube wall, the inside "
    "deposit and the inside film, so the temperature drop across each is the heat flux times its resistance, "
    "all referred to the outside surface: q_o = U_o·(T_hot − T_cold), and each surface temperature follows "
    "by subtracting the drops in turn. Own derivation from the definition of the resistances; the same "
    "procedure is described in heat exchanger texts and in the TEMA standards (metal temperatures), which "
    "were not read.",
)


def _formula(v, ctx):
    t_out, t_in = v["outside_fluid_temperature"], v["inside_fluid_temperature"]
    d_o, wall = v["tube_outside_diameter"], v["tube_wall_thickness"]
    d_i = d_o - 2.0 * wall
    if d_i <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall thickness of {wall:g} mm leaves no bore in a tube of {d_o:g} mm.",
            hint="tube_wall_thickness is one wall, not twice the wall.",
        )
    if t_out == t_in:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: both fluids are at {t_out:g} °C, so no heat flows "
            "and every surface is at that temperature. No result is returned.",
            hint="Give the bulk temperatures of the two fluids at the section of interest.",
        )
    ratio = d_o / d_i
    r_film_o = 1.0 / v["outside_coefficient"]
    r_foul_o = v["outside_fouling_resistance"]
    r_wall = (d_o / 1e3) * math.log(ratio) / (2.0 * v["wall_conductivity"])
    r_foul_i = ratio * v["inside_fouling_resistance"]
    r_film_i = ratio / v["inside_coefficient"]
    total = r_film_o + r_foul_o + r_wall + r_foul_i + r_film_i
    flux = (t_out - t_in) / total  # W/m² of outside surface, positive from outside to inside
    deposit_o = t_out - flux * r_film_o
    metal_o = deposit_o - flux * r_foul_o
    metal_i = metal_o - flux * r_wall
    deposit_i = metal_i - flux * r_foul_i
    return {
        "outside_wall_temperature": metal_o,
        "inside_wall_temperature": metal_i,
        "mean_wall_temperature": 0.5 * (metal_o + metal_i),
        "outside_film_temperature": 0.5 * (t_out + deposit_o),
        "inside_film_temperature": 0.5 * (t_in + deposit_i),
        "heat_flux": flux,
        "outside_deposit_temperature": deposit_o,
        "inside_deposit_temperature": deposit_i,
        "overall_coefficient": 1.0 / total,
    }


def _bulk(name: str, side: str, symbol: str) -> Param:
    return Param(
        name,
        f"Bulk temperature of the fluid {side} the tube at the section considered.",
        unit="degC",
        symbol=symbol,
        hard_min=-273.15,
        hard_max=2000.0,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Tube wall and film temperatures",
        version="1.0.0",
        summary=(
            "Temperatures of the outside and inside surfaces of a heat exchanger tube, the mean metal "
            "temperature and the film temperatures on both sides, from the bulk temperatures of the two "
            "fluids, the film coefficients, the fouling resistances and the tube wall."
        ),
        keywords=(
            "tube wall temperature",
            "metal temperature",
            "film temperature",
            "skin temperature",
            "surface temperature",
            "heat flux",
            "壁温",
            "管壁温度",
            "膜温",
            "金属温度",
            "热流密度",
        ),
        inputs=(
            _bulk("outside_fluid_temperature", "outside", "T_o"),
            _bulk("inside_fluid_temperature", "inside", "T_i"),
            _coefficient("outside_coefficient", "outside (shell side)", "h_o"),
            _coefficient("inside_coefficient", "inside (tube side)", "h_i"),
            Param(
                "tube_outside_diameter",
                "Outside diameter of the tube.",
                unit="mm",
                symbol="d_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_wall_thickness",
                "Wall thickness of the tube.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_conductivity",
                "Thermal conductivity of the tube material. No default.",
                unit="W/(m*K)",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _fouling("outside_fouling_resistance", "outside", "R_fo"),
            _fouling("inside_fouling_resistance", "inside", "R_fi"),
        ),
        outputs=(
            Output("outside_wall_temperature", "Temperature of the outside metal surface.", "degC", "T_wo"),
            Output("inside_wall_temperature", "Temperature of the inside metal surface.", "degC", "T_wi"),
            Output("mean_wall_temperature", "Mean of the two metal surface temperatures.", "degC", "T_wm"),
            Output(
                "outside_film_temperature",
                "Mean of the outside bulk temperature and the surface the outside fluid touches.",
                "degC",
                "T_fo",
            ),
            Output(
                "inside_film_temperature",
                "Mean of the inside bulk temperature and the surface the inside fluid touches.",
                "degC",
                "T_fi",
            ),
            Output(
                "heat_flux",
                "Heat flux on the outside surface, positive from the outside fluid to the inside fluid.",
                "W/m**2",
                "q_o",
            ),
            Output(
                "outside_deposit_temperature",
                "Temperature of the surface the outside fluid touches (the deposit when fouled).",
                "degC",
                "T_so",
                intermediate=True,
            ),
            Output(
                "inside_deposit_temperature",
                "Temperature of the surface the inside fluid touches (the deposit when fouled).",
                "degC",
                "T_si",
                intermediate=True,
            ),
            Output(
                "overall_coefficient",
                "Overall coefficient on the outside surface.",
                "W/(m**2*K)",
                "U_o",
                intermediate=True,
            ),
        ),
        formulas=(
            "q_o = U_o·(T_o − T_i), 1/U_o = 1/h_o + R_fo + d_o·ln(d_o/d_i)/(2·k) + (d_o/d_i)·(R_fi + 1/h_i)",
            "T_so = T_o − q_o/h_o, T_wo = T_so − q_o·R_fo",
            "T_wi = T_wo − q_o·d_o·ln(d_o/d_i)/(2·k), T_si = T_wi − q_o·(d_o/d_i)·R_fi",
            "T_fo = (T_o + T_so)/2, T_fi = (T_i + T_si)/2, T_wm = (T_wo + T_wi)/2",
        ),
        assumptions=(
            "Steady state at one section of the exchanger; plain round tube, radial heat flow.",
            "The film coefficients are those at this section.",
        ),
        limitations=(
            "The temperatures change along the exchanger: for the mean metal temperature used in the "
            "mechanical design, evaluate the sections that matter or use mean fluid temperatures.",
            "The clean condition (no fouling) and the fouled condition give different wall temperatures; "
            "run both when the wall temperature matters, e.g. for boiling, coking, freezing or corrosion.",
            "Finned tubes are not covered.",
        ),
        sources=(SERIES,),
        related=("mechanical/V-9008", "mechanical/P-813", "mechanical/V-9011"),
        formula=_formula,
    )
)
