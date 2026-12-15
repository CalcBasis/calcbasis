"""mechanical/P-430 — erosional velocity by API RP 14E."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-430"
FT = 0.3048  # m
LB_FT3 = 16.018463373960138  # kg/m³

API_14E = Source(
    title="API RP 14E, Design and Installation of Offshore Production Platform Piping Systems, erosional velocity",
    license_status="method_cited",
    note="V_e = C/√ρ_m with V_e in ft/s and ρ_m in lb/ft³. For solids-free fluids C = 100 for continuous and 125 "
    "for intermittent service; 150 to 200 (continuous) and up to 250 (intermittent) are mentioned where "
    "corrosion is not expected or is controlled. The recommended practice itself was not read; on 2026-12-15 "
    "these values and the units were checked against the review by Madani Sani et al. (Ohio University ICMT, "
    "2019), which quotes them. The exact SI factor is 1.2199 (0.3048·√16.0185), rounded to 1.22 in the "
    "formula text.",
    url="https://www.icmt.ohio.edu/documents/Journals2019/Review%20of%20the%20APIRP14%20Eerosional%20velocity%20equation%20Origin,applications,misuses,%20limitations%20and%20alternatives.pdf",
)


def _formula(v, ctx):
    rho, c = v["density"], v["c_factor"]
    ve = c / math.sqrt(rho / LB_FT3) * FT
    out = {"erosional_velocity": ve}
    vel, q, d = v["velocity"], v["volumetric_flow"], v["inside_diameter"]
    if vel is not None and q is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give velocity or volumetric_flow, not both.",
            hint="With volumetric_flow and inside_diameter the velocity is calculated.",
        )
    if q is not None:
        q /= 3600.0
        out["minimum_inside_diameter"] = math.sqrt(4.0 * q / (math.pi * ve)) * 1e3
        if d is not None:
            vel = q / (math.pi / 4.0 * (d * 1e-3) ** 2)
            out["velocity"] = vel
    if vel is not None:
        out["velocity_ratio"] = vel / ve
        if vel > ve:
            ctx.warn(
                "above_erosional_velocity",
                f"The velocity ({vel:.2f} m/s) is above the erosional velocity ({ve:.2f} m/s).",
            )
    if c > 125.0:
        ctx.warn(
            "high_c_factor",
            f"C = {c:g} is above the 100 (continuous) and 125 (intermittent) given for solids-free service; "
            "higher values need corrosion-resistant material or inhibition and no solids.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Erosional velocity (API RP 14E)",
        version="1.0.0",
        summary=(
            "Erosional velocity of a gas, liquid or two-phase stream by the API RP 14E relation V_e = C/√ρ_m, "
            "the velocity above which erosion of the pipe wall is expected. With a flow it also gives the "
            "smallest bore that keeps the velocity below it."
        ),
        keywords=(
            "erosional velocity",
            "API RP 14E",
            "C factor",
            "maximum velocity two-phase line",
            "flowline sizing",
            "冲蚀流速",
            "冲蚀速度",
            "最大允许流速",
        ),
        inputs=(
            Param(
                "density",
                "Density of the gas, liquid or gas-liquid mixture at flowing pressure and temperature. No default.",
                unit="kg/m**3",
                symbol="ρ_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "c_factor",
                "Empirical constant C, in the US customary units of the original formula (ft/s·√(lb/ft³)).",
                symbol="C",
                default=100.0,
                default_reason="100 is the API RP 14E value for continuous service with solids-free fluid; "
                "125 for intermittent service",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=250.0,
                range_reason="250 is the highest value the recommended practice mentions.",
            ),
            Param(
                "velocity",
                "Actual velocity, to compare with the limit. Optional.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "volumetric_flow",
                "Total volume flow at flowing conditions, to get the minimum bore. Optional.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the pipe; with volumetric_flow it gives the actual velocity. Optional.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("erosional_velocity", "Erosional velocity.", "m/s", "V_e"),
            Output("velocity_ratio", "Actual velocity over erosional velocity, when a velocity is known.", "1"),
            Output(
                "minimum_inside_diameter",
                "Smallest bore that keeps the velocity at or below V_e, when a flow is given.",
                "mm",
                "d_min",
            ),
            Output("velocity", "Actual velocity from flow and bore.", "m/s", "v", intermediate=True),
        ),
        formulas=(
            "V_e = C/√ρ_m (V_e in ft/s, ρ_m in lb/ft³)",
            "V_e = 1.22·C/√ρ_m (V_e in m/s, ρ_m in kg/m³)",
            "d_min = √(4·Q/(π·V_e))",
        ),
        assumptions=(
            "Solids-free fluid, or solids negligible; the C value accounts for service and material.",
            "The mixture density of a two-phase stream is the no-slip density at flowing conditions.",
        ),
        limitations=(
            "An empirical screening rule, widely seen as conservative for clean service and unsafe when sand "
            "is present; sand erosion needs a particle-impact model.",
            "Says nothing about noise, vibration or pressure drop, which often limit velocity first.",
            "C values checked against a published review quoting the recommended practice, not the document itself.",
        ),
        sources=(API_14E,),
        related=("mechanical/P-302", "mechanical/P-401", "mechanical/P-405"),
        formula=_formula,
    )
)
