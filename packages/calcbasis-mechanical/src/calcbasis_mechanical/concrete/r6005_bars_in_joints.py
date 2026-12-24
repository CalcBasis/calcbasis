"""mechanical/R-6005 — Anchorage of beam and column bars in a frame joint (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    crushing,
    gb50010,
    need_together,
    weak_concrete,
)
from ._column import INTENSITY

CALC_ID = "mechanical/R-6005"
QUAKE_FACTOR = {"none": 1.0, "one": 1.15, "two": 1.15, "three": 1.05, "four": 1.0}


def _formula(v, ctx):
    grade, d, where = v["seismic_grade"], v["bar_diameter"], v["place"]
    fy = STEEL[v["steel"]][1]
    basic = 0.14 * fy / min(CONCRETE[v["concrete"]][1], CONCRETE["C60"][1]) * d
    quake = QUAKE_FACTOR[grade]
    seismic = quake * basic
    straight = quake * max((1.1 if d > 25.0 else 1.0) * basic, 200.0)
    result = {"basic_length": seismic, "quake_factor": quake}
    depth, room = v["column_depth"], v["room"]
    if where in ("beam_edge", "beam_middle", "column_top"):
        if where == "beam_edge" and depth is not None:
            straight = max(straight, depth / 2.0 + 5.0 * d)
        bent, tail = (0.5, 12.0) if where == "column_top" else (0.4, 15.0)
        result.update({"straight_length": straight, "hook_length": bent * seismic, "tail_length": tail * d})
        if room is not None:
            result["straight_fits"] = 1.0 if room >= straight * (1.0 - 1e-9) else 0.0
            result["hook_fits"] = 1.0 if room >= bent * seismic * (1.0 - 1e-9) else 0.0
            if result["hook_fits"] == 0.0:
                ctx.warn(
                    "no_room", "Not even a hook or a head fits. Use thinner bars, stronger concrete or a larger column."
                )
    elif where == "top_corner":
        result.update(
            {
                "lap_around": 1.5 * seismic,
                "lap_straight": 1.7 * seismic,
                "tail_length": 8.0 * d,
                "cut_distance": 20.0 * d,
                "bend_radius": (6.0 if d <= 25.0 else 8.0) * d,
            }
        )
        if need_together(
            CALC_ID,
            "Give width and effective depth of the beam, or neither.",
            beam_width=v["beam_width"],
            effective_depth=v["effective_depth"],
        ):
            result["most_steel"] = (
                0.35
                * crushing(v["concrete"])
                * CONCRETE[v["concrete"]][0]
                * v["beam_width"]
                * v["effective_depth"]
                / fy
            )
            if v["beam_steel"] is not None and v["beam_steel"] > result["most_steel"] * (1.0 + 1e-9):
                ctx.warn(
                    "too_much_steel",
                    "With this much steel at the top of the beam the corner would crush. Make the beam larger.",
                )
        elif v["beam_steel"] is not None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: beam_steel needs beam_width and effective_depth.",
                hint="They give the most steel that the corner can take.",
            )
    else:
        if depth is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: place through needs column_depth.",
                hint="Side of the column along the beam. For a round column the length of the chord at the bar.",
            )
        if grade in ("none", "four"):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the code limits bars through a joint for grades one to three only.",
                hint="Choose the seismic grade of the frame.",
            )
        share = 25.0 if grade == "one" and (v["system"] == "frame" or v["intensity_9"] == "yes") else 20.0
        result["largest_diameter"] = depth / share
        if d > depth / share * (1.0 + 1e-9):
            ctx.warn("bar_too_thick", f"Bars through this joint may be at most {depth / share:.4g} mm thick.")
    weak_concrete(v["concrete"], v["steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Anchorage of beam and column bars in a frame joint (GB/T 50010)",
        version="1.0.0",
        summary="Length of straight bars, hooks and heads in the joints of a concrete frame, laps at the top corner, and the thickest bar through a middle joint, with or without an earthquake, to GB/T 50010, 9.3.4 to 9.3.8 and 11.6.7.",
        keywords=(
            "anchorage in a joint",
            "hooked bar",
            "headed bar",
            "beam-column joint",
            "top corner lap",
            "bar through a joint",
            "梁柱节点",
            "节点锚固",
            "0.4lab",
            "15d弯折",
            "顶层端节点",
            "柱外侧钢筋搭接",
            "1.5labE",
            "贯穿中柱钢筋直径",
            "GB 50010",
        ),
        inputs=(
            Param(
                "place",
                "beam_edge: beam bar that ends in a joint at the edge. beam_middle: bottom bar of a beam that ends in a middle joint. through: beam bar that runs through a middle joint. column_top: column bar that ends at the top floor. top_corner: beam and outer column bars at the corner of the top floor.",
                kind="choice",
                choices=("beam_edge", "beam_middle", "through", "column_top", "top_corner"),
            ),
            positive("bar_diameter", "Diameter of the bar.", "mm", "d"),
            CONCRETE_GRADE,
            Param(
                "steel",
                "Grade of the bars. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
                kind="choice",
                choices=("HRB400", "HRB500"),
            ),
            Param(
                "seismic_grade",
                "Seismic grade of the member, one is the strictest. none: no earthquake.",
                kind="choice",
                choices=("none", "one", "two", "three", "four"),
                default="none",
                default_reason="no earthquake",
            ),
            Param(
                "system",
                "frame: a structure of frames alone. other: frames together with walls or a tube. For place through.",
                kind="choice",
                choices=("frame", "other"),
                default="frame",
                default_reason="the stricter case",
            ),
            INTENSITY,
            positive("column_depth", "Side of the column along the beam.", "mm", "h_c", False),
            positive(
                "room",
                "Straight length that the joint offers: from the face of the column to the inside of its outer bars, or from the underside of the beam to the bars at its top.",
                "mm",
                "l_r",
                False,
            ),
            positive("beam_width", "Width of the web of the beam, for place top_corner.", "mm", "b_b", False),
            positive("effective_depth", "Effective depth of the beam.", "mm", "h_0", False),
            positive("beam_steel", "Bars at the top of the beam, for place top_corner.", "mm**2", "A_s", False),
        ),
        outputs=(
            Output("straight_length", "Least length of a straight bar in the joint.", "mm", "l_s"),
            Output(
                "hook_length",
                "Least straight part of a bar with a hook or a head, with the bend or the head in it.",
                "mm",
                "l_h",
            ),
            Output("tail_length", "Least length after the bend, with the bend in it.", "mm", "l_t"),
            Output("straight_fits", "1 if a straight bar fits into the room, else 0.", "1", "k_s"),
            Output("hook_fits", "1 if a hook or a head fits, else 0.", "1", "k_h"),
            Output("largest_diameter", "Thickest beam bar through the joint.", "mm", "d_max"),
            Output("lap_around", "Lap that goes around the corner, from the underside of the beam.", "mm", "l_1"),
            Output("lap_straight", "Lap that runs down along the outer face, from the top.", "mm", "l_2"),
            Output(
                "cut_distance",
                "Distance between two cuts if the bars that go around exceed 1.2 % of the section.",
                "mm",
                "l_c",
            ),
            Output("bend_radius", "Least inner radius of the bend at the corner.", "mm", "r"),
            Output("most_steel", "Most steel at the top of the beam at this corner.", "mm**2", "A_max"),
            Output("basic_length", "Basic anchorage length, with the factor for earthquakes.", "mm", "l_abE"),
            Output("quake_factor", "Factor for earthquakes.", "1", "ζ_aE"),
        ),
        formulas=(
            "l_abE = ζ_aE·0.14·f_y/f_t·d, f_t at most that of C60",
            "ζ_aE = 1.15 for grades one and two, 1.05 for three, else 1.00",
            "l_s = max(ζ_a·l_abE, ζ_aE·200 mm), ζ_a = 1.1 for d > 25 mm, else 1.0; at the edge also l_s ≥ h_c/2 + 5·d",
            "beam bars: l_h = 0.4·l_abE, l_t = 15·d; column bars at the top: l_h = 0.5·l_abE, l_t = 12·d",
            "top corner: l_1 = 1.5·l_abE, l_2 = 1.7·l_abE, l_t = 8·d, l_c = 20·d, r = 6·d up to 25 mm, else 8·d",
            "A_max = 0.35·β_c·f_c·b_b·h_0/f_y",
            "through: d_max = h_c/25 for grade one in frames alone or at intensity 9, else h_c/20",
        ),
        assumptions=("The bars are ribbed and reach their full design strength at the face of the joint.",),
        limitations=(
            SCOPE,
            "A bar with a hook must reach the inside of the outer column bars, even if a shorter one were long enough.",
            "At the top corner at least 65 % of the outer column bars go into the beam. The others go to the inner face and 8·d down.",
            "Column bars at the top always go up to the top of the column.",
            "A bottom bar that does not reach its strength needs 12·d in a middle joint (9.3.5).",
            "Factors for coated or disturbed bars are in R-6403.",
        ),
        sources=(
            gb50010("9.3.4 to 9.3.8", "Bars in joints without an earthquake."),
            gb50010("11.6.7, 11.1.7, Figure 11.6.7", "Bars in joints in an earthquake."),
            gb50010("8.3.1, 8.3.2", "Basic anchorage length."),
        ),
        related=(
            "mechanical/R-6403",
            "mechanical/C-1411",
            "mechanical/R-6002",
        ),
        formula=_formula,
    )
)
