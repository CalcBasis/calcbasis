"""mechanical/N-4108 — smoke exhaust system for several zones."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251, GB_55036

CALC_ID = "mechanical/N-4108"


def _formula(v, ctx):
    rows, high, pair = v["zones"], 0.0, 0.0
    before = None
    for row in rows:
        flow = row["flow"]
        if row["clear_height"] > 6.0:
            high, before = max(high, flow), None
            continue
        pair = max(pair, flow)
        if before is not None and before["compartment"] == row["compartment"]:
            pair = max(pair, before["flow"] + flow)
        before = row
    if v["fan_factor"] < 1.2:
        ctx.warn("fan_too_small", "GB 55036 asks for a fan with at least 1.2 times the calculated flow.")
    flow = max(high, pair)
    out = {"system_flow": flow, "fan_flow": v["fan_factor"] * flow}
    if high > 0.0:
        out["high_flow"] = high
    if pair > 0.0:
        out["pair_flow"] = pair
    if v["duct_speed"] is not None:
        out["duct_area"] = out["fan_flow"] / 3600.0 / v["duct_speed"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Smoke exhaust system for several zones: system flow and fan flow (GB 51251)",
        version="1.0.0",
        summary=(
            "Flow of a smoke exhaust system that serves several smoke zones after clause 4.6.4 of GB 51251, the "
            "largest single zone above 6 m or the largest pair of neighbours below, with the flow of the fan and "
            "the size of the main duct."
        ),
        keywords=(
            "combined smoke exhaust",
            "smoke exhaust fan flow",
            "adjacent smoke zones",
            "smoke exhaust duct size",
            "排烟系统风量",
            "多个防烟分区合并排烟",
            "相邻防烟分区排烟量之和",
            "排烟风机风量",
            "1.2倍",
        ),
        inputs=(
            Param(
                "zones",
                "Smoke zones of the system. Zones that follow each other with the same fire compartment number count as neighbours; repeat a zone if it has more than two neighbours.",
                kind="table",
                min_rows=1,
                max_rows=200,
                fields=(
                    Param(
                        "flow",
                        "Exhaust flow of the zone.",
                        unit="m**3/h",
                        symbol="V_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "clear_height",
                        "Clear height of the zone.",
                        unit="m",
                        symbol="H_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "compartment",
                        "Number of its fire compartment; a new number for each storey or compartment.",
                        symbol="k_j",
                        hard_min=1.0,
                        hard_max=1000.0,
                        whole=True,
                    ),
                ),
            ),
            Param(
                "fan_factor",
                "Fan flow over calculated flow.",
                symbol="k_f",
                hard_min=1.0,
                hard_max=2.0,
                default=1.2,
                default_reason="least value of GB 55036",
            ),
            Param(
                "duct_speed",
                "Speed in the main duct.",
                unit="m/s",
                symbol="v_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=20.0,
                range_reason="up to 20 m/s in metal ducts",
                required=False,
            ),
        ),
        outputs=(
            Output("system_flow", "Calculated flow of the system.", "m**3/h", "V_s"),
            Output("high_flow", "Largest zone above 6 m.", "m**3/h", "V_h"),
            Output("pair_flow", "Largest sum of two neighbours up to 6 m.", "m**3/h", "V_l"),
            Output("fan_flow", "Least flow of the fan.", "m**3/h", "V_f"),
            Output("duct_area", "Cross section of the main duct for the fan flow.", "m**2", "A_d"),
        ),
        formulas=(
            "V_h = max V_j of the zones above 6 m",
            (
                "V_l = max(V_j + V_(j+1)) of neighbours in one fire compartment up to 6 m, or a single zone without "
                "neighbour"
            ),
            "V_s = max(V_h, V_l)",
            "V_f = k_f·V_s",
            "A_d = V_f/(3600·v_d)",
        ),
        assumptions=(
            "Only one fire burns at a time. Up to 6 m the smoke of the zone on fire can reach one neighbour.",
        ),
        limitations=(
            "The flow of each zone already contains the least values of clause 4.6.3: see mechanical/N-4102.",
            "For a section of the duct enter only the zones behind it.",
            "The fan must reach its flow at the pressure of the most distant zone.",
        ),
        sources=(
            GB_51251,
            GB_55036,
        ),
        related=(
            "mechanical/N-4102",
            "mechanical/N-4107",
        ),
        formula=_formula,
    )
)
