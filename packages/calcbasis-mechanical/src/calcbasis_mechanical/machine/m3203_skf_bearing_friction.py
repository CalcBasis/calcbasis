"""mechanical/M-3203 — friction moment of a deep groove ball bearing by the SKF model."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-3203"
SKF = Source(
    title="The SKF model for calculating the frictional moment",
    publisher="SKF (chapter of the rolling bearings catalogue)",
    license_status="cite_only",
    section="rolling, sliding and seal moment; tables 1a and 2a",
    url="https://cdn.skfmediahub.skf.com/api/public/0901d1968065e9e7",
    note="Read for deep groove ball bearings. The constants of the four most common series are built in; those of other series are inputs.",
)
# series: R_1, R_2, S_1, S_2
SERIES = {
    "60": (4.1e-7, 1.7, 3.73e-3, 14.6),
    "62": (3.9e-7, 1.7, 3.23e-3, 36.5),
    "63": (3.7e-7, 1.7, 2.84e-3, 92.8),
    "64": (3.6e-7, 1.7, 2.43e-3, 198.0),
}
BOUNDARY, STANDSTILL = 0.12, 0.15
OILS = {"mineral_oil": 0.05, "synthetic_oil": 0.04, "transmission_fluid": 0.1}


def _formula(v, ctx):
    bore, outer = v["bore"], v["outside_diameter"]
    if bore >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bore of {bore:g} mm is not smaller than the outside diameter of {outer:g} mm.",
            hint="Give bore smaller than outside_diameter.",
        )
    if v["series"] == "other":
        need(
            CALC_ID,
            v,
            "another series",
            "rolling_constant_1",
            "rolling_constant_2",
            "sliding_constant_1",
            "sliding_constant_2",
        )
        r1, r2, s1, s2 = (
            v[k] for k in ("rolling_constant_1", "rolling_constant_2", "sliding_constant_1", "sliding_constant_2")
        )
    else:
        r1, r2, s1, s2 = SERIES[v["series"]]
    dm = (bore + outer) / 2.0
    radial, axial = v["radial_load"] * 1e3, v["axial_load"] * 1e3
    if radial == 0.0 and axial == 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the bearing carries no load.", hint="Give radial_load, axial_load or both."
        )
    out = {"mean_diameter": dm}
    if axial > 0.0:
        need(CALC_ID, v, "an axial load", "static_load_rating")
        angle = 24.6 * (axial / (v["static_load_rating"] * 1e3)) ** 0.24
        lean = math.sin(math.radians(angle))
        out["contact_angle"] = angle
        rolling = r1 * dm**1.96 * (radial + r2 / lean * axial) ** 0.54
        sliding = s1 * dm**-0.145 * (radial**5 + s2 * dm**1.5 / lean * axial**4) ** (1.0 / 3.0)
    else:
        rolling = r1 * dm**1.96 * radial**0.54
        sliding = s1 * dm**-0.26 * radial ** (5.0 / 3.0)
    flow = v["rotational_speed"] * v["viscosity"]
    heating = 1.0 / (1.0 + 1.84e-9 * (v["rotational_speed"] * dm) ** 1.28 * v["viscosity"] ** 0.64)
    blend = math.exp(-2.6e-8 * flow**1.4 * dm)
    coefficient = blend * BOUNDARY + (1.0 - blend) * OILS[v["lubricant"]]
    roll = heating * v["replenishment_factor"] * rolling * flow**0.6
    slide = sliding * coefficient
    total = roll + slide + v["seal_moment"]
    out |= {
        "friction_moment": total,
        "power_loss": 2.0 * math.pi * v["rotational_speed"] / 60.0 * total / 1e3,
        "rolling_moment": roll,
        "sliding_moment": slide,
        "starting_moment": sliding * STANDSTILL + v["seal_moment"],
        "equivalent_coefficient": total / (math.hypot(radial, axial) * bore / 2.0),
        "heating_factor": heating,
        "weighting_factor": blend,
        "sliding_coefficient": coefficient,
    }
    if not 2.0 <= v["viscosity"] <= 500.0:
        ctx.warn(
            "viscosity_range", "The model is meant for an oil viscosity of 2 to 500 mm²/s at the running temperature."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Friction moment of a deep groove ball bearing (SKF model)",
        version="1.0.0",
        summary="Rolling, sliding and total friction moment, power loss and starting moment of a deep groove ball bearing by the SKF friction "
        "model.",
        keywords=(
            "SKF friction model",
            "frictional moment bearing",
            "rolling frictional moment",
            "sliding frictional moment",
            "bearing power loss SKF",
            "starting torque of a bearing",
            "SKF 摩擦力矩模型",
            "深沟球轴承摩擦力矩",
            "滚动摩擦力矩",
            "滑动摩擦力矩",
            "轴承启动力矩",
        ),
        inputs=(
            positive("bore", "Bore of the bearing.", "mm", "d"),
            positive("outside_diameter", "Outside diameter of the bearing.", "mm", "D"),
            Param(
                "series",
                "Series of the bearing; other for constants from the table of the maker.",
                kind="choice",
                choices=(*SERIES, "other"),
            ),
            Param("radial_load", "Radial load.", unit="kN", symbol="F_r", hard_min=0.0),
            Param(
                "axial_load",
                "Axial load.",
                unit="kN",
                symbol="F_a",
                default=0.0,
                default_reason="radial load only",
                hard_min=0.0,
            ),
            optional("static_load_rating", "Basic static load rating; needed with an axial load.", "kN", "C_0"),
            positive("rotational_speed", "Speed of the bearing.", "rpm", "n"),
            positive(
                "viscosity",
                "Kinematic viscosity of the oil, or of the base oil of the grease, when running.",
                "mm**2/s",
                "ν",
            ),
            Param(
                "lubricant",
                "Kind of oil; it sets the friction on a full film.",
                kind="choice",
                choices=tuple(OILS),
                default="mineral_oil",
                default_reason="most common oil",
            ),
            Param(
                "replenishment_factor",
                "Factor for oil pushed out of the raceway, below 1 for grease, oil-air, oil jet and a low oil bath.",
                symbol="φ_rs",
                default=1.0,
                default_reason="enough oil flows back, on the safe side",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "seal_moment",
                "Friction moment of rubbing seals.",
                unit="N*mm",
                symbol="M_seal",
                default=0.0,
                default_reason="open bearing or shields",
                hard_min=0.0,
            ),
            optional("rolling_constant_1", "Constant R_1 of another series.", None, "R_1"),
            optional("rolling_constant_2", "Constant R_2 of another series.", None, "R_2"),
            optional("sliding_constant_1", "Constant S_1 of another series.", None, "S_1"),
            optional("sliding_constant_2", "Constant S_2 of another series.", None, "S_2"),
        ),
        outputs=(
            Output("friction_moment", "Total friction moment.", "N*mm", "M"),
            Output("power_loss", "Power lost in the bearing.", "W", "P_R"),
            Output("rolling_moment", "Rolling part.", "N*mm", "M_rr"),
            Output("sliding_moment", "Sliding part.", "N*mm", "M_sl"),
            Output("starting_moment", "Moment to start the bearing.", "N*mm", "M_start"),
            Output(
                "equivalent_coefficient", "Coefficient of friction that gives the same moment at the bore.", "1", "μ"
            ),
            Output("contact_angle", "Contact angle under the axial load.", "deg", "α_F", intermediate=True),
            Output("mean_diameter", "Mean diameter.", "mm", "d_m", intermediate=True),
            Output("heating_factor", "Factor for the heat in the inlet.", "1", "φ_ish", intermediate=True),
            Output("weighting_factor", "Share of mixed friction.", "1", "φ_bl", intermediate=True),
            Output("sliding_coefficient", "Coefficient of sliding friction.", "1", "μ_sl", intermediate=True),
        ),
        formulas=(
            "d_m = (d + D)/2, α_F = 24.6·(F_a/C_0)^0.24 in degrees; F in N, d in mm",
            "F_a = 0: G_rr = R_1·d_m^1.96·F_r^0.54, G_sl = S_1·d_m^(−0.26)·F_r^(5/3)",
            "F_a > 0: G_rr = R_1·d_m^1.96·(F_r + R_2·F_a/sin α_F)^0.54",
            "F_a > 0: G_sl = S_1·d_m^(−0.145)·(F_r⁵ + S_2·d_m^1.5·F_a⁴/sin α_F)^(1/3)",
            "φ_ish = 1/[1 + 1.84·10⁻⁹·(n·d_m)^1.28·ν^0.64]",
            "φ_bl = exp[−2.6·10⁻⁸·(n·ν)^1.4·d_m], μ_sl = 0.12·φ_bl + (1 − φ_bl)·μ_EHL",
            "M_rr = φ_ish·φ_rs·G_rr·(n·ν)^0.6, M_sl = G_sl·μ_sl",
            "M = M_rr + M_sl + M_seal, P_R = 2·π·n/60·M, M_start = 0.15·G_sl + M_seal",
            "μ = M/[√(F_r² + F_a²)·d/2], μ_EHL = 0.05 mineral, 0.04 synthetic oil, 0.1 fluid",
        ),
        assumptions=(
            "Steady load at least as large as the least load of the bearing, normal clearance and no misalignment.",
            "The bearing has run in and the grease has spread.",
        ),
        limitations=(
            "Losses from churning in an oil bath are not included; add them when the bearing stands deep in oil at high speed.",
            "The equation for the replenishment factor was not used, because its text could not be read without doubt. Take the factor "
            "from the tool of the maker; 1 gives slightly too much friction.",
            "Other bearing types have other equations.",
        ),
        sources=(SKF,),
        related=("mechanical/M-3201", "mechanical/M-3208"),
        formula=_formula,
    )
)
