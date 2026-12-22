"""mechanical/V-6002 — where to put the two saddles of a horizontal vessel."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v6001_saddle_moments import G, moments

CALC_ID = "mechanical/V-6002"

ZICK = Source(
    title="Zick, L. P., Stresses in large horizontal cylindrical pressure vessels on two saddle supports, "
    "Welding Journal Research Supplement, September 1951; beam statics",
    license_status="method_cited",
    note="The moments come from the beam model of mechanical/V-6001. The balanced position is the saddle distance "
    "at which the moment over the saddle equals the moment at mid-span, found numerically; for a plain beam "
    "with overhangs it is 0.207 of the length. The rule that a head stiffens the shell over the saddle when "
    "the saddle is within half a shell radius of the tangent line, and that saddles are kept within 0.2 L, is "
    "the common statement of Zick's recommendation, found on 2026-12-22 in a public design guide "
    "(kezareng.com), which attributes the 0.2 L to Moss; the paper's wording was not read.",
)


def balanced_distance(q: float, length: float, r: float, h: float) -> float:
    """Saddle distance from the tangent line at which the saddle and mid-span moments are equal."""

    def gap(a: float) -> float:
        m = moments(q, length, a, r, h)
        return m["saddle"] - m["midspan"]

    low, high = 0.0, length / 2.0
    for _ in range(80):
        mid = (low + high) / 2.0
        if gap(mid) > 0.0:
            high = mid
        else:
            low = mid
    return (low + high) / 2.0


def _formula(v, ctx):
    length = v["tangent_length"]
    r = v["shell_diameter"] / 2000.0
    h = v["head_depth"] / 1000.0
    q = v["total_mass"] * G / 2.0
    if r / 2.0 >= length / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the tangent length ({length:g} m) is not longer than "
            f"the shell radius ({r:g} m).",
            hint="This is for long horizontal vessels; a vessel this short is not a beam on two saddles.",
        )
    a = balanced_distance(q, length, r, h)
    balanced = moments(q, length, a, r, h)
    near = moments(q, length, r / 2.0, r, h)
    if a > 0.2 * length:
        ctx.warn(
            "balanced_beyond_usual_limit",
            f"The balanced position is {a / length:.3f} L from the tangent line, beyond the usual limit of 0.2 L.",
        )
    if r / 2.0 > 0.2 * length:
        ctx.warn(
            "short_vessel",
            "Half the shell radius is more than 0.2 L: in a vessel this short the heads stiffen the whole "
            "shell and the saddle position is set by layout.",
        )
    return {
        "balanced_distance": a,
        "balanced_ratio": a / length,
        "balanced_moment": balanced["saddle"] / 1e3,
        "stiffened_distance": r / 2.0,
        "stiffened_saddle_moment": near["saddle"] / 1e3,
        "stiffened_midspan_moment": near["midspan"] / 1e3,
        "midspan_moment_ratio": near["midspan"] / balanced["midspan"],
    }


def _len(name: str, text: str, unit: str, symbol: str, zero: bool = False) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=not zero)


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal vessel: choosing the saddle position",
        version="1.0.0",
        summary=(
            "Saddle distance from the tangent line that makes the bending moment over the saddles equal to the "
            "moment at mid-span, and the moments with the saddles close to the heads (half a shell radius), so "
            "that the two usual positions of the saddles of a horizontal vessel can be compared."
        ),
        keywords=(
            "saddle position",
            "saddle location",
            "horizontal vessel",
            "Zick analysis",
            "saddle spacing",
            "optimum saddle distance",
            "鞍座位置",
            "鞍座间距",
            "卧式容器",
            "鞍座布置",
            "卧罐",
        ),
        inputs=(
            Param(
                "total_mass",
                "Mass of the vessel with its contents (operating, or full of water for the test case).",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _len("tangent_length", "Length of the shell between the tangent lines of the heads.", "m", "L"),
            _len("shell_diameter", "Mean diameter of the shell.", "mm", "D"),
            _len(
                "head_depth",
                "Depth of the head from the tangent line (a quarter of the diameter for a 2:1 ellipsoidal "
                "head, half the diameter for a hemisphere, 0 for a flat end).",
                "mm",
                "H",
                zero=True,
            ),
        ),
        outputs=(
            Output(
                "balanced_distance",
                "Saddle distance from the tangent line with equal moments over the saddle and at mid-span.",
                "m",
                "A_b",
            ),
            Output("balanced_ratio", "Balanced distance over the tangent length.", "1", "A_b/L"),
            Output("balanced_moment", "Bending moment at the balanced position.", "kN*m", "M_b"),
            Output("stiffened_distance", "Half the shell radius, the limit for stiffening by the head.", "m", "A_h"),
            Output("stiffened_saddle_moment", "Moment over the saddle with the saddle at A_h.", "kN*m", "M_1"),
            Output("stiffened_midspan_moment", "Moment at mid-span with the saddle at A_h.", "kN*m", "M_2"),
            Output(
                "midspan_moment_ratio",
                "Mid-span moment with the saddles at A_h over the balanced moment.",
                "1",
                "M_2/M_b",
                intermediate=True,
            ),
        ),
        formulas=(
            "M_1(A_b) = M_2(A_b)   (solved for A_b with the moments of mechanical/V-6001)",
            "A_h = R/2",
        ),
        assumptions=(
            "Two saddles placed symmetrically; the weight of vessel and contents spread evenly over the "
            "equivalent length L + 4H/3; saddle reactions taken as point loads.",
            "R is the shell radius D/2.",
        ),
        limitations=(
            "Thin-walled, large vessels are usually better with the saddles at A_h or closer, where the head "
            "keeps the shell round and the stresses at the saddle are lower although the mid-span moment is "
            "higher; thick-walled vessels can use the balanced position. The choice needs the stress check "
            "at the saddle, which is not part of this calculation.",
            "No wind, seismic or piping loads, no more than two saddles, no heavy local masses.",
        ),
        sources=(ZICK,),
        related=("mechanical/V-6001", "mechanical/V-6010", "mechanical/V-1012"),
        formula=_formula,
    )
)
