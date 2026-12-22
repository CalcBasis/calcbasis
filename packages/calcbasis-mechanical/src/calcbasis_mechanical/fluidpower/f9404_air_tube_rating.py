"""mechanical/F-9404 — pressure rating of plastic air tube at a temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

NITRA_TUBING = Source(
    title="NITRA polyurethane tubing, specifications",
    publisher="AutomationDirect",
    license_status="method_cited",
    url="https://cdn.automationdirect.com/static/specs/nitratubingpoly.pdf",
    note="Read for the working pressures at 75 °F and 150 °F, for example 180 psi and 65 psi for tube of 6 mm by 4 mm with a "
    "least bend radius of 12 mm, and for the burst pressure of three times the working pressure at 70 °F.",
)
SMC_TUBING = Source(
    title="Tubing (series T and TU)",
    publisher="SMC",
    license_status="method_cited",
    url="https://static.smc.eu/pdf/Tubing.pdf",
    note="Read for the ratings at 20 °C, 1.5 MPa for nylon and 0.8 MPa for polyurethane, and for bend radii.",
)
TUBE_INTERPOLATION = Source(
    title="CalcBasis derivation: straight line between two rated temperatures, and mean hoop stress",
    license_status="own_derivation",
    note="No strength is taken from memory; both ratings come from the data sheet of the tube.",
)

CALC_ID = "mechanical/F-9404"


def _formula(v, ctx):
    outer, inner = v["outside_diameter"], v["inside_diameter"]
    if inner >= outer:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the inside diameter must be smaller than the outside diameter. No result is returned.",
            hint="A tube of 6 mm outside has about 4 mm inside.",
        )
    cold, hot, t = v["cold_temperature"], v["hot_temperature"], v["temperature"]
    if hot <= cold:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the hot rating must be for a higher temperature than the cold one. No result is returned.",
            hint="For example 24 °C and 66 °C.",
        )
    if t > hot:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the tube is hotter than the highest temperature with a rating. No result is returned.",
            hint="Plastic loses its strength quickly there: take another material.",
        )
    share = max(0.0, (t - cold) / (hot - cold))
    allowed = v["cold_rating"] + (v["hot_rating"] - v["cold_rating"]) * share
    pressure = v["pressure"]
    out = {
        "allowed_pressure": allowed,
        "use": pressure / allowed,
        "derating": allowed / v["cold_rating"],
        "hoop_stress": pressure / 10.0 * inner / (outer - inner),
        "volume_per_length": math.pi * inner**2 / 4.0,  # mm² times 1 m is cm³
    }
    if v["bend_radius"] is not None and v["least_bend_radius"] is not None:
        out["bend_reserve"] = v["bend_radius"] / v["least_bend_radius"]
        if out["bend_reserve"] < 1.0 - 1e-9:
            ctx.warn("bent_too_tightly", "The tube is bent more tightly than its maker allows and may kink.")
    if out["use"] > 1.0 + 1e-9:
        ctx.warn("pressure_too_high", "The pressure is above the rating at this temperature.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic plastic tube: pressure rating at your temperature and bend radius",
        version="1.0.0",
        summary=(
            "Working pressure a polyurethane or nylon air tube may carry at your temperature, by a straight line "
            "between two ratings of its data sheet, with the stress in its wall, the check of the bend radius and "
            "the air volume of one metre."
        ),
        keywords=(
            "pneumatic tubing pressure rating temperature",
            "polyurethane air tube derating",
            "nylon tube working pressure hot",
            "air tube minimum bend radius check",
            "plastic tube volume per metre",
            "气管 耐压 温度",
            "PU管 工作压力 温度",
            "尼龙管 耐压",
            "气管 最小弯曲半径",
            "气动软管 降压使用",
        ),
        inputs=(
            positive("outside_diameter", "Outside diameter.", "mm", "D"),
            positive("inside_diameter", "Inside diameter.", "mm", "d"),
            positive("pressure", "Highest working pressure, gauge.", "bar", "p"),
            Param("temperature", "Highest temperature of the tube.", unit="degC", symbol="T", hard_min=-60.0),
            positive("cold_rating", "Working pressure at the lower temperature of the data sheet.", "bar", "p_1"),
            Param(
                "cold_temperature",
                "This lower temperature.",
                unit="degC",
                symbol="T_1",
                required=False,
                default=20.0,
                default_reason="usual reference",
                hard_min=-60.0,
            ),
            positive("hot_rating", "Working pressure at the higher temperature of the data sheet.", "bar", "p_2"),
            Param("hot_temperature", "This higher temperature.", unit="degC", symbol="T_2", hard_max=300.0),
            positive("bend_radius", "Radius to which the tube is bent.", "mm", "R", required=False),
            positive("least_bend_radius", "Least bend radius of the data sheet.", "mm", "R_min", required=False),
        ),
        outputs=(
            Output("allowed_pressure", "Working pressure at your temperature.", "bar", "p_a"),
            Output("use", "Your pressure over it.", "1", "x"),
            Output("derating", "Share of the cold rating.", "1", "k_T"),
            Output("hoop_stress", "Mean stress around the wall.", "MPa", "σ"),
            Output("bend_reserve", "Bend radius over the least one.", "1", "k_R"),
            Output("volume_per_length", "Volume of one metre, in cm³ per metre.", "cm**3/m", "V_1"),
        ),
        formulas=(
            "p_a = p_1 + (p_2 − p_1)·(T − T_1)/(T_2 − T_1) for T > T_1, else p_a = p_1",
            "x = p/p_a, k_T = p_a/p_1",
            "σ = p·d/(D − d)",
            "k_R = R/R_min",
            "V_1 = π·d²/4, mm² being the same as cm³ per metre",
        ),
        assumptions=(("Between the two temperatures the rating falls in a straight line."),),
        limitations=(
            (
                "Real curves of plastics often sag below the straight line: use two ratings that lie close to "
                "your temperature."
            ),
            (
                "Couplings, light, water and chemicals lower the rating further. The tube must not be used above "
                "the higher temperature."
            ),
            ("The flow through the tube is in mechanical/F-9210."),
        ),
        sources=(
            TUBE_INTERPOLATION,
            NITRA_TUBING,
            SMC_TUBING,
        ),
        related=(
            "mechanical/F-9210",
            "mechanical/F-5104",
            "mechanical/P-411",
        ),
        formula=_formula,
    )
)
