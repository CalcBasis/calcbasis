"""mechanical/K-1409 — wind load on a crane by the Japanese crane standard."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import JAPAN, japan, optional_zero, positive

CALC_ID = "mechanical/K-1409"
LATTICE = ((0.1, 2.0), (0.3, 1.8), (0.9, 1.6))
FLAT = ((5.0, 1.2), (10.0, 1.3), (15.0, 1.4), (25.0, 1.6), (50.0, 1.7), (100.0, 1.8))


def _step(x, rows, last):
    return next((c for limit, c in rows if x < limit), last)


def _need(v, name, shape):
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {name} is needed for the shape {shape}.",
            hint=f"Enter {name}, or enter force_coefficient yourself.",
        )
    return v[name]


def _formula(v, ctx):
    root = max(v["height"], 16.0) ** 0.25
    work, storm, anchor = 83.0 * root, 980.0 * root, 1180.0 * root
    shape = v["shape"]
    out = {}
    if v["force_coefficient"] is not None:
        factor = v["force_coefficient"]
    elif shape == "lattice":
        factor = _step(_need(v, "solidity", shape), LATTICE, 2.0)
    elif shape == "flat":
        factor = _step(_need(v, "slenderness", shape), FLAT, 1.9)
    else:
        out["cylinder_number"] = _need(v, "diameter", shape) * math.sqrt(storm)
        factor = 1.2 if out["cylinder_number"] < 3.0 else 0.7
    area = v["area"] + v["shielding"] * v["rear_area"]
    return {
        "work_pressure": work,
        "storm_pressure": storm,
        "anchor_pressure": anchor,
        **out,
        "used_coefficient": factor,
        "effective_area": area,
        "work_force": work * factor * area / 1000.0,
        "storm_force": storm * factor * area / 1000.0,
        "anchor_force": anchor * factor * area / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crane wind load (Japan)",
        version="1.0.0",
        summary="Wind force on a crane part at work, in a storm and for the rail anchor, with velocity pressure and force coefficient of the Japanese structural standard for cranes.",
        keywords=(
            "Japanese crane standard wind load",
            "crane wind velocity pressure Japan",
            "rail anchor wind force crane",
            "日本 起重机 风荷载 速度压",
            "クレーン構造規格 風荷重",
            "日本规范 起重机 防风 逸走",
        ),
        inputs=(
            Param(
                "height",
                "Height of the wind face above ground. Below 16 m the value at 16 m counts.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_max=300.0,
            ),
            Param(
                "shape",
                "lattice: truss. flat: plate, box or beam with a flat face. cylinder: tube or drum.",
                kind="choice",
                choices=("lattice", "flat", "cylinder"),
                symbol="shape",
            ),
            positive("area", "Face area that the wind hits. For a truss only the steel, without gaps.", "m**2", "A"),
            positive(
                "solidity",
                "Truss: steel area over the area within its outline.",
                None,
                "φ",
                required=False,
                hard_max=1.0,
            ),
            positive("slenderness", "Flat face: length over width.", None, "λ", required=False),
            positive("diameter", "Cylinder: outer diameter.", "m", "D", required=False),
            positive(
                "force_coefficient",
                "Your own force coefficient, such as from a wind tunnel.",
                None,
                "C_f",
                required=False,
                hard_max=5.0,
            ),
            optional_zero(
                "rear_area",
                "Area of the same shape behind the first one, within its outline.",
                "m**2",
                "A_2",
                "no part behind",
            ),
            Param(
                "shielding",
                "Factor for the area behind, from the chart of the standard. 1 is on the safe side.",
                symbol="η",
                default=1.0,
                default_reason="no shelter",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("work_pressure", "Velocity pressure at work.", "Pa", "q_w"),
            Output("storm_pressure", "Velocity pressure for the parked crane.", "Pa", "q_s"),
            Output("anchor_pressure", "Velocity pressure for the rail anchor.", "Pa", "q_a"),
            Output("cylinder_number", "D·√q_s with D in m and q_s in Pa.", "1", "k"),
            Output("used_coefficient", "Force coefficient.", "1", "C"),
            Output("effective_area", "Area with the part behind.", "m**2", "A_e"),
            Output("work_force", "Wind force at work.", "kN", "W_w"),
            Output("storm_force", "Wind force on the parked crane.", "kN", "W_s"),
            Output("anchor_force", "Wind force for the rail anchor.", "kN", "W_a"),
        ),
        formulas=(
            "q_w = 83·h^(1/4), q_s = 980·h^(1/4), q_a = 1180·h^(1/4), with h ≥ 16 m",
            "C from φ (truss), λ (flat face) or k = D·√q_s (cylinder)",
            "A_e = A + η·A_2",
            "W_w = q_w·C·A_e, W_s = q_s·C·A_e, W_a = q_a·C·A_e",
        ),
        assumptions=(
            "h is in m and the pressure comes out in Pa.",
            "The lower limit of 16 m for the height is used for the rail anchor too, which is on the safe side.",
            "The storm pressure decides which class a cylinder belongs to.",
        ),
        limitations=(
            JAPAN,
            "The chart for shielding was not read as numbers, so you enter its factor.",
            "Force coefficients go in steps. A value close to a limit can be up to 40 percent off for a cylinder, so round to the safe side.",
            "Sum up all parts for a whole crane. This page gives one part.",
        ),
        sources=(
            japan(
                "articles 9 and 41", "Velocity pressures, force coefficients and the wind force for the rail anchor."
            ),
        ),
        related=("mechanical/K-1406", "mechanical/K-1402", "mechanical/K-1108", "mechanical/K-7101"),
        formula=_formula,
    )
)
