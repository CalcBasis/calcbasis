"""mechanical/R-7502 — Prestressed frame column in an earthquake (JGJ/T 140)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    GRADES,
    STEEL,
    cube,
    need_together,
)
from .r7501_prestressed_seismic_beam import jgj140

CALC_ID = "mechanical/R-7502"
# Table 4.3.3 and 4.3.2: limit of the axial force ratio, factor for the moments of edge columns
LIMITS = {
    "frame": {"one": 0.60, "two": 0.70, "three": 0.80, "four": 0.85},
    "with_walls": {"one": 0.75, "two": 0.85, "three": 0.90, "four": 0.95},
}
FACTORS = {
    "frame": {"one": 1.7, "two": 1.7, "three": 1.5, "four": 1.3},
    "with_walls": {"one": 1.4, "two": 1.4, "three": 1.2, "four": 1.1},
}


def _formula(v, ctx):
    system, seismic = v["system"], v["seismic_grade"]
    size = cube(v["concrete"])
    if size > 70.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the code has no limit above C70.", hint="Use concrete up to C70.")
    if size < 40.0:
        ctx.warn("weak_concrete", "Prestressed frames should have concrete of at least C40 (3.3.1).")
    fc = CONCRETE[v["concrete"]][0]
    area = v["width"] * v["height"]
    limit = LIMITS[system][seismic] - (0.05 if size >= 65.0 else 0.0) + (0.10 if v["dense_ties"] == "yes" else 0.0)
    ratio = (v["force"] + 1.2 * v["prestress_force"]) * 1000.0 / (fc * area)
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn(
            "above_limit",
            "The axial force ratio is above its limit. Use a larger section, stronger concrete or denser ties.",
        )
    result = {
        "axial_ratio": ratio,
        "limit": limit,
        "utilization": 100.0 * ratio / limit,
        "largest_force": limit * fc * area / 1000.0 - 1.2 * v["prestress_force"],
    }
    if v["beam_moments"] is not None:
        factor = FACTORS[system][seismic]
        needed = factor * v["beam_moments"]
        if system == "frame" and seismic == "one":
            if v["real_beam_moments"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: grade one in a frame structure needs real_beam_moments.",
                    hint="Sum of the real bending strengths of the beam ends, with characteristic strengths.",
                )
            needed = max(needed, 1.2 * v["real_beam_moments"])
        result.update({"moment_factor": factor, "column_moments": needed})
    if need_together(
        CALC_ID,
        "Give all six values of the steel, or none.",
        tendon_area=v["tendon_area"],
        tendon_strength=v["tendon_strength"],
        tendon_depth=v["tendon_depth"],
        bar_area=v["bar_area"],
        bar_depth=v["bar_depth"],
        all_bars=v["all_bars"],
    ):
        if max(v["tendon_depth"], v["bar_depth"]) >= v["height"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the steel lies outside the section.",
                hint="Both depths are measured from the pressed edge, in mm.",
            )
        fy = STEEL[v["steel"]][1]
        tendons = v["tendon_area"] * v["tendon_strength"] * v["tendon_depth"]
        share = tendons / (tendons + v["bar_area"] * fy * v["bar_depth"])
        steel = 100.0 * (v["all_bars"] + v["tendon_area"] * v["tendon_strength"] / fy) / area
        result.update({"strength_ratio": share, "steel_ratio": steel})
        if share > 0.5 * (1.0 + 1e-9):
            ctx.warn(
                "too_much_prestress", "The tendons should give at most half of the strength. Add plain bars (4.3.4)."
            )
        if steel > 5.0 * (1.0 + 1e-9):
            ctx.warn("too_much_steel", "All steel together must not be above 5 % of the section (4.3.4).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed frame column in an earthquake (JGJ/T 140)",
        version="1.0.0",
        summary="Axial force ratio of a prestressed frame column and its limit, design moments of edge columns beside prestressed beams, share of the tendons in the strength and the whole steel ratio, to JGJ/T 140, 4.3.",
        keywords=(
            "prestressed column",
            "frame column",
            "axial force ratio",
            "seismic design",
            "edge column",
            "moment factor",
            "预应力框架柱",
            "轴压比",
            "抗震",
            "边柱",
            "柱端弯矩增大系数",
            "预应力强度比",
            "JGJ/T 140",
        ),
        inputs=(
            Param(
                "system",
                "frame: frames alone, or slabs on columns with frames or braces. with_walls: together with walls or a core.",
                kind="choice",
                choices=("frame", "with_walls"),
            ),
            GRADES,
            positive("width", "Side of the column across the bending.", "mm", "b"),
            positive("height", "Side along the bending.", "mm", "h"),
            CONCRETE_GRADE,
            positive("force", "Design axial compression of the combination with the earthquake.", "kN", "N"),
            not_negative("prestress_force", "Effective force of all tendons in the column.", "kN", "N_pe"),
            Param(
                "dense_ties",
                "yes: over the whole height crossed ties at most 100 mm apart with legs at most 200 mm apart and at least 12 mm thick, or spirals as in 4.3.3.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ordinary ties",
            ),
            positive(
                "beam_moments",
                "Edge column: sum of the design moments of the beam ends at the joint.",
                "kN*m",
                "M_b",
                False,
            ),
            positive(
                "real_beam_moments",
                "Grade one in a frame structure: sum of the real bending strengths of the beam ends.",
                "kN*m",
                "M_bua",
                False,
            ),
            BARS,
            positive("tendon_area", "Area of the tendons on the pulled side.", "mm**2", "A_p", False),
            positive("tendon_strength", "Design strength of the tendons.", "MPa", "f_py", False),
            positive("tendon_depth", "From the pressed edge to the tendons.", "mm", "h_p", False),
            positive("bar_area", "Area of the plain bars on the pulled side.", "mm**2", "A_s", False),
            positive("bar_depth", "From the pressed edge to these bars.", "mm", "h_s", False),
            positive("all_bars", "Area of all plain bars of the section.", "mm**2", "A_sa", False),
        ),
        outputs=(
            Output("axial_ratio", "Axial force ratio with the prestress.", "1", "λ_Np"),
            Output("limit", "Largest ratio.", "1", "λ_l"),
            Output("utilization", "Ratio over limit.", "percent", "η"),
            Output("largest_force", "Largest axial force beside the prestress.", "kN", "N_l"),
            Output("moment_factor", "Factor for the moments of an edge column.", "1", "η_c"),
            Output(
                "column_moments",
                "Sum of the design moments of the column ends above and below the joint.",
                "kN*m",
                "M_c",
            ),
            Output("strength_ratio", "Share of the tendons in the strength. At most 0.5.", "1", "λ"),
            Output("steel_ratio", "All steel, with the tendons turned into plain bars.", "percent", "ρ"),
        ),
        formulas=(
            "λ_Np = (N + 1.2·N_pe)/(f_c·b·h), η = λ_Np/λ_l, N_l = λ_l·f_c·b·h − 1.2·N_pe",
            "Frames alone: λ_l = 0.60, 0.70, 0.80, 0.85 for grades one to four",
            "With walls or a core: λ_l = 0.75, 0.85, 0.90, 0.95",
            "C65 and C70: 0.05 less; dense ties: 0.10 more",
            "M_c = η_c·M_b; grade one in a frame structure also M_c ≥ 1.2·M_bua",
            "η_c = 1.7, 1.7, 1.5, 1.3 in frame structures, else 1.4, 1.4, 1.2, 1.1",
            "λ = A_p·f_py·h_p/(A_p·f_py·h_p + A_s·f_y·h_s) ≤ 0.5",
            "ρ = (A_sa + A_p·f_py/f_y)/(b·h) ≤ 5 %",
        ),
        assumptions=("The tendons stand on the side with the larger tension only, as in top edge columns.",),
        limitations=(
            "Follows JGJ/T 140-2019. No newer edition was found in December 2026; check before use.",
            "The shear span ratio of the column should be above 2 (4.3.1). Shear and ties follow mechanical/R-4303, 4305 and 4306.",
            "The factors η_c are for edge columns. Inner columns follow mechanical/R-4301.",
            "The bending strength must be checked with the prestress as part of the axial force.",
        ),
        sources=(
            jgj140("4.3.2", "Moments of edge columns."),
            jgj140("4.3.3", "Axial force ratio."),
            jgj140("4.3.4", "Steel of the column."),
        ),
        related=(
            "mechanical/R-7501",
            "mechanical/R-4304",
            "mechanical/R-4301",
        ),
        formula=_formula,
    )
)
