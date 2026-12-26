"""mechanical/N-1209 — clean air delivery of filters in a ventilation system."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_461, scope_error

CALC_ID = "mechanical/N-1209"


def _formula(v, ctx):
    room, outside, limit = v["volume"], v["outdoor_level"], v["limit"]
    leak, fresh, back = v["leak_changes"], v["fresh_changes"], v["return_changes"]
    if leak + fresh <= 0.0:
        raise scope_error(CALC_ID, "the room gets no outdoor air.", "Give leak_changes or fresh_changes.")
    entering = v["source"] + room * (leak * v["penetration"] + fresh) * outside
    excess = entering - room * (leak + fresh) * limit
    out = {"unfiltered_level": entering / room / (leak + fresh), "excess": max(excess, 0.0)}
    if excess <= 0.0:
        ctx.warn("no_filter_needed", "The room stays below the limit without a filter.")
        excess = 0.0
    out["return_cadr"] = excess / limit
    names = [("return_efficiency", excess / limit, back)]
    if outside > 0.0 and fresh > 0.0:
        out["fresh_cadr"] = excess / outside
        names.append(("fresh_efficiency", excess / outside, fresh))
    if back + fresh > 0.0 and back * limit + fresh * outside > 0.0:
        out["supply_cadr"] = excess * (back + fresh) / (back * limit + fresh * outside)
        names.append(("supply_efficiency", out["supply_cadr"], back + fresh))
    possible = False
    for name, clean, changes in names:
        if changes > 0.0 and clean / (changes * room) <= 1.0:
            out[name] = clean / (changes * room)
            possible = True
    if not possible:
        ctx.warn("one_filter_not_enough", "No single position is enough. Filter more air or in several positions.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clean air delivery rate and filter efficiency by position: fresh, return or supply air (JGJ/T 461)",
        version="1.0.0",
        summary=(
            "Clean air that filters in the fresh air, in the return air or in the whole supply air must deliver "
            "to keep a pollutant in a room at its limit, the efficiency that this asks of each position, and "
            "which one needs the least."
        ),
        keywords=(
            "clean air delivery rate",
            "CADR ventilation system",
            "filter position",
            "PM2.5 filter efficiency",
            "return air filter",
            "supply air filter",
            "洁净空气量",
            "净化设备选型",
            "PM2.5过滤效率",
            "新风净化",
            "回风净化",
            "总送风净化",
        ),
        inputs=(
            Param("volume", "Volume of the room.", unit="m**3", symbol="V_r", hard_min=0.0, hard_min_exclusive=True),
            Param("outdoor_level", "Concentration outdoors.", unit="ug/m**3", symbol="C_o", hard_min=0.0),
            Param(
                "limit",
                "Concentration allowed in the room.",
                unit="ug/m**3",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "source",
                "Release of the pollutant in the room.",
                unit="ug/h",
                symbol="G",
                hard_min=0.0,
                default=0.0,
                default_reason="no source in the room",
            ),
            Param("leak_changes", "Air changes by leaks.", unit="1/h", symbol="a_l", hard_min=0.0),
            Param(
                "penetration",
                "Share of the pollutant that passes the leaks.",
                symbol="P_l",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="the gaps hold nothing back",
            ),
            Param("fresh_changes", "Air changes of the fresh air.", unit="1/h", symbol="a_o", hard_min=0.0),
            Param(
                "return_changes",
                "Air changes of the return air, or of an air cleaner.",
                unit="1/h",
                symbol="a_r",
                hard_min=0.0,
                default=0.0,
                default_reason="no return air",
            ),
        ),
        outputs=(
            Output("return_cadr", "Clean air of a filter in the return air, or of an air cleaner.", "m**3/h", "L_r"),
            Output("fresh_cadr", "Clean air of a filter in the fresh air.", "m**3/h", "L_o"),
            Output("supply_cadr", "Clean air of a filter in the whole supply air.", "m**3/h", "L_s"),
            Output("return_efficiency", "Efficiency needed in the return air.", "1", "η_r"),
            Output("fresh_efficiency", "Efficiency needed in the fresh air.", "1", "η_o"),
            Output("supply_efficiency", "Efficiency needed in the supply air.", "1", "η_s"),
            Output("unfiltered_level", "Concentration without any filter.", "ug/m**3", "C_e"),
            Output("excess", "Pollutant to be held back.", "ug/h", "E_x"),
        ),
        formulas=(
            "C_e = (G/V_r + a_l·P_l·C_o + a_o·C_o)/(a_l + a_o)",
            "E_x = G + V_r·(a_l·P_l + a_o)·C_o − V_r·(a_l + a_o)·C",
            "L_r = E_x/C, η_r = L_r/(a_r·V_r)",
            "L_o = E_x/C_o, η_o = L_o/(a_o·V_r)",
            "L_s = E_x·(a_r + a_o)/(a_r·C + a_o·C_o), η_s = L_s/[(a_r + a_o)·V_r]",
        ),
        assumptions=("Steady state in a well mixed room. Each result is for one filter position alone.",),
        limitations=(
            "An efficiency above 1 means that this position alone cannot do it; the efficiency is then left out.",
            "The efficiency is for the pollutant and its particle size at the real air flow.",
            (
                "Equation 3.8.2-4 of the standard is printed with the air changes of the leaks where its own "
                "derivation has those of the return air. The result follows the derivation."
            ),
            "For the course over time and for filters in several positions use mechanical/N-1204.",
        ),
        sources=(JGJ_461,),
        related=(
            "mechanical/N-1204",
            "mechanical/N-5110",
            "mechanical/N-1210",
        ),
        formula=_formula,
    )
)
