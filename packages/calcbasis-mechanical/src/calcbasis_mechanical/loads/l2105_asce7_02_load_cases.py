"""mechanical/L-2105 — design wind load cases with torsion, ASCE 7-02 6.5.12.3 and Figure 6-9."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2105"


def _formula(v, ctx):
    warn_edition(ctx)
    bx, by = v["width_x"], v["width_y"]
    ex = 0.15 * bx if v["eccentricity_x"] is None else v["eccentricity_x"]
    ey = 0.15 * by if v["eccentricity_y"] is None else v["eccentricity_y"]
    fx, fy = v["pressure_x"] * bx, v["pressure_y"] * by
    if ex < 0.15 * bx * (1.0 - 1e-9) or ey < 0.15 * by * (1.0 - 1e-9):
        ctx.warn("small_eccentricity", "An eccentricity is below 0.15 B, the value of Figure 6-9 for rigid buildings.")
    return {
        "case_1_x": fx,
        "case_1_y": fy,
        "case_2_x": 0.75 * fx,
        "case_2_torsion_x": 0.75 * fx * ex,
        "case_2_y": 0.75 * fy,
        "case_2_torsion_y": 0.75 * fy * ey,
        "case_3_x": 0.75 * fx,
        "case_3_y": 0.75 * fy,
        "case_4_x": 0.563 * fx,
        "case_4_y": 0.563 * fy,
        "case_4_torsion": 0.563 * (fx * ex + fy * ey),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design wind load cases 1 to 4 with torsion (ASCE 7-02)",
        version="1.0.0",
        summary="Forces along both axes and torsional moment per unit height for the four design wind load cases of ASCE 7-02 Figure 6-9, from the wall pressures and face widths of a building.",
        keywords=(
            "ASCE 7-02",
            "design wind load cases",
            "wind torsion",
            "eccentricity 0.15 B",
            "Figure 6-9",
            "diagonal wind 75 percent",
            "美标风荷载",
            "风荷载工况",
            "风扭矩",
            "偏心距",
        ),
        inputs=(
            Param(
                "pressure_x",
                "Windward plus leeward wall pressure for wind along x (mechanical/L-2101).",
                unit="kN/m^2",
                symbol="P_x",
                hard_min=0.0,
            ),
            Param(
                "pressure_y",
                "Windward plus leeward wall pressure for wind along y.",
                unit="kN/m^2",
                symbol="P_y",
                hard_min=0.0,
            ),
            Param(
                "width_x",
                "Width of the face that wind along x blows on.",
                unit="m",
                symbol="B_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_y",
                "Width of the face that wind along y blows on.",
                unit="m",
                symbol="B_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity_x",
                "Eccentricity for wind along x; 0.15 B_x when left out. Needed for flexible buildings.",
                unit="m",
                symbol="e_x",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "eccentricity_y",
                "Eccentricity for wind along y; 0.15 B_y when left out.",
                unit="m",
                symbol="e_y",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("case_1_x", "Case 1: force per height along x, alone.", "kN/m", "F_1x"),
            Output("case_1_y", "Case 1: force per height along y, alone.", "kN/m", "F_1y"),
            Output("case_2_x", "Case 2: force per height along x.", "kN/m", "F_2x"),
            Output(
                "case_2_torsion_x",
                "Case 2: torsional moment per height with the force along x, either sign.",
                "kN*m/m",
                "M_2x",
            ),
            Output("case_2_y", "Case 2: force per height along y.", "kN/m", "F_2y"),
            Output(
                "case_2_torsion_y",
                "Case 2: torsional moment per height with the force along y, either sign.",
                "kN*m/m",
                "M_2y",
            ),
            Output("case_3_x", "Case 3: force per height along x, together with y.", "kN/m", "F_3x"),
            Output("case_3_y", "Case 3: force per height along y, together with x.", "kN/m", "F_3y"),
            Output("case_4_x", "Case 4: force per height along x, together with y and torsion.", "kN/m", "F_4x"),
            Output("case_4_y", "Case 4: force per height along y.", "kN/m", "F_4y"),
            Output("case_4_torsion", "Case 4: torsional moment per height, either sign.", "kN*m/m", "M_4"),
        ),
        formulas=(
            "case 1: F_x = P_x B_x or F_y = P_y B_y",
            "case 2: 0.75 F with M_T = 0.75 P B e, for each axis alone; e = ±0.15 B",
            "case 3: 0.75 F_x and 0.75 F_y together",
            "case 4: 0.563 F_x and 0.563 F_y with M_T = 0.563 (P_x B_x e_x + P_y B_y e_y)",
        ),
        assumptions=(
            "Both pressures belong to the same height.",
            "The moment acts about the vertical axis through the centre of the faces.",
        ),
        limitations=(
            "One-storey buildings up to 30 ft, and buildings up to two storeys with light framing or flexible diaphragms, need only cases 1 and 3.",
            "The eccentricity of flexible buildings (Eq. 6-21) is an input: as printed in the copy read, the equation does not return the rigid value without resonance, so it is not used here.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.5.12.3, Figure 6-9",
                "The four load cases with their factors and the eccentricity of 15 percent of the face width.",
            ),
        ),
        related=(
            "mechanical/L-2101",
            "mechanical/L-2108",
            "mechanical/L-2111",
        ),
        formula=_formula,
    )
)
