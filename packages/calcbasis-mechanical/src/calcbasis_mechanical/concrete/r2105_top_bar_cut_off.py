"""mechanical/R-2105 — Where top bars at a beam support may end (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-2105"


def _formula(v, ctx):
    h0, d, la = v["effective_depth"], v["bar_diameter"], v["anchorage_length"]
    limit = 0.7 * CONCRETE[v["concrete"]][1] * v["width"] * h0
    high = v["shear"] * 1000.0 > limit * (1.0 + 1e-9)
    beyond = max(h0, 20.0 * d) if high else 20.0 * d
    used = 1.2 * la + (h0 if high else 0.0)
    end = max(used, v["gap"] + beyond)
    case = 2.0 if high else 1.0
    zone = v["tension_length"]
    if zone is not None:
        if zone <= v["gap"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: tension_length must be above gap.",
                hint="The moment is zero farther out than the section where the bar is no longer needed.",
            )
        if end < zone:
            case = 3.0
            beyond = max(1.3 * h0, 20.0 * d)
            used = 1.2 * la + 1.7 * h0
            end = max(used, v["gap"] + beyond)
    else:
        ctx.warn(
            "zero_moment_unknown",
            "Without tension_length it stays open whether the bar ends in the zone with tension at the top. There the longer lengths of case 3 count.",
        )
    return {
        "cut_off": end,
        "beyond_not_needed": beyond,
        "beyond_full_use": used,
        "case": case,
        "shear_limit": limit / 1000.0,
        "least_bend_start": h0 / 2.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Where top bars at a beam support may end (GB/T 50010)",
        version="1.0.0",
        summary="How far the top bars over the support of a concrete beam must reach before they may be cut or bent down, to GB/T 50010, 9.2.3 and 9.2.8.",
        keywords=(
            "bar cut-off",
            "curtailment",
            "top bars",
            "support moment",
            "beam detailing",
            "GB 50010",
            "钢筋截断",
            "支座负筋",
            "延伸长度",
            "充分利用截面",
            "不需要该钢筋的截面",
        ),
        inputs=(
            positive("shear", "Design shear force at the support.", "kN", "V"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("effective_depth", "Distance from the bottom to the centre of the top bars.", "mm", "h_0"),
            CONCRETE_GRADE,
            positive("bar_diameter", "Diameter of the bar that ends.", "mm", "d"),
            positive("anchorage_length", "Anchorage length l_a of this bar, for example from C-1411.", "mm", "l_a"),
            not_negative(
                "gap",
                "Distance from the section where the bar is fully used, mostly the face of the support, to the section where it is no longer needed.",
                "mm",
                "a",
            ),
            positive(
                "tension_length",
                "Distance from the section of full use to the point where the moment changes its sign.",
                "mm",
                "l_t",
                False,
            ),
        ),
        outputs=(
            Output("cut_off", "Distance from the section of full use to the end of the bar.", "mm", "l_d"),
            Output(
                "beyond_not_needed", "Least length beyond the section where the bar is no longer needed.", "mm", "l_1"
            ),
            Output("beyond_full_use", "Least length beyond the section of full use.", "mm", "l_2"),
            Output(
                "case",
                "Rule that counts: 1 for small shear, 2 for large shear, 3 if the bar would still end in the tension zone.",
                "1",
                "k",
            ),
            Output("shear_limit", "Shear force up to which case 1 counts.", "kN", "V_1"),
            Output(
                "least_bend_start", "Least distance from the section of full use to the start of a bend.", "mm", "l_b"
            ),
        ),
        formulas=(
            "V_1 = 0.7·f_t·b·h_0",
            "V ≤ V_1: l_1 = 20·d, l_2 = 1.2·l_a",
            "V > V_1: l_1 = max(h_0, 20·d), l_2 = 1.2·l_a + h_0",
            "still in the tension zone: l_1 = max(1.3·h_0, 20·d), l_2 = 1.2·l_a + 1.7·h_0",
            "l_d = max(l_2, a + l_1)",
            "l_b = h_0/2",
        ),
        assumptions=(
            "With these lengths the inclined section has enough bending strength without a check (6.3.9 and 6.3.10).",
        ),
        limitations=(
            SCOPE,
            "For beams. The code does not want bottom bars in the span to be cut at all (commentary to 9.2.3).",
            "Bundled bars, coated bars and earthquakes change the anchorage length. Enter the right one.",
            "A bent bar must also cross the middle of the beam height beyond the section where it is no longer needed.",
        ),
        sources=(
            gb50010("9.2.3", "Ends of top bars at supports."),
            gb50010("9.2.8", "Start of a bend."),
            gb50010("6.3.9 and 6.3.10", "Bending strength of the inclined section."),
        ),
        related=(
            "mechanical/R-2008",
            "mechanical/R-2103",
            "mechanical/C-1411",
        ),
        formula=_formula,
    )
)
