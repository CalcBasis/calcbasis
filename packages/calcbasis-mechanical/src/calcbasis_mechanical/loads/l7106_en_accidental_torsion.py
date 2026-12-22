"""mechanical/L-7106 — accidental torsion, EN 1998-1 4.3.2 and 4.3.3.2.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7106"


def _formula(v, ctx):
    planar = v["model"] == "two_planar_models"
    if v["distance"] > v["outer_distance"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the element is farther from the centre of mass than the distance L_e.",
            hint="L_e is the distance between the two outermost lateral load resisting elements.",
        )
    out = {"torsion_factor": 1.0 + (1.2 if planar else 0.6) * v["distance"] / v["outer_distance"]}
    if v["floor_dimension"] is not None:
        eccentricity = 0.05 * v["floor_dimension"] * (2.0 if planar else 1.0)
        out["accidental_eccentricity"] = eccentricity
        if v["storey_force"] is not None:
            out["torsional_moment"] = eccentricity * v["storey_force"]
    if v["action_effect"] is not None:
        out["increased_effect"] = out["torsion_factor"] * v["action_effect"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Accidental torsion of a building under earthquake (EN 1998-1)",
        version="1.0.0",
        summary="Factor δ = 1 + 0.6 x/L_e on the action effects of a wall or frame, the accidental eccentricity 0.05 L and the storey torsional moment by EN 1998-1 4.3.2 and 4.3.3.2.4.",
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "accidental eccentricity",
            "accidental torsion",
            "torsional effects",
            "5 % eccentricity",
            "欧标偶然偏心",
            "欧标扭转效应",
            "偶然扭转系数 δ",
        ),
        inputs=(
            Param(
                "distance",
                "Distance of the element from the centre of mass in plan, perpendicular to the seismic action.",
                unit="m",
                symbol="x",
                hard_min=0.0,
            ),
            Param(
                "outer_distance",
                "Distance between the two outermost lateral load resisting elements, perpendicular to the seismic action.",
                unit="m",
                symbol="L_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "model",
                "One spatial model, or two planar models, one for each main direction.",
                kind="choice",
                choices=("symmetric_building", "two_planar_models"),
                default="symmetric_building",
                default_reason="Stiffness and mass symmetrical in plan (4.3.3.2.4(1)).",
            ),
            Param(
                "floor_dimension",
                "Floor dimension perpendicular to the seismic action.",
                unit="m",
                symbol="L_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storey_force",
                "Horizontal seismic force of the storey (mechanical/L-7105).",
                unit="kN",
                symbol="F_i",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "action_effect",
                "Force in the element without torsion.",
                unit="kN",
                symbol="E",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("torsion_factor", "Factor on the action effects of the element.", "1", "δ"),
            Output("accidental_eccentricity", "Accidental eccentricity of the storey mass.", "m", "e_ai"),
            Output(
                "torsional_moment",
                "Torsional moment of the storey, for a static load case with either sign.",
                "kN*m",
                "M_ai",
            ),
            Output("increased_effect", "Force in the element with torsion.", "kN", "δ E"),
        ),
        formulas=(
            "δ = 1 + 0.6 x/L_e, 1.2 instead of 0.6 for two planar models",
            "e_ai = ±0.05 L_i, doubled for two planar models",
            "M_ai = e_ai F_i",
        ),
        assumptions=(
            "Lateral stiffness and mass are distributed symmetrically in plan, unless two planar models are used.",
        ),
        limitations=(
            "Use either the factor δ or the torsional moments, not both.",
            "A real eccentricity between mass and stiffness must be in the model.",
        ),
        sources=(
            en1998_1(
                "4.3.2(1), expression (4.3); 4.3.3.2.4, expression (4.12); 4.3.3.3.3, expression (4.17)",
                "Factors 0.6 and 1.2, eccentricity 5 % of the floor dimension.",
            ),
        ),
        related=(
            "mechanical/L-7105",
            "mechanical/L-8105",
            "mechanical/L-7108",
        ),
        formula=_formula,
    )
)
