"""mechanical/Z-4211 — remaining life of a conveyor belt from its cover wear."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import COVER_WEAR

CALC_ID = "mechanical/Z-4211"


def _formula(v, ctx):
    new, now, least = v["new_thickness"], v["measured_thickness"], v["least_thickness"]
    lost = new - now
    if lost <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: no wear was measured.", hint="Measure again after more tonnes.")
    if least >= new:
        raise CalcError("invalid_value", f"{CALC_ID}: least_thickness is not below the new cover.", hint="Check both.")
    per_tonne = lost / v["carried_mass"]
    passes = 3600.0 * v["carried_mass"] * v["speed"] / (v["mass_flow"] * v["belt_length"])
    left = max(0.0, (now - least) / per_tonne)
    out = {
        "wear_rate": 1e6 * per_tonne,
        "mass_left": left,
        "years_left": left / v["yearly_mass"],
        "whole_mass": (new - least) / per_tonne,
        "passes": passes,
        "wear_per_pass": 1000.0 * lost / passes,
    }
    if now <= least:
        ctx.warn("replace_now", "The cover is already at or below the least thickness.")
    if v["other_length"] is not None:
        out["other_mass"] = out["whole_mass"] * v["other_flow"] * v["other_length"] / v["belt_length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Remaining life of a conveyor belt from its cover wear",
        version="1.0.0",
        summary="Wear rate of the top cover from two thicknesses and the tonnes between them, the tonnes and years left until the least cover, the depth lost per thousand passes, and the life of the same belt on another conveyor.",
        keywords=(
            "belt wear",
            "cover wear rate",
            "belt life",
            "replacement interval",
            "remaining life",
            "输送带寿命",
            "覆盖胶磨损",
            "更换周期",
            "剩余寿命",
            "磨损速率",
        ),
        inputs=(
            Param(
                "new_thickness",
                "Thickness of the cover when the measurements began.",
                unit="mm",
                symbol="t_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "measured_thickness",
                "Thickness measured now at the most worn place.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
            ),
            Param(
                "carried_mass",
                "Tonnes carried between the two.",
                unit="t",
                symbol="M_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_thickness",
                "Thickness at which the belt is to be replaced.",
                unit="mm",
                symbol="t_min",
                hard_min=0.0,
            ),
            Param(
                "yearly_mass",
                "Tonnes per year from now on.",
                unit="t",
                symbol="M_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_length",
                "Length of the endless belt.",
                unit="m",
                symbol="L_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "mass_flow", "Flow while the belt runs.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "other_length",
                "Endless length of another conveyor with the same belt and feed.",
                unit="m",
                symbol="L_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_flow",
                "Flow on it per belt speed, over that of this conveyor.",
                symbol="k_q",
                required=False,
                default=1.0,
                default_reason="equally loaded",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("wear_rate", "Depth lost per million tonnes.", "mm", "w"),
            Output("mass_left", "Tonnes left until the least thickness.", "t", "M_r"),
            Output("years_left", "Years left.", "1", "a_r"),
            Output("whole_mass", "Tonnes that the cover carries from new to the least thickness.", "t", "M_g"),
            Output("passes", "Passes of the belt so far.", "1", "n_B"),
            Output("wear_per_pass", "Depth lost per thousand passes.", "mm", "w_n"),
            Output("other_mass", "Tonnes that the same new cover would carry on the other conveyor.", "t", "M_2"),
        ),
        formulas=(
            "w = 10⁶·(t_0 − t_1)/M_1",
            "M_r = 10⁶·(t_1 − t_min)/w, a_r = M_r/M_a, M_g = 10⁶·(t_0 − t_min)/w",
            "n_B = 3600·M_1·v/(Q·L_B), w_n = 1000·(t_0 − t_1)/n_B",
            "M_2 = M_g·k_q·L_2/L_B",
        ),
        assumptions=(
            "The cover wears evenly with the tonnes carried.",
            "Most wear happens at the feed point, once per pass, so a belt twice as long lasts twice the tonnes.",
        ),
        limitations=(
            "Cuts, edge damage, ageing and splices end many belts before the cover is worn.",
            "Two readings give a trend with a large error if little has worn: repeat the measurement.",
        ),
        sources=(COVER_WEAR,),
        related=(
            "mechanical/Z-4207",
            "mechanical/Z-4203",
            "mechanical/Z-1102",
            "mechanical/Z-4010",
        ),
        formula=_formula,
    )
)
