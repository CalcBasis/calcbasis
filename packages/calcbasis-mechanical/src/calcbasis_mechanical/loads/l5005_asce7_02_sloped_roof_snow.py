"""mechanical/L-5005 — sloped roof snow load, ASCE 7-02 7.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import SURFACES, THERMAL, asce7_02, slope_break, slope_factor, warn_edition

CALC_ID = "mechanical/L-5005"


def _formula(v, ctx):
    ventilated = v["ventilated"] == "yes"
    warm = THERMAL[v["thermal"]] <= 1.0
    out = {}
    if v["roof_form"] == "folded_sawtooth_barrel":
        cs = 1.0
    else:
        start = slope_break(v["thermal"], v["surface"], ventilated, v["r_value"])
        cs = slope_factor(v["slope"], start)
        out["break_angle"] = start
        if warm and v["surface"] == "slippery" and start > 5.0:
            ctx.warn(
                "insulation_too_low",
                "The slippery line of a warm roof needs R of at least 5.3 m²K/W, or 3.5 if ventilated; the line for other surfaces was used.",
            )
    if warm and v["r_value"] is not None and v["r_value"] < (3.5 if ventilated else 5.3):
        out["ice_dam_load"] = 2.0 * v["flat_roof_load"]
        ctx.warn(
            "ice_dams",
            "If this roof drains over its eaves, overhangs must also carry 2 p_f, with dead load only (7.4.5).",
        )
    out["slope_factor"] = cs
    out["sloped_roof_load"] = cs * v["flat_roof_load"]
    warn_edition(ctx)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sloped roof snow load and slope factor C_s (ASCE 7-02)",
        version="1.0.0",
        summary="Roof slope factor C_s for warm and cold roofs with slippery or other surfaces, the balanced snow load p_s = C_s p_f, and the ice dam load on overhanging eaves to ASCE 7-02.",
        keywords=(
            "ASCE 7-02",
            "roof slope factor Cs",
            "sloped roof snow load",
            "warm roof cold roof",
            "slippery surface",
            "ice dam eaves",
            "美标雪荷载",
            "坡屋面系数",
            "暖屋面冷屋面",
            "冰坝",
        ),
        inputs=(
            Param(
                "flat_roof_load",
                "Flat roof snow load (mechanical/L-5002).",
                unit="kN/m^2",
                symbol="p_f",
                hard_min=0.0,
                soft_max=15.0,
            ),
            Param("slope", "Roof slope at the point considered.", unit="deg", symbol="θ", hard_min=0.0, hard_max=90.0),
            Param(
                "thermal",
                "Thermal condition (Table 7-3): C_t 1.0, 1.1, 1.2 or 0.85.",
                kind="choice",
                choices=tuple(THERMAL),
            ),
            Param(
                "surface",
                "slippery: unobstructed metal, slate, glass or smooth membrane with room below for the sliding snow; other: shingles, aggregate, obstructed.",
                kind="choice",
                choices=SURFACES,
            ),
            Param(
                "ventilated",
                "Warm roof ventilated from eaves to ridge below the roof surface.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Unventilated roof, on the safe side.",
            ),
            Param(
                "r_value",
                "Thermal resistance of a warm roof; the slippery line needs at least 5.3 (unventilated) or 3.5 (ventilated).",
                unit="m^2*K/W",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roof_form",
                "folded_sawtooth_barrel: multiple folded plate, sawtooth or barrel vault, with C_s = 1.",
                kind="choice",
                choices=("sloped", "folded_sawtooth_barrel"),
                default="sloped",
                default_reason="Ordinary sloped or curved roof.",
            ),
        ),
        outputs=(
            Output("sloped_roof_load", "Balanced snow load on the horizontal projection.", "kN/m^2", "p_s"),
            Output("slope_factor", "Roof slope factor.", "1", "C_s"),
            Output("break_angle", "Slope up to which C_s = 1.", "deg", "θ_1"),
            Output("ice_dam_load", "Load on overhanging eaves of poorly insulated warm roofs.", "kN/m^2", "p_ice"),
        ),
        formulas=(
            "C_s = 1 for θ ≤ θ_1; C_s = 1 − (θ − θ_1)/(70° − θ_1); C_s = 0 from 70°",
            "C_t ≤ 1.0: θ_1 = 5° (slippery, R sufficient) or 30°; C_t = 1.1: 10° or 37.5°; C_t = 1.2: 15° or 45°",
            "p_s = C_s p_f",
            "p_ice = 2 p_f",
        ),
        assumptions=(
            "Loads act on the horizontal projection of the roof.",
            "The equations are those of commentary C7.4 for the lines of Figure 7-2.",
        ),
        limitations=(
            "Sliding snow needs room below the eaves; otherwise choose the other surface.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
            "Asphalt and wood shingles do not count as slippery.",
        ),
        sources=(
            asce7_02(
                "7.4, 7.4.1 to 7.4.5, Figure 7-2; commentary C7.4",
                "Slope factors of warm and cold roofs, and the load for ice dams on eaves.",
            ),
        ),
        related=(
            "mechanical/L-5002",
            "mechanical/L-5008",
            "mechanical/L-5009",
        ),
        formula=_formula,
    )
)
