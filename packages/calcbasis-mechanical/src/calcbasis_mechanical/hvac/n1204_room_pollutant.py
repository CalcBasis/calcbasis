"""mechanical/N-1204 — pollutant in a room with filters and air cleaner."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_461, missing, scope_error, share

CALC_ID = "mechanical/N-1204"


def _formula(v, ctx):
    volume, outdoor = v["volume"], v["outdoor_level"]
    supply = 1.0 - v["supply_efficiency"]
    fresh = (1.0 - v["fresh_efficiency"]) * supply
    back = (1.0 - v["return_efficiency"]) * supply
    gain = v["source"] / volume + (v["leak_changes"] * v["penetration"] + v["fresh_changes"] * fresh) * outdoor
    rate = v["leak_changes"] + v["fresh_changes"] + v["return_changes"] * (1.0 - back) + v["cleaner_flow"] / volume
    out = {"removal_rate": rate, "fresh_penetration": fresh, "return_penetration": back}
    start, time, limit = v["start_level"], v["duration"], v["limit"]
    steady = gain / rate if rate > 0.0 else None
    if steady is not None:
        out["steady_level"] = steady
    elif time is None:
        raise scope_error(CALC_ID, "nothing removes the pollutant, so no steady state exists.", "Give start and time.")
    if time is not None:
        if start is None:
            raise missing(CALC_ID, "the course needs the concentration at the start.", "Give start_level.")
        out["level"] = start + gain * time if steady is None else steady + (start - steady) * math.exp(-rate * time)
    if limit is not None:
        if limit > 0.0:
            out["missing_clean_air"] = max(volume * (gain / limit - rate), 0.0)
        if steady is None or steady > limit:
            ctx.warn("limit_not_kept", "In the long run the concentration stays above the limit.")
        if start is not None:
            if steady is None:
                if gain > 0.0 and start < limit:
                    out["time_to_limit"] = (limit - start) / gain
            elif (start - limit) * (limit - steady) > 0.0:
                out["time_to_limit"] = math.log((start - steady) / (limit - steady)) / rate
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pollutant in a room: fresh air, leaks, filters and air cleaner (JGJ/T 461)",
        version="1.0.0",
        summary=(
            "Concentration of fine dust or a gas in a room from sources inside, fresh air through filters, leaks, "
            "filtered return air and an air cleaner: steady value, course with time, time to reach a limit, and "
            "the clean air that is still missing."
        ),
        keywords=(
            "PM2.5 indoor concentration",
            "air cleaner CADR",
            "ventilation decay",
            "purge time",
            "formaldehyde ventilation",
            "indoor pollutant mass balance",
            "室内PM2.5",
            "污染物浓度衰减",
            "空气净化器",
            "洁净空气量",
            "新风净化",
            "甲醛通风",
        ),
        inputs=(
            Param(
                "volume", "Volume of air in the room.", unit="m**3", symbol="V_r", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "source",
                "Pollutant set free in the room.",
                unit="ug/h",
                symbol="G",
                hard_min=0.0,
                default=0.0,
                default_reason="no source inside",
            ),
            Param("outdoor_level", "Concentration outdoors.", unit="ug/m**3", symbol="C_o", hard_min=0.0),
            Param(
                "leak_changes",
                "Air changes by leaks.",
                unit="1/h",
                symbol="a_l",
                hard_min=0.0,
                default=0.0,
                default_reason="tight room",
            ),
            share(
                "penetration",
                "Share of the pollutant that passes the cracks: 0.6 to 0.9 for PM2.5, 1 for gases.",
                "P_l",
                default=1.0,
                default_reason="nothing held back",
            ),
            Param(
                "fresh_changes",
                "Air changes by fresh air of the ventilation.",
                unit="1/h",
                symbol="a_o",
                hard_min=0.0,
                default=0.0,
                default_reason="no mechanical fresh air",
            ),
            share(
                "fresh_efficiency",
                "Efficiency of the filter in the fresh air.",
                "η_o",
                default=0.0,
                default_reason="no filter",
            ),
            Param(
                "return_changes",
                "Air changes by return air through the air handling unit.",
                unit="1/h",
                symbol="a_r",
                hard_min=0.0,
                default=0.0,
                default_reason="no return air",
            ),
            share(
                "return_efficiency",
                "Efficiency of the filter in the return air.",
                "η_r",
                default=0.0,
                default_reason="no filter",
            ),
            share(
                "supply_efficiency",
                "Efficiency of the filter in the supply air, for fresh and return air together.",
                "η_s",
                default=0.0,
                default_reason="no filter",
            ),
            Param(
                "cleaner_flow",
                "Clean air delivery rate of an air cleaner in the room: flow times efficiency.",
                unit="m**3/h",
                symbol="Q_c",
                hard_min=0.0,
                default=0.0,
                default_reason="no air cleaner",
            ),
            Param(
                "start_level", "Concentration at the start.", unit="ug/m**3", symbol="C_s", hard_min=0.0, required=False
            ),
            Param("duration", "Time after the start.", unit="h", symbol="t_d", hard_min=0.0, required=False),
            Param(
                "limit",
                "Concentration to be reached or kept.",
                unit="ug/m**3",
                symbol="C_l",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("steady_level", "Concentration after a long time.", "ug/m**3", "C_e"),
            Output("removal_rate", "Air changes that act on the pollutant, all ways together.", "1/h", "k"),
            Output("fresh_penetration", "Share that passes the filters with the fresh air.", "1", "P_eo"),
            Output("return_penetration", "Share that passes the filters with the return air.", "1", "P_er"),
            Output("level", "Concentration after the given time.", "ug/m**3", "C_t"),
            Output("time_to_limit", "Time until the limit is reached.", "h", "t_l"),
            Output("missing_clean_air", "Clean air still needed to keep the limit in the long run.", "m**3/h", "Q_x"),
        ),
        formulas=(
            "P_eo = (1 − η_o)·(1 − η_s), P_er = (1 − η_r)·(1 − η_s)",
            "S = G/V_r + a_l·P_l·C_o + a_o·P_eo·C_o",
            "k = a_l + a_o + a_r·(1 − P_er) + Q_c/V_r",
            "C_e = S/k",
            "C_t = C_e + (C_s − C_e)·exp(−k·t_d)",
            "t_l = ln[(C_s − C_e)/(C_l − C_e)]/k",
            "Q_x = V_r·(S/C_l − k)",
        ),
        assumptions=(
            "The air in the room is fully mixed.",
            "Nothing settles on surfaces and nothing reacts; for fine dust this is on the safe side.",
            "The clean air delivery rate stands for the flow of the cleaner times its efficiency.",
        ),
        limitations=(
            (
                "Sources from materials get weaker with time and rise with temperature; the calculation holds them "
                "constant."
            ),
            "Filters lose or gain efficiency in use. Use the efficiency for the pollutant in question.",
            "An air cleaner for dust does not take up gases unless it has a filter for them.",
        ),
        sources=(JGJ_461,),
        related=(
            "mechanical/N-5110",
            "mechanical/N-1203",
        ),
        formula=_formula,
    )
)
