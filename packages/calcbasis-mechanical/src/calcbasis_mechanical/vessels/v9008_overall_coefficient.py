"""mechanical/V-9008 — overall heat transfer coefficient of a plain tube with films, fouling and wall."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9008"

RESISTANCES = Source(
    title="Thermal resistances in series across a tube wall (standard heat transfer theory)",
    license_status="public_domain",
    note="1/U_o = 1/h_o + R_fo + d_o·ln(d_o/d_i)/(2·k) + (d_o/d_i)·(R_fi + 1/h_i): the outside film, the "
    "outside fouling, conduction through the cylindrical wall and the inside fouling and film referred to "
    "the outside surface by the ratio of the areas. In every heat transfer text (e.g. Incropera and DeWitt, "
    "chapter 11; Kern, Process Heat Transfer) and the form used by the TEMA standards, which were not read. "
    "Own derivation from the definition of the resistances.",
)


def _coefficient(name: str, side: str, symbol: str) -> Param:
    return Param(
        name,
        f"Film heat transfer coefficient on the {side} of the tube. No default.",
        unit="W/(m**2*K)",
        symbol=symbol,
        hard_min=0.0,
        hard_min_exclusive=True,
        soft_min=5.0,
        soft_max=100000.0,
        range_reason="gases in natural convection give about 5, condensing steam up to about 20 000 W/(m²·K); "
        "check the unit.",
    )


def _fouling(name: str, side: str, symbol: str) -> Param:
    return Param(
        name,
        f"Fouling resistance on the {side} surface, referred to that surface; 0 for a clean tube. No default.",
        unit="m**2*K/W",
        symbol=symbol,
        hard_min=0.0,
        soft_max=0.002,
        range_reason="design fouling resistances are mostly between 0.0001 and 0.001 m²·K/W; check the unit.",
    )


def _formula(v, ctx):
    d_o, wall = v["tube_outside_diameter"], v["tube_wall_thickness"]
    d_i = d_o - 2.0 * wall
    if d_i <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall thickness of {wall:g} mm leaves no bore in a tube of {d_o:g} mm.",
            hint="tube_wall_thickness is one wall, not twice the wall.",
        )
    ratio = d_o / d_i
    r_out = 1.0 / v["outside_coefficient"]
    r_in = ratio / v["inside_coefficient"]
    r_wall = (d_o / 1e3) * math.log(ratio) / (2.0 * v["wall_conductivity"])
    r_foul = v["outside_fouling_resistance"] + ratio * v["inside_fouling_resistance"]
    clean = r_out + r_wall + r_in
    total = clean + r_foul
    shares = {"outside film": r_out, "inside film": r_in, "fouling": r_foul, "tube wall": r_wall}
    name, largest = max(shares.items(), key=lambda item: item[1])
    if largest > 0.6 * total:
        ctx.warn(
            "controlling_resistance",
            f"The {name} is {largest / total:.0%} of the total resistance and controls the overall "
            "coefficient: improving the other terms changes little.",
        )
    return {
        "overall_coefficient": 1.0 / total,
        "clean_coefficient": 1.0 / clean,
        "overall_coefficient_inside": ratio / total,
        "total_resistance": total,
        "wall_resistance": r_wall,
        "fouling_resistance_total": r_foul,
        "inside_diameter": d_i,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Overall heat transfer coefficient (films, fouling and tube wall)",
        version="1.0.0",
        summary=(
            "Overall heat transfer coefficient of a plain tube from the film coefficients on both sides, the "
            "fouling resistances and the conduction through the wall, referred to the outside surface: "
            "1/U_o = 1/h_o + R_fo + d_o·ln(d_o/d_i)/(2k) + (d_o/d_i)·(R_fi + 1/h_i). Also the clean "
            "coefficient and the value on the inside surface."
        ),
        keywords=(
            "overall heat transfer coefficient",
            "U value",
            "film coefficient",
            "fouling resistance",
            "tube wall resistance",
            "thermal resistance in series",
            "clean coefficient",
            "总传热系数",
            "传热系数",
            "K值",
            "污垢热阻",
            "膜系数",
            "管壁热阻",
            "对流换热系数",
        ),
        inputs=(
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
                "Thermal conductivity of the tube material (carbon steel about 50, austenitic stainless steel "
                "about 16, copper about 380, titanium about 20 W/(m·K)). No default.",
                unit="W/(m*K)",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _fouling("outside_fouling_resistance", "outside", "R_fo"),
            _fouling("inside_fouling_resistance", "inside", "R_fi"),
        ),
        outputs=(
            Output(
                "overall_coefficient", "Overall coefficient with fouling, on the outside surface.", "W/(m**2*K)", "U_o"
            ),
            Output(
                "clean_coefficient", "Overall coefficient without fouling, on the outside surface.", "W/(m**2*K)", "U_c"
            ),
            Output(
                "overall_coefficient_inside",
                "Overall coefficient with fouling, on the inside surface.",
                "W/(m**2*K)",
                "U_i",
            ),
            Output(
                "total_resistance",
                "Total resistance on the outside surface, 1/U_o.",
                "m**2*K/W",
                "R_t",
                intermediate=True,
            ),
            Output(
                "wall_resistance",
                "Resistance of the tube wall on the outside surface.",
                "m**2*K/W",
                "R_w",
                intermediate=True,
            ),
            Output(
                "fouling_resistance_total",
                "Both fouling resistances on the outside surface.",
                "m**2*K/W",
                "R_f",
                intermediate=True,
            ),
            Output("inside_diameter", "Inside diameter of the tube.", "mm", "d_i", intermediate=True),
        ),
        formulas=(
            "1/U_o = 1/h_o + R_fo + d_o·ln(d_o/d_i)/(2·k) + (d_o/d_i)·(R_fi + 1/h_i)",
            "1/U_c = 1/h_o + d_o·ln(d_o/d_i)/(2·k) + (d_o/d_i)/h_i",
            "U_i = U_o·d_o/d_i, d_i = d_o − 2·s",
        ),
        assumptions=(
            "Plain round tube; the heat flows radially through films, deposits and wall in series.",
            "Each fouling resistance is referred to the surface it lies on, as the usual tables give it.",
            "The film coefficients are mean values over the exchanger.",
        ),
        limitations=(
            "Finned tubes need the fin efficiency and the ratio of finned to bare area, which are not covered.",
            "The film coefficients are inputs: they come from correlations for the flow on each side "
            "(for flow inside a tube see mechanical/P-813).",
            "Fouling resistances are design allowances taken from experience or from the tables of the "
            "exchanger standards; none are given here.",
        ),
        sources=(RESISTANCES,),
        related=("mechanical/V-9011", "mechanical/P-813", "mechanical/V-9002", "mechanical/V-9006"),
        formula=_formula,
    )
)
