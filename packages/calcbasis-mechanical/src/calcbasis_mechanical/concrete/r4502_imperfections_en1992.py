"""mechanical/R-4502 — Geometric imperfections and least eccentricity (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SCOPE_EN,
    en1992,
)

CALC_ID = "mechanical/R-4502"


def _formula(v, ctx):
    case, length = v["case"], v["length"]
    single = case in ("unbraced_column", "braced_column")
    count = 1 if single else v["members"]
    if count is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: this case needs members.",
            hint="Count the columns and walls that add to the force.",
        )
    height_factor = min(max(2.0 / math.sqrt(length), 2.0 / 3.0), 1.0)
    count_factor = math.sqrt(0.5 * (1.0 + 1.0 / count))
    lean = height_factor * count_factor / 200.0
    result = {"inclination": 1e3 * lean, "height_factor": height_factor, "count_factor": count_factor}
    above, below = v["force_above"], v["force_below"]
    if single:
        if v["axial_force"] is None or v["effective_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a single column needs axial_force and effective_length.",
                hint="The effective length follows from mechanical/R-4501.",
            )
        force = v["axial_force"]
        shift = lean * v["effective_length"] * 1e3 / 2.0
        result.update(
            {
                "eccentricity": shift,
                "imperfection_moment": force * shift / 1e3,
                "side_force": (1.0 if case == "unbraced_column" else 2.0) * lean * force,
            }
        )
        if case == "braced_column":
            result["simple_eccentricity"] = v["effective_length"] * 1e3 / 400.0
    elif case == "roof":
        if above is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a roof needs force_above.",
                hint="For a roof, enter the force that the columns below the roof carry as force_above. The code calls it N_a.",
            )
        result["side_force"] = lean * above
    else:
        if above is None or below is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this case needs force_above and force_below.",
                hint="Add up the axial forces of all columns and walls that count.",
            )
        if below < above:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: force_below must not be below force_above.",
                hint="The columns below the floor also carry this floor.",
            )
        result["side_force"] = lean * (below - above if case == "bracing" else (below + above) / 2.0)
    if v["section_depth"] is not None:
        least = max(v["section_depth"] / 30.0, 20.0)
        result["least_eccentricity"] = least
        if single:
            result["least_moment"] = v["axial_force"] * least / 1e3
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Geometric imperfections and least eccentricity (EN 1992-1-1)",
        version="1.0.0",
        summary="Inclination of columns and buildings from imperfect work, as an eccentricity or a side force, and the least eccentricity of a section, to EN 1992-1-1, 5.2 and 6.1.",
        keywords=(
            "geometric imperfection",
            "inclination",
            "notional horizontal force",
            "minimum eccentricity",
            "bracing system",
            "diaphragm",
            "EN 1992",
            "Eurocode 2",
            "几何缺陷",
            "初始倾斜",
            "最小偏心距",
            "假想水平力",
        ),
        inputs=(
            Param(
                "case",
                "What you check: a single column that can sway, a single braced column, the walls or cores that brace the building, a floor or the roof that carries the forces to them.",
                kind="choice",
                choices=("unbraced_column", "braced_column", "bracing", "floor", "roof"),
            ),
            positive(
                "length",
                "Real length of the column, height of the building for bracing, or height of the storey for a floor or roof.",
                "m",
                "l",
            ),
            Param(
                "members",
                "Number of columns and walls that add to the force. A single column counts as 1.",
                whole=True,
                unit="1",
                symbol="m",
                required=False,
                hard_min=1,
            ),
            positive("axial_force", "Axial force of a single column.", "kN", "N", False),
            positive("effective_length", "Effective length of a single column.", "m", "l_0", False),
            not_negative(
                "force_above",
                "Sum of the axial forces above the floor. For a roof, the force in the columns below it.",
                "kN",
                "N_a",
                False,
            ),
            positive("force_below", "Sum of the axial forces below the floor.", "kN", "N_b", False),
            positive("section_depth", "Depth of the section, for the least eccentricity.", "mm", "h", False),
        ),
        outputs=(
            Output("inclination", "Inclination that counts.", "mrad", "θ_i"),
            Output("height_factor", "Factor for the length or height.", "1", "α_h"),
            Output("count_factor", "Factor for the number of members.", "1", "α_m"),
            Output("eccentricity", "Eccentricity of the axial force of a single column.", "mm", "e_i"),
            Output("simple_eccentricity", "Simple value that may always be used for a braced column.", "mm", "e_s"),
            Output("imperfection_moment", "Moment from this eccentricity.", "kN*m", "M_i"),
            Output("side_force", "Side force that has the same effect.", "kN", "H_i"),
            Output("least_eccentricity", "Least eccentricity for the design of a section.", "mm", "e_0"),
            Output("least_moment", "Moment from the least eccentricity.", "kN*m", "M_0"),
        ),
        formulas=(
            "θ_i = α_h·α_m/200",
            "α_h = 2/√l, not below 2/3 and not above 1, l in m",
            "α_m = √[0.5·(1 + 1/m)]",
            "e_i = θ_i·l_0/2, e_s = l_0/400, M_i = N·e_i",
            "H_i = θ_i·N for an unbraced column, 2·θ_i·N for a braced one",
            "H_i = θ_i·(N_b − N_a) for bracing, θ_i·(N_a + N_b)/2 for a floor, θ_i·N_a for a roof",
            "e_0 = max(h/30, 20 mm), M_0 = N·e_0",
        ),
        assumptions=("The work has the normal tolerances of class 1 in EN 13670.",),
        limitations=(
            SCOPE_EN,
            "Imperfections count for strength, not for service load.",
            "Use the eccentricity or the side force, not both. The side force acts in the middle of a braced column and at the top of one that can sway.",
            "The least eccentricity is a lower bound for the whole moment. It does not add to it.",
        ),
        sources=(
            en1992("5.2", "Geometric imperfections."),
            en1992("6.1 (4)", "Least eccentricity."),
        ),
        related=(
            "mechanical/R-4501",
            "mechanical/R-4503",
            "mechanical/R-4504",
        ),
        formula=_formula,
    )
)
