"""mechanical/N-2109 — cooling load of zones and system."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_LOADS, scope_error

CALC_ID = "mechanical/N-2109"


def _formula(v, ctx):
    zones: dict[int, dict[int, float]] = {}
    for row in v["loads"]:
        hours = zones.setdefault(int(row["zone"]), {})
        hours[int(row["hour"]) % 24] = hours.get(int(row["hour"]) % 24, 0.0) + row["load"]
    together: dict[int, float] = {}
    for hours in zones.values():
        for hour, load in hours.items():
            together[hour] = together.get(hour, 0.0) + load
    when = max(sorted(together), key=lambda hour: together[hour])
    peak, single = together[when], sum(max(hours.values()) for hours in zones.values())
    if peak <= 0.0:
        raise scope_error(CALC_ID, "no hour has a cooling load.", "Check the signs of the loads.")
    if len({frozenset(hours) for hours in zones.values()}) > 1:
        ctx.warn("hours_missing", "The zones have different hours: a missing hour counts as no load.")
    chosen = peak if v["control"] == "automatic" else single
    system = v["use_factor"] * chosen + v["fresh_air_load"] + v["reheat"] + v["extra"]
    out = {
        "system_load": system,
        "zone_load": chosen,
        "coincident_peak": peak,
        "peak_hour": when,
        "sum_of_peaks": single,
        "coincidence": peak / single,
        "zones": len(zones),
    }
    if v["floor_area"] is not None:
        out["load_per_area"] = 1000.0 * system / v["floor_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling load of zones, air system and chiller from hourly loads (GB 50736)",
        version="1.0.0",
        summary=(
            "Adds the hourly cooling loads of rooms, finds the hour of the peak and the load of the air system "
            "with or without control in the rooms, and adds fresh air, reheat and the heat of fans and pumps, "
            "after clauses 7.2.10 and 7.2.11 of GB 50736."
        ),
        keywords=(
            "peak cooling load",
            "coincident peak load",
            "block load",
            "sum of zone peaks",
            "system cooling load",
            "diversity of cooling loads",
            "冷负荷综合最大值",
            "逐时冷负荷累加",
            "空调系统冷负荷",
            "同时使用系数",
            "冷源负荷",
        ),
        inputs=(
            Param(
                "loads",
                "Loads by zone and hour. Several rows for the same zone and hour are added, such as walls, sun and persons.",
                kind="table",
                min_rows=1,
                max_rows=1000,
                fields=(
                    Param("zone", "Number of the zone.", symbol="i_z", hard_min=1.0, hard_max=100.0, whole=True),
                    Param("hour", "Hour of the day.", symbol="τ_h", hard_min=0.0, hard_max=24.0, whole=True),
                    Param("load", "Cooling load.", unit="kW", symbol="Q_j"),
                ),
            ),
            Param(
                "control",
                "automatic: the rooms have a control of temperature, the peak of the sum counts. none: the sum of the peaks counts.",
                kind="choice",
                choices=("automatic", "none"),
                default="automatic",
                default_reason="required for new buildings",
            ),
            Param(
                "use_factor",
                "Factor for zones used at the same time.",
                symbol="k_s",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="all zones in use",
            ),
            Param(
                "fresh_air_load",
                "Load of the fresh air, see mechanical/N-2110.",
                unit="kW",
                symbol="Q_f",
                hard_min=0.0,
                default=0.0,
                default_reason="entered apart",
            ),
            Param(
                "reheat",
                "Cooling lost by reheat.",
                unit="kW",
                symbol="Q_h",
                hard_min=0.0,
                default=0.0,
                default_reason="no reheat",
            ),
            Param(
                "extra",
                "Heat of fans, pumps, ducts and pipes.",
                unit="kW",
                symbol="Q_x",
                hard_min=0.0,
                default=0.0,
                default_reason="entered apart",
            ),
            Param(
                "floor_area",
                "Floor area, for the load per area.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("system_load", "Cooling load of the system.", "kW", "Q_0"),
            Output("zone_load", "Load of the zones that counts.", "kW", "Q_z"),
            Output("coincident_peak", "Largest sum of all zones at one hour.", "kW", "Q_m"),
            Output("peak_hour", "Hour of this peak.", "1", "τ_m"),
            Output("sum_of_peaks", "Sum of the largest loads of the zones.", "kW", "Q_p"),
            Output("coincidence", "Coincident peak against the sum of the peaks.", "1", "x_m"),
            Output("zones", "Number of zones.", "1", "n_z"),
            Output("load_per_area", "System load per floor area.", "W/m**2", "q_f"),
        ),
        formulas=(
            "Q_m = max_τ Σ_i Q_j",
            "Q_p = Σ_i max_τ Q_j",
            "x_m = Q_m/Q_p",
            "Q_z = Q_m (automatic), Q_p (none)",
            "Q_0 = k_s·Q_z + Q_f + Q_h + Q_x",
            "q_f = 1000·Q_0/A_f",
        ),
        assumptions=("An hour that is not given for a zone counts as no load.",),
        limitations=(
            "The fresh air load is added at its full value, although its peak can come at another hour.",
            (
                "Give all hours between morning and evening; the peak of a room to the east comes early, that of the "
                "building often late."
            ),
        ),
        sources=(GB_50736_LOADS,),
        related=(
            "mechanical/N-2101",
            "mechanical/N-2104",
            "mechanical/N-2110",
        ),
        formula=_formula,
    )
)
