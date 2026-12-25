"""mechanical/Q-5204 — pressure zones and pump heads for a tall building."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HYDROSTATICS, G, scope_error

CALC_ID = "mechanical/Q-5204"


def _formula(v, ctx):
    low, high = v["lowest_tap"], v["highest_tap"]
    if high <= low:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the highest tap must be above the lowest one.", hint="Check the heights."
        )
    weight = v["density"] * G / 1000.0  # kPa/m
    base = v["least_pressure"] + v["friction_loss"]
    span, rise = high - low, v["pump_rise_to_shutoff"]

    def heads(n):
        step = span / n
        return [low + (i + 1) * step + (base - v["inlet_pressure"]) / weight for i in range(n)]

    def static(n):
        # at no flow the friction vanishes and the pump stands at its shutoff head
        return base + weight * span / n + rise * weight * max(0.0, max(heads(n)))

    zones = next((n for n in range(1, 101) if static(n) <= v["largest_pressure"] * (1.0 + 1e-12)), None)
    if zones is None:
        raise scope_error(
            CALC_ID,
            "no zoning keeps the largest pressure.",
            "The least pressure, the friction and the rise of the pump to shutoff take it all; use speed control.",
        )
    need = heads(zones)
    if need[0] <= 0.0:
        ctx.warn("no_pump_needed", "The inlet pressure serves the lowest zone without a pump.")
    top = rise * weight * max(0.0, need[-1])
    out = {
        "zones": float(zones),
        "zone_height": span / zones,
        "largest_zone_height": (v["largest_pressure"] - base - top) / weight,
        "static_pressure": static(zones),
        "low_zone_head": need[0],
        "high_zone_head": need[-1],
    }
    if v["flow"] is not None:
        each = weight * v["flow"] / 3600.0
        out["useful_power"] = each * sum(max(0.0, h) for h in need)
        out["single_pump_power"] = each * zones * max(0.0, need[-1])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure zones and pump heads for a tall building",
        version="1.0.0",
        summary="Number of pressure zones that keeps the static pressure at every tap of a tall building between a least and a largest value, the height of a zone, and the head of the pump for each zone.",
        keywords=(
            "pressure zones high rise",
            "booster pump tall building",
            "static pressure limit",
            "water supply zoning",
            "高层供水分区",
            "分区供水",
            "给水泵扬程",
            "减压阀分区",
            "静水压力",
        ),
        inputs=(
            Param("lowest_tap", "Height of the lowest tap above the pump.", unit="m", symbol="z_1"),
            Param("highest_tap", "Height of the highest tap above the pump.", unit="m", symbol="z_n"),
            Param(
                "least_pressure",
                "Pressure wanted at the highest tap of a zone while water flows.",
                unit="kPa",
                symbol="p_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "largest_pressure",
                "Largest static pressure at the lowest tap of a zone.",
                unit="kPa",
                symbol="p_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_loss",
                "Pressure lost between the pump and the farthest tap of each zone at full flow.",
                unit="kPa",
                symbol="Δp_f",
                hard_min=0.0,
            ),
            Param(
                "pump_rise_to_shutoff",
                "Head of the pump at no flow over that at full flow, less one; 0 with speed control.",
                symbol="r",
                required=False,
                default=0.0,
                default_reason="speed control holds the pressure",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "inlet_pressure",
                "Least gauge pressure before the pump.",
                unit="kPa",
                symbol="p_s",
                required=False,
                default=0.0,
                default_reason="break tank at the pump",
                hard_min=0.0,
            ),
            Param(
                "flow",
                "Flow of one zone, for the power.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the water.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=998.0,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("zones", "Least number of zones.", "1", "n"),
            Output("zone_height", "Height from the lowest to the highest tap of a zone.", "m", "h_z"),
            Output("largest_zone_height", "Greatest height that the pressures allow.", "m", "h_max"),
            Output("static_pressure", "Largest static pressure in the zones.", "kPa", "p_st"),
            Output("low_zone_head", "Head of the pump for the lowest zone.", "m", "H_1"),
            Output("high_zone_head", "Head of the pump for the highest zone.", "m", "H_n"),
            Output("useful_power", "Power in the water of all zone pumps together.", "kW", "P"),
            Output("single_pump_power", "Power with one pump for all zones and reducing valves.", "kW", "P_0"),
        ),
        formulas=(
            "p_st = p_min + Δp_f + ρ·g·h_z + r·ρ·g·H ≤ p_max",
            "n = ⌈(z_n − z_1)/h_max⌉, h_z = (z_n − z_1)/n",
            "H_i = z_1 + i·h_z + (p_min + Δp_f − p_s)/(ρ·g)",
            "P = Σ ρ·g·Q·H_i, P_0 = n·ρ·g·Q·H_n",
        ),
        assumptions=(
            "All zones have the same height, the same flow and the same friction.",
            "Each zone has its own pump and riser from the same inlet.",
        ),
        limitations=(
            "The allowed pressures are those of the local plumbing code and of the fittings.",
            "Fire water has rules of its own.",
            "Surge when the pump stops is not covered.",
        ),
        sources=(HYDROSTATICS,),
        related=(
            "mechanical/Q-5203",
            "mechanical/P-341",
            "mechanical/Q-5106",
        ),
        formula=_formula,
    )
)
