"""mechanical/R-8508 — Bars glued into old concrete: anchorage depth (GB 50367)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE_GRADE,
    STEEL,
    cube,
)
from ._prestress import interpolate
from ._strengthen import (
    SCOPE_STRENGTHEN,
    gb50367,
)

CALC_ID = "mechanical/R-8508"
SIZES = (20.0, 25.0, 32.0)
SPLIT = {  # table 15.2.3: cover 25 and 30 mm with stirrups of 6 mm or 8 to 10 mm, then 35 mm and 40 mm
    (25, "thin"): (1.00, 1.10, 1.25),
    (25, "thick"): (1.00, 1.05, 1.15),
    (30, "thin"): (1.00, 1.05, 1.15),
    (30, "thick"): (1.00, 1.00, 1.10),
    (35, "any"): (1.00, 1.00, 1.10),
    (40, "any"): (1.00, 1.00, 1.05),
}
GRADES = (20.0, 25.0, 30.0, 40.0, 60.0)
BOND = {5.0: (2.3, 2.7, 3.7, 4.0, 4.5), 6.0: (2.3, 2.7, 4.0, 4.5, 5.0), 7.0: (2.3, 2.7, 4.5, 5.0, 5.5)}  # table 15.2.4
MEMBER = {"cantilever": 1.50, "important": 1.15, "other": 1.00}


def _formula(v, ctx):
    d, strength, grade = v["diameter"], STEEL[v["steel"]][1], cube(v["concrete"])
    if d > 32.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the table for splitting ends at 32 mm.", hint="Use thinner bars.")
    if v["cover"] < 25.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table for splitting starts at a cover of 25 mm.",
            hint="Drill farther from the face.",
        )
    near = min(v["spacing"] / d, 2.0 * v["edge_distance"] / d) * (1.0 + 1e-9)
    if near < 5.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bars need a spacing of 5·d and an edge distance of 2.5·d at least.",
            hint="Move the bars apart or away from the edge, or use thinner bars.",
        )
    row = 7.0 if near >= 7.0 else 6.0 if near >= 6.0 else 5.0
    if v["adhesive"] == "B":
        row = 5.0
    column = max(i for i, low in enumerate(GRADES) if grade >= low)
    bond = BOND[row][column]
    if v["fast_glue"] == "yes" and grade > 30.0:
        bond *= 0.8
    step = 40 if v["cover"] >= 40.0 else 35 if v["cover"] >= 35.0 else 30 if v["cover"] >= 30.0 else 25
    kind = "any" if step >= 35 else "thick" if v["stirrup_diameter"] >= 8.0 else "thin"
    split = SPLIT[step, kind][0] if d <= SIZES[0] else interpolate(tuple(zip(SIZES, SPLIT[step, kind], strict=True)), d)
    basic = 0.2 * split * d * strength / bond
    member = MEMBER[v["member"]]
    wet = v["moist_factor"] if v["moist_hole"] == "yes" else 1.0
    quake = 1.0 if grade > 30.0 else 1.10 if v["seismic_zone"] == "low" else 1.25
    needed = member * wet * v["temperature_factor"] * quake * basic
    area = math.pi * d**2 / 4.0
    overhang = 1.5 if v["member"] == "cantilever" else 1.0
    result = {
        "depth": needed,
        "depth_over_diameter": needed / d,
        "basic_depth": basic,
        "bar_force": strength * area / 1e3,
        "bond_strength": bond,
        "splitting_factor": split,
        "seismic_factor": quake,
        "member_factor": member,
        "least_tension_depth": overhang * max(0.3 * basic, 10.0 * d, 100.0),
        "least_compression_depth": overhang * max(0.6 * basic, 10.0 * d, 100.0),
    }
    if v["given_depth"] is not None:
        result["utilization"] = 100.0 * needed / v["given_depth"]
        if v["given_depth"] < needed * (1.0 - 1e-9):
            ctx.warn("too_short", "The hole is not deep enough for the full strength of the bar.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars glued into old concrete: anchorage depth (GB 50367)",
        version="1.0.0",
        summary="Design depth of bars that are glued into drilled holes so that they reach their full strength, with the bond strength of the adhesive and the factors for splitting, member, moist holes and earthquake, to GB 50367.",
        keywords=(
            "post-installed rebar",
            "glued-in bars",
            "chemical anchoring",
            "embedment depth",
            "strengthening",
            "bond strength",
            "植筋",
            "锚固深度",
            "植筋胶",
            "结构胶",
            "加固规范",
            "GB 50367",
        ),
        inputs=(
            positive("diameter", "Diameter of the bar.", "mm", "d"),
            Param(
                "steel",
                "Grade of the ribbed bar.",
                kind="choice",
                choices=("HRB400", "HRB500"),
                default="HRB400",
                default_reason="usual grade",
            ),
            CONCRETE_GRADE,
            Param(
                "adhesive",
                "Class of the structural adhesive.",
                kind="choice",
                choices=("A", "B"),
                default="A",
                default_reason="class for all bars",
            ),
            Param(
                "fast_glue",
                "The adhesive sets fast. It counts less in concrete above C30.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="normal adhesive",
            ),
            positive("spacing", "Spacing of the bars, from centre to centre.", "mm", "s_1"),
            positive("edge_distance", "Distance from the centre of the bar to the edge.", "mm", "s_2"),
            positive("cover", "Cover of the glued-in bar.", "mm", "c"),
            positive(
                "stirrup_diameter",
                "Diameter of the stirrups in the old concrete, at a spacing up to 100 mm.",
                "mm",
                "d_v",
            ),
            Param(
                "member",
                "cantilever: a cantilever. important: an important member that is made longer. other: all others.",
                kind="choice",
                choices=("cantilever", "important", "other"),
            ),
            Param(
                "seismic_zone",
                "low: intensity 6, or 7 on ground of class I or II. high: intensity 7 on ground of class III or IV, or 8.",
                kind="choice",
                choices=("low", "high"),
            ),
            Param(
                "moist_hole",
                "The hole is moist when the bar is glued in.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="dry hole",
            ),
            Param(
                "moist_factor",
                "Factor for moist holes, from the maker of the adhesive.",
                unit="1",
                symbol="ψ_w",
                default=1.1,
                default_reason="least value of the code",
                hard_min=1.1,
            ),
            Param(
                "temperature_factor",
                "Factor for use above 60 °C, from the maker.",
                unit="1",
                symbol="ψ_T",
                default=1.0,
                default_reason="up to 60 °C",
                hard_min=1.0,
            ),
            positive("given_depth", "Depth of the hole that is planned.", "mm", "l_g", False),
        ),
        outputs=(
            Output("depth", "Design depth for the full strength of the bar.", "mm", "l_d"),
            Output("depth_over_diameter", "The same in bar diameters.", "1", "n_d"),
            Output("utilization", "Needed depth against the planned one.", "percent", "η"),
            Output("basic_depth", "Basic depth.", "mm", "l_s"),
            Output("bar_force", "Tension force of one bar.", "kN", "N_t"),
            Output("bond_strength", "Design bond strength of the adhesive.", "MPa", "f_bd"),
            Output("splitting_factor", "Factor against splitting.", "1", "α_spt"),
            Output("seismic_factor", "Factor for the movement in an earthquake.", "1", "ψ_ae"),
            Output("member_factor", "Factor for the kind of member.", "1", "ψ_br"),
            Output("least_tension_depth", "Least depth of bars in tension that are not fully used.", "mm", "l_1"),
            Output("least_compression_depth", "Least depth of bars in compression.", "mm", "l_2"),
        ),
        formulas=(
            "l_d = ψ_N·ψ_ae·l_s, ψ_N = ψ_br·ψ_w·ψ_T, n_d = l_d/d",
            "l_s = 0.2·α_spt·d·f_y/f_bd",
            "N_t = f_y·π·d²/4",
            "ψ_br = 1.5 cantilever, 1.15 important member, 1 other",
            "ψ_ae = 1.1 or 1.25 up to C30, 1 above",
            "l_1 = max(0.3·l_s, 10·d, 100 mm), l_2 = max(0.6·l_s, 10·d, 100 mm), cantilever 1.5 times",
        ),
        assumptions=(
            "The hole is drilled and cleaned as the maker says, and the adhesive passed the tests of the code.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            "Between the concrete grades of the table the lower value is taken, and also between the covers. This is safe.",
            "GB 55021-2021 and the code for anchors JGJ 145 can ask for more. JGJ 145 has its own rule for glued-in bars (mechanical/C-8706) with other values.",
            "Bars in groups, brittle cone failure and the strength of the old member are separate checks.",
            "Above 80 °C the adhesive needs heat protection. Fire is not covered.",
        ),
        sources=(gb50367("15.2.2 to 15.2.5, 15.3.1", "Depth, bond strength, splitting and factors of glued-in bars."),),
        related=(
            "mechanical/C-8706",
            "mechanical/R-6401",
            "mechanical/R-8501",
        ),
        formula=_formula,
    )
)
