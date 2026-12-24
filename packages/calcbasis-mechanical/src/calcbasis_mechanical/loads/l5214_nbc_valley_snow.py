"""mechanical/L-5214 — snow in roof valleys, National Building Code of Canada 2025, 4.1.6.12."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._nbc_canada import nbc, warn_edition
from ._nbc_snow import GENERAL, GROUND, LOAD_FORMULA, LOW_NOTE, PLACE_NOTE, PLAN, RoofSnow, length

CALC_ID = "mechanical/L-5214"


def _formula(v, ctx):
    roof = RoofSnow(v)
    reach = v["valley_to_peak"]  # b/2
    warn_edition(ctx)
    out = {
        "uniform_load": roof.load(1.0, roof.covered),
        "basic_factor": roof.basic,
        "importance_factor": roof.importance,
    }
    out["uniform_line_load"] = out["uniform_load"] * reach
    if v["roof_angle"] <= 10.0:
        ctx.warn("no_valley_cases", "The slope is not above 10°: only the full and partial loads apply.")
        return out
    for case, width, high in (("two", reach / 2.0, 1.0), ("three", reach / 4.0, 1.5)):
        inner, outer = (roof.load(k / roof.basic, 1.0) for k in (high, 0.5))
        out |= {
            f"case_{case}_inner_load": inner,
            f"case_{case}_width": width,
            f"case_{case}_line_load": inner * width + outer * (reach - width),
        }
    out["outer_load"] = roof.load(0.5 / roof.basic, 1.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow in a roof valley (NBC Canada 2025)",
        version="1.0.0",
        summary="Uniform and non-uniform snow loads in the valley between two roof slopes in Canada, cases I, II and III of the National Building Code 2025, with the load per metre of valley.",
        keywords=(
            "NBCC 2025 roof valley snow",
            "valley snow load Canada",
            "multi-gable roof snow Canada",
            "加拿大天沟积雪",
            "加拿大多跨屋面雪荷载",
        ),
        inputs=(
            *GROUND,
            *PLAN,
            Param(
                "roof_angle",
                "Slope of the roof surface beside the valley.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=90.0,
            ),
            length("valley_to_peak", "Horizontal distance from the bottom of the valley to the peak.", "b/2"),
            *GENERAL,
        ),
        outputs=(
            Output("case_three_inner_load", "Case III: load beside the valley.", "kPa", "S_3"),
            Output("case_three_width", "Case III: width of that load from the valley.", "m", "b/8"),
            Output("case_two_inner_load", "Case II: load beside the valley.", "kPa", "S_2"),
            Output("case_two_width", "Case II: width of that load from the valley.", "m", "b/4"),
            Output("outer_load", "Cases II and III: load on the rest up to the peak.", "kPa", "S_o"),
            Output("uniform_load", "Case I: uniform load.", "kPa", "S_1"),
            Output("uniform_line_load", "Case I: load from valley to peak, per metre of valley.", "kN/m", "Q_1"),
            Output("case_two_line_load", "Case II: load from valley to peak, per metre.", "kN/m", "Q_2"),
            Output("case_three_line_load", "Case III: load from valley to peak, per metre.", "kN/m", "Q_3"),
            Output("basic_factor", "Basic roof snow load factor.", "1", "C_b"),
            Output("importance_factor", "Importance factor.", "1", "I_s"),
        ),
        formulas=(
            LOAD_FORMULA,
            "case II: C_a = 1/C_b for x ≤ b/4, 0.5/C_b up to b/2",
            "case III: C_a = 1.5/C_b for x ≤ b/8, 0.5/C_b up to b/2",
        ),
        assumptions=(
            "C_w and C_s are 1.0 in cases II and III. Case I uses C_s = 1.0 too and C_w of at least 1.0.",
            "Each side of the valley is calculated on its own.",
        ),
        limitations=(
            "The partial loading of 4.1.6.3 and drifts from higher roofs have to be checked separately.",
            LOW_NOTE,
            PLACE_NOTE,
        ),
        sources=(nbc("4.1.6.2, 4.1.6.12, Figure 4.1.6.12", "Snow in valleys of curved or sloped roofs."),),
        related=("mechanical/L-5207", "mechanical/L-5213", "mechanical/L-5211"),
        formula=_formula,
    )
)
