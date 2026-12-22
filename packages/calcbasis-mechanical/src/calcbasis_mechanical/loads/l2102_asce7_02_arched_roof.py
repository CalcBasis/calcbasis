"""mechanical/L-2102 — external pressure coefficients of arched roofs, ASCE 7-02 Figure 6-8."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2102"


def windward_quarter(ratio, from_ground):
    """C_p of the windward quarter, and the second value where the figure asks for one."""
    if from_ground:
        return 1.4 * ratio, None
    if ratio < 0.2:
        return -0.9, None
    main = 1.5 * ratio - 0.3 if ratio < 0.3 else 2.75 * ratio - 0.7
    return main, 6.0 * ratio - 2.1 if ratio <= 0.3 else None


def _formula(v, ctx):
    warn_edition(ctx)
    r = v["rise"] / v["span"]
    if r > 0.6 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rise is {r:.3g} of the span; Figure 6-8 ends at 0.6.",
            hint="Use wind tunnel results for a higher arch.",
        )
    main, second = windward_quarter(r, v["springing"] == "ground_level")
    qg = v["velocity_pressure"] * v["gust_factor"]
    out = {
        "rise_ratio": r,
        "windward_coefficient": main,
        "center_coefficient": -0.7 - r,
        "leeward_coefficient": -0.5,
        "windward_pressure": qg * main,
        "center_pressure": qg * (-0.7 - r),
        "leeward_pressure": qg * -0.5,
    }
    if second is not None:
        ctx.warn(
            "second_case", "For a rise of 0.2 to 0.3 of the span, check the windward quarter with both coefficients."
        )
        out["windward_coefficient_alternate"] = second
        out["windward_pressure_alternate"] = qg * second
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind pressure on arched roofs, main frame (ASCE 7-02)",
        version="1.0.0",
        summary="External pressure coefficients and pressures of the windward quarter, centre half and leeward quarter of an arched roof on walls or springing from the ground, to ASCE 7-02 Figure 6-8.",
        keywords=(
            "ASCE 7-02",
            "arched roof wind",
            "barrel vault",
            "rise to span ratio",
            "quonset",
            "external pressure coefficient arch",
            "美标风荷载",
            "拱形屋面风压",
            "矢跨比",
            "拱棚",
        ),
        inputs=(
            Param(
                "springing",
                "Where the arch starts: on an elevated structure such as walls, or at ground level.",
                kind="choice",
                choices=("elevated_structure", "ground_level"),
            ),
            Param("rise", "Rise of the arch.", unit="m", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param("span", "Span of the arch.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "velocity_pressure",
                "Velocity pressure at the mean roof height (mechanical/L-2007).",
                unit="kN/m^2",
                symbol="q_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gust_factor",
                "Gust effect factor (mechanical/L-2008 or L-2009).",
                symbol="G",
                default=0.85,
                default_reason="Value of 6.5.8.1 for rigid structures.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("center_pressure", "External pressure on the centre half.", "kN/m^2", "p_c"),
            Output("windward_pressure", "External pressure on the windward quarter.", "kN/m^2", "p_w"),
            Output(
                "windward_pressure_alternate",
                "External pressure on the windward quarter, second case.",
                "kN/m^2",
                "p_w2",
            ),
            Output("leeward_pressure", "External pressure on the leeward quarter.", "kN/m^2", "p_l"),
            Output("windward_coefficient", "External pressure coefficient of the windward quarter.", "1", "C_p,w"),
            Output(
                "windward_coefficient_alternate",
                "Second coefficient of the windward quarter, for a rise of 0.2 to 0.3 of the span.",
                "1",
                "C_p,w2",
            ),
            Output("center_coefficient", "External pressure coefficient of the centre half.", "1", "C_p,c"),
            Output("leeward_coefficient", "External pressure coefficient of the leeward quarter.", "1", "C_p,l"),
            Output("rise_ratio", "Rise-to-span ratio.", "1", "r"),
        ),
        formulas=(
            "r = f/L",
            "elevated: C_p,w = −0.9 (r < 0.2), 1.5 r − 0.3 (0.2 ≤ r < 0.3), 2.75 r − 0.7 (0.3 ≤ r ≤ 0.6)",
            "0.2 ≤ r ≤ 0.3: also C_p,w = 6 r − 2.1",
            "from the ground: C_p,w = 1.4 r",
            "C_p,c = −0.7 − r, C_p,l = −0.5",
            "p = q_h G C_p",
        ),
        assumptions=("The wind blows across the arch. The coefficients are averages for the main frame.",),
        limitations=(
            "For wind along the axis of the arch use mechanical/L-2101 with wind along the ridge.",
            "Internal pressure is not included; add it with mechanical/L-2012.",
            "Domes and cladding are not covered.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.5.11.2, 6.5.12.2, Figure 6-8", "Coefficients of arched roofs as functions of the rise-to-span ratio."
            ),
        ),
        related=(
            "mechanical/L-2101",
            "mechanical/L-2007",
            "mechanical/L-2012",
        ),
        formula=_formula,
    )
)
