"""mechanical/N-5008 — fresh air of an air system with several zones."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50189_WATER, MEASURES_WATER, scope_error

CALC_ID = "mechanical/N-5008"


def _formula(v, ctx):
    zones = v["zones"]
    for zone in zones:
        if zone["fresh_flow"] > zone["supply_flow"] * (1.0 + 1e-9):
            raise scope_error(
                CALC_ID, "a zone needs more fresh air than it gets supply air.", "Raise the supply_flow of that zone."
            )
    supply, need = sum(z["supply_flow"] for z in zones), sum(z["fresh_flow"] for z in zones)
    if need <= 0.0:
        raise scope_error(CALC_ID, "no zone needs fresh air.", "Give fresh_flow for the zones with persons.")
    simple, critical = need / supply, max(z["fresh_flow"] / z["supply_flow"] for z in zones)
    share = simple / (1.0 + simple - critical)
    if critical > 0.7:
        ctx.warn("critical_zone", "One zone asks for more than 70 % fresh air. Consider its own fresh air system.")
    return {
        "fresh_flow": share * supply,
        "fresh_share": share,
        "sum_share": simple,
        "critical_share": critical,
        "supply_flow": supply,
        "saving": max(0.0, critical - share) * supply,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fresh air of an all-air system that serves zones with different needs",
        version="1.0.0",
        summary=(
            "Share of fresh air of an air conditioning system that supplies several zones with return air, so "
            "that the zone with the greatest need gets enough without giving its share to all."
        ),
        keywords=(
            "multiple zone fresh air",
            "critical zone",
            "outdoor air fraction",
            "ventilation of several zones",
            "fresh air ratio correction",
            "system outdoor air",
            "新风比修正",
            "多空调区新风量",
            "系统新风比",
            "最不利房间新风比",
            "全空气系统新风",
        ),
        inputs=(
            Param(
                "zones",
                "Zones that the system supplies.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "supply_flow",
                        "Supply air of the zone.",
                        unit="m**3/h",
                        symbol="V_si",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("fresh_flow", "Fresh air that the zone needs.", unit="m**3/h", symbol="V_oi", hard_min=0.0),
                ),
            ),
        ),
        outputs=(
            Output("fresh_flow", "Fresh air of the system.", "m**3/h", "V_ot"),
            Output("fresh_share", "Share of fresh air in the supply air.", "1", "Y"),
            Output("sum_share", "Share if the needs are only added.", "1", "X"),
            Output("critical_share", "Share that the zone with the greatest need asks for.", "1", "Z"),
            Output("supply_flow", "Supply air of the system.", "m**3/h", "V_st"),
            Output(
                "saving", "Fresh air saved against giving all zones the share of the critical one.", "m**3/h", "V_sv"
            ),
        ),
        formulas=(
            "V_st = Σ V_si, X = Σ V_oi/V_st",
            "Z = max(V_oi/V_si)",
            "Y = X/(1 + X − Z)",
            "V_ot = Y·V_st",
            "V_sv = (Z − Y)·V_st",
        ),
        assumptions=(
            "The return air of all zones is mixed. The fresh air that a zone does not use comes back with it.",
            "The air in each zone is well mixed.",
        ),
        limitations=(
            (
                "The highest need of one zone rules the system. A local return, more supply air or its own fresh air "
                "for that zone can lower the total."
            ),
            "Air that a fan box draws from the room, or that moves from zone to zone, is not counted.",
            "A system with variable flow has to be checked at its smallest supply air too.",
        ),
        sources=(
            GB_50189_WATER,
            MEASURES_WATER,
        ),
        related=(
            "mechanical/N-1201",
            "mechanical/N-5004",
            "mechanical/N-5208",
        ),
        formula=_formula,
    )
)
