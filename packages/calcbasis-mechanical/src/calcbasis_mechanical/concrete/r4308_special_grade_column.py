"""mechanical/R-4308 — Frame column or transfer column of the special seismic grade (JGJ 3)."""

from __future__ import annotations

from itertools import pairwise

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    cube,
    jgj3,
    need_together,
)
from ._wall import SCOPE_WALL
from .r4306_tie_volume import STEPS, VALUES

CALC_ID = "mechanical/R-4308"


def _formula(v, ctx):
    transfer = v["column_kind"] == "transfer"
    corner = 1.1 if v["corner"] == "yes" else 1.0
    if v["end_place"] == "transfer_end":
        if not transfer:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: transfer_end is only for a transfer column.",
                hint="Use joint for a frame column.",
            )
        if v["combined_moment"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: transfer_end needs combined_moment.",
                hint="Moment of the load combination at this end.",
            )
        factor = 1.8
        moment = factor * v["combined_moment"]
    else:
        if v["beam_moments"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: joint needs beam_moments.",
                hint="Sum of the design moments of the beam ends at this joint, for one sense.",
            )
        factor = 1.2 * 1.4
        moment = factor * v["beam_moments"] * v["moment_share"]
        if v["combined_moment"] is not None and v["combined_moment"] > moment:
            ctx.warn("combination_governs", "The load combination gives a larger moment than this rule. It is used.")
            moment = v["combined_moment"]
    ratio, row = v["axial_ratio"], VALUES["one", v["tie_form"]]
    if ratio > STEPS[len(row) - 1] * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table for grade one ends at an axial force ratio of {STEPS[len(row) - 1]:g}.",
            hint="Use a larger section or stronger concrete.",
        )
    value = row[0]
    for (x0, y0), (x1, y1) in pairwise(zip(STEPS, row, strict=False)):
        if x0 < ratio <= x1 * (1.0 + 1e-12):
            value = y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    if cube(v["concrete"]) > 60.0:
        value += 0.02 if ratio <= 0.6 else 0.03
    value += 0.03 if transfer else 0.02
    fc = max(CONCRETE[v["concrete"]][0], CONCRETE["C35"][0])
    by_value = 100.0 * value * fc / STEEL[v["tie_steel"]][1]
    floor = 1.6 if transfer else 0.8
    if v["short_column"] == "yes":
        floor = max(floor, 1.2)
    bars = 1.6 if transfer or v["corner"] == "yes" else 1.4
    result = {
        "design_moment": corner * moment,
        "moment_factor": factor,
        "tie_value": value,
        "tie_volume": max(by_value, floor),
        "least_bar_ratio": bars,
        "least_steel": bars / 100.0 * v["area"],
        "axial_factor": 1.8 if transfer else 1.0,
    }
    if need_together(
        CALC_ID, "The axial force needs both parts.", gravity_force=v["gravity_force"], quake_force=v["quake_force"]
    ):
        result["design_axial"] = v["gravity_force"] + result["axial_factor"] * v["quake_force"]
    if need_together(
        CALC_ID, "The shear force needs both.", end_moments=v["end_moments"], clear_height=v["clear_height"]
    ):
        shear = 1.2 * 1.4 * v["end_moments"] / v["clear_height"]
        result |= {"design_shear": corner * shear, "shear_factor": 1.2 * 1.4}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Frame column or transfer column of the special seismic grade (JGJ 3)",
        version="1.0.0",
        summary="Design moment, shear and axial force of one column end, and the least ties and bars, for the special seismic grade in a tall building, to JGJ 3-2010, 3.10.2 and 3.10.4.",
        keywords=(
            "special seismic grade",
            "frame column",
            "transfer column",
            "strong column weak beam",
            "tie volume",
            "tall building",
            "特一级框架柱",
            "特一级框支柱",
            "特一级",
            "强柱弱梁",
            "配箍特征值",
            "转换柱",
        ),
        inputs=(
            Param(
                "column_kind",
                "frame: a column of a frame. transfer: a column that carries walls which end above it.",
                kind="choice",
                choices=("frame", "transfer"),
            ),
            Param(
                "end_place",
                "joint: an ordinary end at a joint with beams. transfer_end: foot of the lowest storey, or the top next to the transfer floor, of a transfer column.",
                kind="choice",
                choices=("joint", "transfer_end"),
                default="joint",
                default_reason="most ends",
            ),
            Param(
                "corner",
                "Is this a corner column?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an inner or edge column",
            ),
            not_negative(
                "beam_moments",
                "Sum of the design moments of the beam ends at the joint, for one sense. For joint.",
                "kN*m",
                "M_b",
                False,
            ),
            Param(
                "moment_share",
                "Share of this column end in the column moments at the joint, from the elastic analysis.",
                unit="1",
                symbol="k_c",
                default=0.5,
                default_reason="columns above and below alike",
                hard_min=0.0,
                hard_max=1.0,
            ),
            not_negative(
                "combined_moment", "Moment of this column end from the load combination.", "kN*m", "M_0", False
            ),
            not_negative(
                "end_moments",
                "Sum of the design moments at both ends of the column, raised as above but without the factor for corner columns, for the shear force.",
                "kN*m",
                "M_s",
                False,
            ),
            positive("clear_height", "Clear height of the column.", "m", "H_n", False),
            not_negative("gravity_force", "Design axial force from gravity.", "kN", "N_G", False),
            not_negative("quake_force", "Design axial force from the earthquake.", "kN", "N_E", False),
            positive("area", "Area of the section.", "mm**2", "A"),
            positive(
                "axial_ratio",
                "Axial force ratio (mechanical/R-4304). For it the factor 1.8 on the earthquake may be left out.",
                "1",
                "μ_N",
            ),
            CONCRETE_GRADE,
            Param(
                "tie_form",
                "ties: crossed or ordinary ties. spiral: spirals, crossed spirals or one continuous crossed tie.",
                kind="choice",
                choices=("ties", "spiral"),
                default="ties",
                default_reason="the usual form",
            ),
            Param(
                "tie_steel",
                "Grade of the ties.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade of ties",
            ),
            Param(
                "short_column",
                "yes: the shear span ratio is 2 or less.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an ordinary column",
            ),
        ),
        outputs=(
            Output("design_moment", "Design moment of this column end.", "kN*m", "M_c"),
            Output("moment_factor", "Factor on the moment.", "1", "η_c"),
            Output("design_shear", "Design shear force.", "kN", "V_c"),
            Output("shear_factor", "Factor on the end moments.", "1", "η_vc"),
            Output("design_axial", "Axial force for the strength check.", "kN", "N"),
            Output("axial_factor", "Factor on the axial force from the earthquake.", "1", "k_N"),
            Output("tie_value", "Least characteristic value of the ties at the ends.", "1", "λ_v"),
            Output("tie_volume", "Least amount of ties by volume at the ends.", "percent", "ρ_v"),
            Output("least_bar_ratio", "Least amount of all bars along the column.", "percent", "ρ_min"),
            Output("least_steel", "Least area of these bars.", "mm**2", "A_min"),
        ),
        formulas=(
            "joint: M_c = k·η_c·M_b·k_c, η_c = 1.2·1.4 = 1.68",
            "transfer_end: M_c = k·1.8·M_0",
            "V_c = k·η_vc·M_s/H_n, η_vc = 1.2·1.4 = 1.68, k = 1.1 for corner columns, else 1",
            "transfer column: N = N_G + 1.8·N_E",
            "λ_v = value of the table for grade one + 0.02, for transfer columns + 0.03",
            "ρ_v = λ_v·f_c/f_yv ≥ 0.8 %, transfer columns ≥ 1.6 %, f_c at least that of C35",
            "ρ_min = 1.4 %, corner and transfer columns 1.6 %, A_min = ρ_min·A",
        ),
        assumptions=(
            "The frame stands together with walls or a tube, so the factors of grade one before the rise are 1.4.",
        ),
        limitations=(
            SCOPE_WALL,
            "Only for the special seismic grade, the strictest of JGJ 3-2010.",
            "Not for structures of frames alone or intensity 9. There the real strengths of the beams count too (6.2.1 and 6.2.3).",
            "Above C60 the table value rises by 0.02, or by 0.03 for a ratio above 0.6.",
            "JGJ 3 advises composite columns of steel and concrete for this grade.",
            "All other rules are those of grade one, see mechanical/R-4305 and mechanical/R-4307.",
        ),
        sources=(
            jgj3("3.10.2", "Special grade: frame columns."),
            jgj3("3.10.4", "Special grade: transfer columns."),
            jgj3("6.2.1 and 6.2.3", "Moments and shear force of grade one."),
            jgj3("6.4.7", "Ties at the ends of columns."),
        ),
        related=(
            "mechanical/R-4301",
            "mechanical/R-4302",
            "mechanical/R-4306",
            "mechanical/R-4307",
        ),
        formula=_formula,
    )
)
