"""mechanical/N-5212 — internal specific fan power of ventilation units (EU)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EU_1253, missing, scope_error

CALC_ID = "mechanical/N-5212"


LEAST = {"bidirectional": 0.73, "run_around": 0.68}
BASE = {"bidirectional": 1100.0, "run_around": 1600.0}
FILTERS = {"none": 0.0, "medium": 150.0, "fine": 190.0, "both": 340.0}


def _formula(v, ctx):
    kind, flow = v["unit_type"], v["nominal_flow"]
    value = v["supply_loss"] / v["supply_fan_efficiency"]
    if kind == "unidirectional":
        if v["exhaust_loss"] is not None or v["thermal_efficiency"] is not None:
            raise scope_error(
                CALC_ID, "a unidirectional unit has one air stream.", "Leave out exhaust and heat recovery."
            )
        out = {"sfp_internal": value, "limit": 230.0}
        if v["fan_input_power"] is not None:
            power = v["fan_input_power"]
            least = 0.062 * math.log(power) + 0.42 if power <= 30.0 else 0.631
            if least > 0.0:
                out["least_fan_efficiency"] = least
                if v["supply_fan_efficiency"] < least - 1e-9:
                    ctx.warn("fan_efficiency_too_low", "The fan is below the least efficiency.")
    else:
        if None in (v["exhaust_loss"], v["exhaust_fan_efficiency"], v["thermal_efficiency"]):
            raise missing(
                CALC_ID,
                "the exhaust side is not known.",
                "Give exhaust_loss, exhaust_fan_efficiency, thermal_efficiency.",
            )
        value += v["exhaust_loss"] / v["exhaust_fan_efficiency"]
        bonus = max(0.0, 3000.0 * (v["thermal_efficiency"] - LEAST[kind]))
        lack = FILTERS[v["missing_filter"]]
        limit = BASE[kind] + bonus - 150.0 * min(flow, 2.0) - lack
        out = {
            "sfp_internal": value,
            "limit": limit,
            "bonus": bonus,
            "filter_correction": lack,
            "least_thermal_efficiency": LEAST[kind],
        }
        if v["thermal_efficiency"] < LEAST[kind] - 1e-9:
            ctx.warn("heat_recovery_too_low", "The heat recovery is below the least thermal efficiency.")
    out["utilization"] = value / out["limit"]
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("limit_exceeded", "The internal specific fan power is above its limit.")
    if flow < 250.0 / 3600.0:
        ctx.warn("small_unit", "Units up to 250 m³/h count as units for dwellings and have other rules.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Internal specific fan power SFPint of a ventilation unit and its limit (EU 1253/2014)",
        version="1.0.0",
        summary=(
            "Internal specific fan power of a non-residential ventilation unit from the internal pressure losses "
            "and fan efficiencies, and its limit after Regulation (EU) No 1253/2014 with the bonus for heat "
            "recovery and the correction for missing filters."
        ),
        keywords=(
            "SFPint",
            "internal specific fan power",
            "ErP 2018 ventilation unit",
            "ecodesign 1253/2014",
            "non-residential ventilation unit",
            "NRVU limit",
            "efficiency bonus heat recovery",
            "内部比功率",
            "欧盟生态设计",
            "通风机组能效",
            "非住宅通风机组",
        ),
        inputs=(
            Param(
                "unit_type",
                "bidirectional: supply and exhaust air with heat recovery by plates or wheel. run_around: the same with run-around coils. unidirectional: one air stream with a filter.",
                kind="choice",
                choices=("bidirectional", "run_around", "unidirectional"),
                default="bidirectional",
                default_reason="unit with plates or wheel",
            ),
            Param(
                "nominal_flow", "Nominal air flow.", unit="m**3/s", symbol="q_n", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "supply_loss",
                "Internal static pressure loss of the ventilation components on the supply side: casing, clean fine filter, heat recovery.",
                unit="Pa",
                symbol="Δp_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "supply_fan_efficiency",
                "Static efficiency of the supply fan with motor and drive.",
                symbol="η_1",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "exhaust_loss",
                "Internal static pressure loss on the exhaust side: casing, clean medium filter, heat recovery.",
                unit="Pa",
                symbol="Δp_2",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "exhaust_fan_efficiency",
                "Static efficiency of the exhaust fan with motor and drive.",
                symbol="η_2",
                hard_min=0.05,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "thermal_efficiency",
                "Thermal efficiency of the heat recovery, dry, with equal flows.",
                symbol="η_t",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "missing_filter",
                "Filter that the unit lacks against the reference: medium on the exhaust side, fine on the supply side.",
                kind="choice",
                choices=("none", "medium", "fine", "both"),
                default="none",
                default_reason="reference configuration",
            ),
            Param(
                "fan_input_power",
                "Electric input power of the fan drive, for the least fan efficiency of a unidirectional unit.",
                unit="kW",
                symbol="P_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("sfp_internal", "Internal specific fan power.", "W/(m**3/s)", "SFP_i"),
            Output("limit", "Highest value allowed.", "W/(m**3/s)", "SFP_l"),
            Output("utilization", "Value over its limit.", "1", "u"),
            Output("bonus", "Bonus for the efficiency of the heat recovery.", "W/(m**3/s)", "E"),
            Output("filter_correction", "Correction for missing filters.", "W/(m**3/s)", "F"),
            Output("least_thermal_efficiency", "Least thermal efficiency.", "1", "η_tm"),
            Output("least_fan_efficiency", "Least fan efficiency of a unidirectional unit.", "1", "η_vu"),
        ),
        formulas=(
            "SFP_i = Δp_1/η_1 + Δp_2/η_2",
            "E = 3000·(η_t − η_tm), not below 0; η_tm = 0.73, or 0.68 (run-around)",
            "F = 0, 150 (medium missing), 190 (fine missing) or 340 (both missing)",
            "bidirectional: SFP_l = 1100 + E − 300·q_n/2 − F (q_n < 2 m³/s), 800 + E − F (q_n ≥ 2 m³/s)",
            "run-around: SFP_l = 1600 + E − 300·q_n/2 − F (q_n < 2 m³/s), 1300 + E − F (q_n ≥ 2 m³/s)",
            "unidirectional: SFP_l = 230",
            "η_vu = 0.062·ln(P_n) + 0.42 (P_n ≤ 30 kW), 0.631 (P_n > 30 kW)",
            "u = SFP_i/SFP_l",
        ),
        assumptions=(
            "Requirements since 1 January 2018 (second stage).",
            "The pressure losses are for the nominal flow and clean filters of the reference configuration.",
        ),
        limitations=(
            "Losses of coils, humidifiers and silencers and of the ducts are not part of the internal losses.",
            "A unit also needs a drive with several speeds, a thermal bypass and a filter alarm.",
            (
                "The text was read in the version that the United Kingdom kept, with the requirements of 2018. In "
                "October 2026 the Commission named the regulation as in force and a revision as under way."
            ),
            "Units for dwellings have other rules.",
        ),
        sources=(EU_1253,),
        related=(
            "mechanical/N-5211",
            "mechanical/N-5205",
            "mechanical/N-5114",
        ),
        formula=_formula,
    )
)
