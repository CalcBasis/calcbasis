"""mechanical/L-6201 — seismic load effects with vertical part and overstrength, ASCE 7-02 9.5.2.7."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6201"


def _formula(v, ctx):
    warn_edition(ctx)
    vertical = 0.2 * v["s_ds"] * v["dead_effect"]
    if v["s_ds"] <= 0.125:
        ctx.warn("vertical_optional", "The vertical part 0.2 S_DS D may be left out, because S_DS is not above 0.125.")
    horizontal = v["redundancy_factor"] * v["horizontal_effect"]
    out = {
        "effect_adding": horizontal + vertical,
        "effect_counteracting": horizontal - vertical,
        "horizontal_effect_design": horizontal,
        "vertical_effect": vertical,
    }
    if v["overstrength_factor"] is not None:
        special = v["overstrength_factor"] * v["horizontal_effect"]
        if v["capacity_limit"] is not None:
            special = min(special, v["capacity_limit"])
        out |= {
            "special_horizontal": special,
            "special_adding": special + vertical,
            "special_counteracting": special - vertical,
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic load effect E, with overstrength (ASCE 7-02)",
        version="1.0.0",
        summary="Seismic load effect E = ρ Q_E ± 0.2 S_DS D for the load combinations of ASCE 7-02, and the special seismic load with the overstrength factor Ω_0.",
        keywords=(
            "ASCE 7-02",
            "seismic load effect E",
            "redundancy factor rho",
            "vertical seismic effect 0.2 SDS D",
            "overstrength factor omega",
            "special seismic load",
            "美标地震",
            "地震作用效应",
            "竖向地震效应",
            "超强系数",
        ),
        inputs=(
            Param(
                "horizontal_effect",
                "Effect of the horizontal seismic forces, as axial force, without sign.",
                unit="kN",
                symbol="Q_E",
                hard_min=0.0,
            ),
            Param("dead_effect", "Effect of dead load, in the same member.", unit="kN", symbol="D", hard_min=0.0),
            Param(
                "s_ds",
                "Design spectral acceleration at short periods, in g (mechanical/L-6004).",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "redundancy_factor", "Reliability factor (mechanical/L-6203).", symbol="ρ", hard_min=1.0, hard_max=1.5
            ),
            Param(
                "overstrength_factor",
                "Overstrength factor of the system, from Table 9.5.2.2.",
                symbol="Ω_0",
                required=False,
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "capacity_limit",
                "Largest force that the other members can transfer to the member.",
                unit="kN",
                symbol="Q_cap",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effect_adding", "Seismic effect that adds to gravity load.", "kN", "E_+"),
            Output(
                "effect_counteracting", "Seismic effect for the combination in which dead load resists.", "kN", "E_-"
            ),
            Output("horizontal_effect_design", "Horizontal part.", "kN", "ρ Q_E"),
            Output("vertical_effect", "Vertical part.", "kN", "E_v"),
            Output("special_horizontal", "Horizontal part of the special seismic load.", "kN", "E_mh"),
            Output("special_adding", "Special seismic load that adds to gravity load.", "kN", "E_m+"),
            Output(
                "special_counteracting",
                "Special seismic load for the combination in which dead load resists.",
                "kN",
                "E_m-",
            ),
        ),
        formulas=(
            "E = ρ Q_E + 0.2 S_DS D (combination 5 of 2.3.2)",
            "E = ρ Q_E − 0.2 S_DS D (combination 7 of 2.3.2)",
            "special: E = Ω_0 Q_E ± 0.2 S_DS D, Ω_0 Q_E not more than the capacity of other members",
        ),
        assumptions=("The effects are axial forces here; the same equations hold for moments and shears.",),
        limitations=(
            "In the second equation the standard prints a minus sign: E then enters a combination in which the seismic effect acts against 0.9 D. Keep track of the direction of each part.",
            "For foundation overturning the vertical part may be left out of the second equation.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.5.2.7, 9.5.2.7.1, Eq. 9.5.2.7-1 to 9.5.2.7.1-2", "Seismic load effects and special seismic load."
            ),
        ),
        related=(
            "mechanical/L-6203",
            "mechanical/L-6004",
        ),
        formula=_formula,
    )
)
