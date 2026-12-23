"""mechanical/C-4404 — Strip footing beam as an inverted continuous beam (GB 50007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._beam import AXIS, BEAM_LENGTH, COLUMNS, LINEAR, continuous_forces, largest, read_strip
from ._gb import SCOPE, gb50007, positive

CALC_ID = "mechanical/C-4404"


def _formula(v, ctx):
    strip = read_strip(v["beam_length"], v["columns"], CALC_ID)
    left, right = continuous_forces(strip)
    result = largest(strip, left, right, v["edge_factor"])
    held = [a[1] - b[1] for a, b in zip(left, right, strict=True)]
    result["unbalance"] = max(100.0 * abs(n - r) / n for n, r in zip(strip.loads, held, strict=True))
    spans = [b - a for a, b in zip(strip.places, strip.places[1:], strict=False)]
    result["needed_height"] = needed = 1000.0 * max(spans) / 6.0
    if v["beam_height"] is not None and v["beam_height"] < needed * (1.0 - 1e-9):
        ctx.warn(
            "beam_too_flexible",
            f"The method needs a beam of at least {needed:.4g} mm. Calculate it as a beam on elastic ground.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strip footing beam as an inverted continuous beam (GB 50007)",
        version="1.0.0",
        summary="Moments and shears of the beam of a strip footing below a row of columns, taken as a continuous beam on the columns with the soil reaction as its load, to GB 50007-2011, 8.3.2.",
        keywords=(
            "strip footing beam",
            "inverted continuous beam",
            "grade beam",
            "column strip foundation",
            "柱下条形基础",
            "倒梁法",
            "连续梁法",
            "基础梁内力",
            "GB 50007",
        ),
        inputs=(
            BEAM_LENGTH,
            COLUMNS,
            positive("beam_height", "Height of the beam, to check that it is stiff enough.", "mm", "h", False),
            Param(
                "edge_factor",
                "Factor on the moment in the end spans and at the first inner column.",
                unit="1",
                symbol="k_e",
                default=1.2,
                default_reason="GB 50007, 8.3.2, asks for 1.2",
                hard_min=1.0,
                hard_max=2.0,
                range_reason="the code gives 1.2",
            ),
        ),
        outputs=(
            Output("column_moment", "Largest moment at a column, with tension at the bottom.", "kN*m", "M_b"),
            Output("column_place", "Position of that column.", "m", "x_b"),
            Output("span_moment", "Largest moment in a span, with tension at the top.", "kN*m", "M_t"),
            Output("span_place", "Its distance from the left end.", "m", "x_t"),
            Output("shear", "Largest shear at a column.", "kN", "V"),
            Output("left_reaction", "Soil reaction per metre of beam at the left end.", "kN/m", "p_1"),
            Output("right_reaction", "The same at the right end.", "kN/m", "p_2"),
            Output(
                "unbalance",
                "Largest difference between a column load and the support reaction of the beam.",
                "percent",
                "δ",
            ),
            Output("needed_height", "Smallest height for this method, a sixth of the widest spacing.", "mm", "h_min"),
        ),
        formulas=(
            "p(x) = Σ N_i/L + 12·M_0·(x − L/2)/L³, M_0 = Σ (N_i·(x_i − L/2) + M_i)",
            "a·M_(i−1) + 2·(a + b)·M_i + b·M_(i+1) = T_a + T_b",
            "T_a = a³·(7·p_(i−1) + 8·p_i)/60, T_b = b³·(8·p_i + 7·p_(i+1))/60",
            "a, b: spans left and right of column i; a column moment makes a step in M",
            "end moments from the overhangs: M = ∫ p·(x_1 − t) dt",
            "end spans and first inner columns times k_e = 1.2",
            "δ = largest |N_i − R_i|/N_i, h_min = l/6",
        ),
        assumptions=(
            LINEAR,
            "The beam has the same stiffness everywhere, and the columns do not sink against each other.",
            AXIS,
        ),
        limitations=(
            SCOPE,
            "The reactions R_i of this model differ from the column loads. A large difference δ shows that the model fits badly; compare with mechanical/C-4405.",
            "Use it only on even ground, with a stiff building above and even loads. Otherwise calculate a beam on elastic ground.",
            "Bars, beam shear and flange are checked with mechanical/C-4408.",
        ),
        sources=(gb50007("8.3.1 and 8.3.2", "Beams of strip footings below columns."),),
        related=(
            "mechanical/C-4405",
            "mechanical/C-4408",
            "mechanical/C-4401",
            "mechanical/C-2008",
        ),
        formula=_formula,
    )
)
