"""mechanical/D-3304 — circulation of a crystallizer for a limited supersaturation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import BALANCE, positive, share

CALC_ID = "mechanical/D-3304"


def _formula(v, ctx):
    allowed = v["metastable_width"] * v["used_share"]
    flow = v["production"] / allowed
    out = {
        "circulation": flow,
        "supersaturation": allowed,
        "circulation_per_production": 1000.0 / allowed,
    }
    if v["heat_duty"] is not None:
        rise = v["heat_duty"] * 3.6e6 / (flow * v["liquid_density"] * v["specific_heat"])
        out["pass_temperature_change"] = rise
    if v["solubility_slope"] is not None:
        out["allowed_cooling"] = allowed / v["solubility_slope"]
        if v["heat_duty"] is not None and out["pass_temperature_change"] > out["allowed_cooling"]:
            ctx.warn(
                "cooling_too_deep",
                "The heat duty cools the liquor per pass by more than the supersaturation allows: circulate more.",
            )
    if v["crystallizer_volume"] is not None:
        out["turnover_time"] = v["crystallizer_volume"] / flow * 60.0
    if v["pipe_velocity"] is not None:
        out["pipe_diameter"] = 1000.0 * math.sqrt(4.0 * flow / 3600.0 / (math.pi * v["pipe_velocity"]))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circulation of a crystallizer for the allowed supersaturation",
        version="1.0.0",
        summary=(
            "Flow that a crystallizer must circulate so that the supersaturation made in each pass stays within "
            "the metastable range, with the temperature change per pass, the turnover time and the pipe size."
        ),
        keywords=(
            "crystallizer circulation rate",
            "allowable supersaturation",
            "forced circulation crystallizer",
            "metastable zone width",
            "external cooler",
            "结晶器循环量",
            "允许过饱和度",
            "强制循环结晶器",
            "介稳区",
            "外冷器",
        ),
        inputs=(
            positive("production", "Crystals to be made.", "kg/h", "P_c"),
            positive(
                "metastable_width",
                "Width of the metastable range: supersaturation at which nuclei form by themselves.",
                "kg/m**3",
                "Δc_m",
            ),
            share(
                "used_share",
                "Share of this width used in the design.",
                "y_u",
                required=False,
                default=0.5,
                default_reason="half of the metastable range is a common start",
                hard_min_exclusive=True,
            ),
            positive("heat_duty", "Heat added or removed in the loop.", "kW", "q", required=False),
            positive(
                "liquid_density",
                "Density of the circulating liquor.",
                "kg/m**3",
                "ρ",
                required=False,
                default=1200.0,
                default_reason="typical concentrated salt solution",
            ),
            positive(
                "specific_heat",
                "Specific heat of the circulating liquor.",
                "J/(kg*K)",
                "c_L",
                required=False,
                default=3400.0,
                default_reason="typical concentrated salt solution",
            ),
            positive(
                "solubility_slope",
                "Change of the solubility per degree, for a crystallizer with a cooler in the loop.",
                "kg/(m**3*K)",
                "s_t",
                required=False,
            ),
            positive("crystallizer_volume", "Volume of the crystallizer.", "m**3", "V", required=False),
            positive("pipe_velocity", "Velocity in the circulation pipe.", "m/s", "u", required=False),
        ),
        outputs=(
            Output("circulation", "Circulation flow.", "m**3/h", "Q_c"),
            Output("supersaturation", "Supersaturation made and used up per pass.", "kg/m**3", "Δc_a"),
            Output("circulation_per_production", "Circulation per tonne of crystals.", "m**3/tonne", "R_q"),
            Output("pass_temperature_change", "Temperature change of the liquor per pass.", "delta_degC", "Δt_p"),
            Output("allowed_cooling", "Cooling per pass that makes this supersaturation.", "delta_degC", "Δt_a"),
            Output("turnover_time", "Time to circulate the volume once.", "min", "t_u"),
            Output("pipe_diameter", "Inner diameter of the circulation pipe.", "mm", "d_i"),
        ),
        formulas=(
            "Δc_a = y_u·Δc_m",
            "Q_c = P_c/Δc_a, R_q = 1000/Δc_a",
            "Δt_p = 3.6·10⁶·q/(Q_c·ρ·c_L)",
            "Δt_a = Δc_a/s_t",
            "t_u = 60·V/Q_c",
            "d_i = 1000·√[4·Q_c/(3600·π·u)]",
        ),
        assumptions=(
            ("The supersaturation made in a pass is used up by the crystals before the liquor returns."),
            ("All solute that leaves the solution settles on crystals."),
        ),
        limitations=(
            (
                "The metastable width depends on the cooling rate, the crystals in the loop and impurities: "
                "measure it with the real liquor."
            ),
            ("A pump at high speed breaks crystals and makes nuclei."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-3201",
            "mechanical/D-3301",
            "mechanical/D-2403",
        ),
        formula=_formula,
    )
)
