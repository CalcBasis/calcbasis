"""mechanical/N-5103 — air side of a finned tube coil."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..piping.p801_bare_pipe_heat_loss import AIR_PROPERTIES, air_properties
from ._common import NPTEL_CONDENSER_COIL, missing, scope_error

CALC_ID = "mechanical/N-5103"


RICH = ((315.0, 7.15), (394.0, 8.5), (472.0, 9.63), (531.0, 11.0))  # fins per m, Pa per row at 1 m/s
GRIMSON = (
    (4.0, 0.989, 0.33),
    (40.0, 0.911, 0.385),
    (4000.0, 0.683, 0.466),
    (40000.0, 0.193, 0.618),
    (400000.0, 0.0266, 0.805),
)


def _rich(fins: float) -> float:
    """Pressure drop factor of Rich at this fin density, interpolated between the four fits of table 22.2."""
    for (x1, y1), (x2, y2) in zip(RICH, RICH[1:], strict=False):
        if fins <= x2 or x2 == RICH[-1][0]:
            return y1 + (y2 - y1) * (fins - x1) / (x2 - x1)
    return RICH[-1][1]


def _grimson(re: float) -> tuple[float, float]:
    for top, c, n in GRIMSON:
        if re <= top:
            return c, n
    return GRIMSON[-1][1], GRIMSON[-1][2]


def _formula(v, ctx):
    b, c, do = v["tube_spacing"], v["row_spacing"], v["outer_diameter"]
    face, rows = v["face_velocity"], v["rows"]
    if do >= b:
        raise scope_error(CALC_ID, "the tubes touch each other.", "outer_diameter must be below tube_spacing.")
    air = air_properties(v["air_temperature"] + 273.15, 1000.0 * v["air_pressure"])
    out = {"reynolds": 0.0}
    if v["arrangement"] == "finned":
        fin, thick = v["fin_spacing"], v["fin_thickness"]
        if fin is None or thick is None:
            raise missing(
                CALC_ID, "the fins are not described.", "Give fin_spacing and fin_thickness, or choose a tube bank."
            )
        if thick >= fin:
            raise scope_error(CALC_ID, "the fins touch each other.", "fin_thickness must be below fin_spacing.")
        bare = math.pi * do * (fin - thick) / (fin * b)
        fins = (2.0 / fin) * (c - math.pi * do**2 / (4.0 * b))
        if fins <= 0.0:
            raise scope_error(CALC_ID, "the tubes take up the whole fin.", "Raise row_spacing or tube_spacing.")
        flow = ((fin - thick) / fin) * (1.0 - do / b)
        total = bare + fins
        hydraulic = 4.0 * c * flow / total  # mm
        speed = face / flow
        re = air["rho"] * speed * hydraulic / 1000.0 / air["mu"]
        nu = 0.117 * re**0.65 * air["pr"] ** (1.0 / 3.0)
        out.update(
            {
                "bare_area": bare,
                "fin_area": fins,
                "outside_area": total,
                "flow_area": flow,
                "hydraulic_diameter": hydraulic,
                "velocity": speed,
                "reynolds": re,
                "nusselt": nu,
                "coefficient": nu * air["k"] / (hydraulic / 1000.0),
                "pressure_drop": rows * _rich(1000.0 / fin) * face**1.56,
            }
        )
        if not 315.0 <= 1000.0 / fin <= 531.0:
            ctx.warn("fin_density", "The pressure drop is extrapolated outside the 315 to 531 fins per m of Rich.")
    else:
        speed = face * b / (b - do)
        re = air["rho"] * speed * do / 1000.0 / air["mu"]
        cg, n = _grimson(re)
        nu = cg * re**n * air["pr"] ** (1.0 / 3.0)
        ratio_b, ratio_c = b / do, c / do
        if v["arrangement"] == "inline":
            friction = re**-0.15 * (0.176 + 0.32 * ratio_c / ((ratio_b - 1.0) ** 0.43 + 1.13 / ratio_c))
        else:
            friction = re**-0.16 * (1.0 + 0.47 / (ratio_b - 1.0) ** 1.08)
        out.update(
            {
                "outside_area": math.pi * do / b,
                "bare_area": math.pi * do / b,
                "flow_area": 1.0 - do / b,
                "velocity": speed,
                "reynolds": re,
                "nusselt": nu,
                "coefficient": nu * air["k"] / (do / 1000.0),
                "pressure_drop": friction * rows * air["rho"] * speed**2 / 2.0,
            }
        )
        if re > 400000.0:
            ctx.warn("reynolds_high", "The constants of Grimson end at a Reynolds number of 400 000.")
    out["simple_coefficient"] = 38.0 * face**0.5
    if v["inner_diameter"] is not None:
        if v["inner_diameter"] >= do:
            raise scope_error(CALC_ID, "the tube has no wall.", "inner_diameter must be below outer_diameter.")
        out["inside_area"] = math.pi * v["inner_diameter"] / b
    if v["face_area"] is not None:
        out["total_area"] = out["outside_area"] * rows * v["face_area"]
        out["air_flow"] = 3600.0 * face * v["face_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Finned tube coil: air side areas, heat transfer coefficient and air resistance",
        version="1.0.0",
        summary=(
            "Areas, hydraulic diameter, air side heat transfer coefficient and pressure drop of a plate fin and "
            "tube coil per square metre of face area and per row, or of a bare tube bank with the correlation of "
            "Grimson."
        ),
        keywords=(
            "finned tube coil air side",
            "fin and tube heat transfer coefficient",
            "coil air pressure drop",
            "hydraulic diameter of a coil",
            "tube bank crossflow",
            "Grimson correlation",
            "face velocity coil",
            "翅片管空气侧",
            "表冷器传热系数",
            "盘管空气阻力",
            "当量直径",
            "管束横掠",
            "迎面风速",
        ),
        inputs=(
            Param(
                "arrangement",
                "finned: plate fins over the tubes, with the areas of the lecture. inline or staggered: a bare tube bank with the correlation of Grimson and the friction factor of Pierson and Huge.",
                kind="choice",
                choices=("finned", "inline", "staggered"),
                default="finned",
                default_reason="a finned coil",
            ),
            Param(
                "face_velocity",
                "Air velocity over the face of the coil.",
                unit="m/s",
                symbol="V_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=12.0,
            ),
            Param(
                "tube_spacing",
                "Spacing of the tubes in a row, across the air.",
                unit="mm",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "row_spacing",
                "Spacing of the rows, along the air.",
                unit="mm",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_diameter",
                "Outer diameter of the tubes.",
                unit="mm",
                symbol="d_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_diameter",
                "Inner diameter of the tubes, for the area inside.",
                unit="mm",
                symbol="d_i",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "fin_spacing",
                "Spacing of the fins, centre to centre.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                required=False,
            ),
            Param(
                "fin_thickness",
                "Thickness of the fins.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                required=False,
            ),
            Param("rows", "Number of rows along the air.", symbol="N", hard_min=1.0, hard_max=60.0, whole=True),
            Param(
                "air_temperature",
                "Temperature of the air, for its properties.",
                unit="degC",
                symbol="t_a",
                hard_min=-40.0,
                hard_max=120.0,
                default=20.0,
                default_reason="usual air of a coil",
            ),
            Param(
                "air_pressure",
                "Pressure of the air.",
                unit="kPa",
                symbol="p_a",
                hard_min=30.0,
                hard_max=120.0,
                default=101.325,
                default_reason="standard atmosphere at sea level",
            ),
            Param(
                "face_area",
                "Face area of the coil, for the areas and the flow of the whole coil.",
                unit="m**2",
                symbol="A_fr",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("coefficient", "Heat transfer coefficient on the air side.", "W/(m**2*K)", "h_o"),
            Output(
                "simple_coefficient",
                "Coefficient from the simple expression on the face velocity.",
                "W/(m**2*K)",
                "h_s",
            ),
            Output("pressure_drop", "Pressure drop of the air over all rows.", "Pa", "Δp"),
            Output("outside_area", "Outside area per m² of face area and per row.", "1", "A_o"),
            Output("bare_area", "Bare tube area per m² of face area and per row.", "1", "A_b"),
            Output("fin_area", "Fin area per m² of face area and per row.", "1", "A_f"),
            Output("flow_area", "Smallest flow area over the face area.", "1", "A_c"),
            Output("inside_area", "Area inside the tubes per m² of face area and per row.", "1", "A_i"),
            Output("hydraulic_diameter", "Hydraulic diameter of the air passage.", "mm", "D_h"),
            Output("velocity", "Air velocity in the smallest flow area.", "m/s", "V_c"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("nusselt", "Nusselt number.", "1", "Nu"),
            Output("total_area", "Outside area of the whole coil.", "m**2", "A_t"),
            Output("air_flow", "Air through the coil.", "m**3/h", "V"),
        ),
        formulas=(
            "A_b = π·d_o·(D − t)/(D·B), A_f = (2/D)·[C − π·d_o²/(4·B)], A_o = A_b + A_f",
            "A_c = [(D − t)/D]·(1 − d_o/B), D_h = 4·C·A_c/A_o",
            "A_i = π·d_i/B",
            "V_c = V_f/A_c, Re = ρ·V_c·D_h/μ",
            "Nu = 0.117·Re^0.65·Pr^(1/3), h_o = Nu·λ/D_h",
            "h_s = 38·V_f^0.5",
            "Δp = N·a(n_f)·V_f^1.56 with n_f = 1000/D fins per m",
            "V_max = V_f·B/(B − d_o) (tube bank)",
            "Re = ρ·V_max·d_o/μ, Nu = C_g·Re^n·Pr^(1/3), h_o = Nu·λ/d_o",
            "f = Re^−0.15·[0.176 + 0.32·b/((a − 1)^0.43 + 1.13/b)] in line",
            "f = Re^−0.16·[1.0 + 0.47/(a − 1)^1.08] staggered, a = B/d_o, b = C/d_o",
            "Δp = f·N·ρ·V_max²/2",
            "A_t = A_o·N·A_fr, V = 3600·V_f·A_fr",
        ),
        assumptions=(
            "The air is dry over the whole surface. A wet surface takes up more heat and loses more pressure.",
            "The fins are flat plate fins over all tubes of the row, and the tubes fill the face evenly.",
            "Properties of dry air at the given temperature and pressure.",
        ),
        limitations=(
            (
                "The correlation Nu = 0.117·Re^0.65·Pr^(1/3) is an average fit over the geometries of Kays and "
                "London. For one geometry the deviation can reach tens of percent; use the data of the maker where "
                "there are any."
            ),
            (
                "The pressure drop of the finned coil comes from the measurements of Rich for 315 to 531 fins per m "
                "and is interpolated between them; outside that range it is extrapolated."
            ),
            (
                "The lecture prints the pressure drop of a tube bank as f·N·V²/2 without the density; the density is "
                "needed for the unit and is used here."
            ),
            (
                "The areas and the heat transfer are for the air side only. For the coil as a whole use "
                "mechanical/N-5101 or mechanical/N-5102."
            ),
            "The fin efficiency is not in the coefficient. Multiply the fin area by it before you use the area.",
        ),
        sources=(
            NPTEL_CONDENSER_COIL,
            AIR_PROPERTIES,
        ),
        related=(
            "mechanical/N-5101",
            "mechanical/N-5102",
            "mechanical/N-8102",
            "mechanical/H-3105",
        ),
        formula=_formula,
    )
)
