"""mechanical/R-4003 — Effective length of a concrete column (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-4003"
# across the hall, along the hall with bracing, along the hall without
HALL = {
    "hall_one_span": (1.5, 1.0, 1.2),
    "hall_more_spans": (1.25, 1.0, 1.2),
    "crane_upper": (2.0, 1.25, 1.5),
    "crane_lower": (1.0, 0.8, 1.0),
    "open_runway": (2.0, 1.0, None),
}
FRAME = {("cast", "yes"): 1.0, ("cast", "no"): 1.25, ("precast", "yes"): 1.25, ("precast", "no"): 1.5}


def _formula(v, ctx):
    kind, height = v["kind"], v["height"]
    if kind == "frame":
        factor = FRAME[v["floor"], v["ground_storey"]]
    else:
        place = ("across", "along_braced", "along_free").index(v["direction"])
        factor = HALL[kind][place]
        if factor is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the code has no value for an open runway without bracing along it.",
                hint="Brace the runway along its length.",
            )
        if kind == "crane_upper" and place == 0:
            if v["lower_height"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the upper part of a crane column needs lower_height.",
                    hint="Height from the footing to the underside of the crane beam.",
                )
            if height / v["lower_height"] < 0.3 * (1.0 - 1e-12):
                factor = 2.5
    result = {"effective_length": factor * height, "factor": factor}
    if v["side"] is not None:
        result["slenderness"] = factor * height * 1000.0 / v["side"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Effective length of a concrete column (GB/T 50010)",
        version="1.0.0",
        summary="Effective length of columns in concrete frames, in single-storey halls with and without cranes, and of open crane runways, to GB/T 50010, 6.2.20.",
        keywords=(
            "effective length",
            "buckling length",
            "frame column",
            "crane column",
            "industrial hall",
            "计算长度",
            "框架柱",
            "排架柱",
            "吊车柱",
            "上柱",
            "下柱",
            "GB 50010",
        ),
        inputs=(
            Param(
                "kind",
                "frame: column of a frame with stiff joints. hall_one_span, hall_more_spans: column of a hall without a crane. crane_upper, crane_lower: part of a hall column above and below the crane beam. open_runway: column of an open crane runway or a trestle.",
                kind="choice",
                choices=("frame", "hall_one_span", "hall_more_spans", "crane_upper", "crane_lower", "open_runway"),
            ),
            positive(
                "height",
                "Frame: height of the storey, for the ground storey from the top of the footing. Hall without a crane: whole height. Crane column: height of the part, for the lower part and the runway up to the crane beam.",
                "m",
                "H",
            ),
            Param(
                "floor",
                "Frame: floors cast in place or precast.",
                kind="choice",
                choices=("cast", "precast"),
                default="cast",
                default_reason="the usual floor",
            ),
            Param(
                "ground_storey",
                "Frame: yes for the ground storey.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most storeys lie above it",
            ),
            Param(
                "direction",
                "Hall: across the hall, or along it with bracing between the columns, or along it without.",
                kind="choice",
                choices=("across", "along_braced", "along_free"),
                default="across",
                default_reason="the plane of the hall frame",
            ),
            positive("lower_height", "Height of the part below the crane beam, for crane_upper.", "m", "H_l", False),
            positive("side", "Side of the column in this direction, for the slenderness.", "mm", "b", False),
        ),
        outputs=(
            Output("effective_length", "Effective length.", "m", "l_0"),
            Output("factor", "Factor on the height.", "1", "k_l"),
            Output("slenderness", "Effective length over the side.", "1", "r_l"),
        ),
        formulas=(
            "l_0 = k_l·H, r_l = l_0/b",
            "frame, cast floors: k_l = 1.0 in the ground storey, 1.25 above; precast floors: 1.25 and 1.5",
            "hall without a crane: k_l = 1.5 across one span, 1.25 across more spans; along the hall 1.0 with bracing, 1.2 without",
            "above the crane beam: k_l = 2.0 across (2.5 for H/H_l < 0.3), 1.25 along with bracing, 1.5 without",
            "below the crane beam: k_l = 1.0 across, 0.8 along with bracing, 1.0 without",
            "open runway: k_l = 2.0 across, 1.0 along with bracing",
        ),
        assumptions=("The roof of the hall is stiff in its own plane.",),
        limitations=(
            SCOPE,
            "For frames this length serves the buckling factor of R-4001 and the crack width. Moments from sway need R-4102.",
            "In a hall whose crane is not counted in the load, the lower part takes the values of a hall without a crane.",
        ),
        sources=(gb50010("6.2.20, Tables 6.2.20-1 and 6.2.20-2", "Effective lengths."),),
        related=(
            "mechanical/R-4001",
            "mechanical/R-4101",
            "mechanical/R-4102",
        ),
        formula=_formula,
    )
)
