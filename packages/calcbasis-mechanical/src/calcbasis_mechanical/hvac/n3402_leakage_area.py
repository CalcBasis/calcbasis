"""mechanical/N-3402 — effective leakage area and normalised leakage."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LBNL_LEAKAGE

CALC_ID = "mechanical/N-3402"


def _formula(v, ctx):
    exponent, ref = v["exponent"], v["reference_pressure"]
    flow = v["test_flow"] / 3600.0
    kappa = flow / v["test_pressure"] ** exponent
    reference = kappa * ref**exponent
    area = reference * math.sqrt(v["density"] / (2.0 * ref)) / v["discharge"]
    out = {
        "leakage_area": area * 1e4,
        "reference_flow": reference * 3600.0,
        "equivalent_diameter": 2000.0 * math.sqrt(area / math.pi),
        "velocity": reference / area,
    }
    if v["floor_area"] is not None:
        out["specific_leakage"] = area * 1e4 / v["floor_area"]
        out["normalised_leakage"] = 1000.0 * area / v["floor_area"] * (v["height"] / 2.5) ** 0.3
        if out["normalised_leakage"] > 3.0:
            ctx.warn(
                "very_leaky", "The normalised leakage is above 3, which is leakier than the houses of the database."
            )
    if v["volume"] is not None:
        out["air_changes"] = v["test_flow"] / v["volume"]
    if v["other_pressure"] is not None:
        out["other_flow"] = kappa * v["other_pressure"] ** exponent * 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective leakage area and normalised leakage of a house from a pressurisation test",
        version="1.0.0",
        summary=(
            "Effective leakage area of a building envelope from the flow of a pressurisation test at one "
            "pressure, the flow coefficient of its power law, the normalised leakage of ASHRAE Standard 119 with "
            "floor area and height, and the flow at any other pressure."
        ),
        keywords=(
            "effective leakage area",
            "ELA",
            "normalised leakage",
            "NL",
            "blower door result",
            "equivalent leakage area at 4 Pa",
            "air tightness metric",
            "有效漏风面积",
            "规范化漏风量",
            "当量漏风面积",
            "气密性指标",
            "鼓风门结果",
        ),
        inputs=(
            Param(
                "test_flow",
                "Air flow through the fan at the test pressure.",
                unit="m**3/h",
                symbol="Q_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "test_pressure",
                "Pressure difference of the test. A pressurisation test usually reports the flow at 50 Pa.",
                unit="Pa",
                symbol="ΔP_f",
                hard_min=1.0,
                hard_max=10000.0,
                default=50.0,
                default_reason="the pressure the databases report",
            ),
            Param(
                "exponent",
                "Flow exponent of the leaks. 0.5 for a sharp orifice, about 0.65 for cracks, up to 1.0 for a long narrow slit.",
                symbol="n",
                hard_min=0.5,
                hard_max=1.0,
                default=0.65,
                default_reason="the value the report assumes when the test gives none",
            ),
            Param(
                "reference_pressure",
                "Pressure difference the leakage area is referred to.",
                unit="Pa",
                symbol="ΔP_r",
                hard_min=1.0,
                hard_max=100.0,
                default=4.0,
                default_reason="the usual reference of 4 Pa",
            ),
            Param(
                "discharge",
                "Discharge coefficient that goes with the reference pressure: 1.0 with 4 Pa, 0.6 with 10 Pa.",
                symbol="C_d",
                hard_min=0.3,
                hard_max=1.0,
                default=1.0,
                default_reason="the pair 1.0 and 4 Pa",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "floor_area",
                "Floor area of the house, for the normalised leakage.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "height",
                "Height of the house, for the normalised leakage. About 2.5 m for each storey, with 0.5 m added for the roof space.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=2.5,
                default_reason="a single storey of 2.5 m",
            ),
            Param(
                "volume",
                "Volume of air in the house, for the air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "other_pressure",
                "Another pressure difference, to report the flow at.",
                unit="Pa",
                symbol="ΔP_x",
                hard_min=1.0,
                hard_max=10000.0,
                required=False,
            ),
        ),
        outputs=(
            Output("leakage_area", "Effective leakage area at the reference pressure.", "cm**2", "ELA"),
            Output("specific_leakage", "Leakage area per m² of floor.", "cm**2/m**2", "ELA_A"),
            Output(
                "normalised_leakage",
                (
                    "Normalised leakage of ASHRAE Standard 119. Below about 0.5 for a tight house, above 1.5 for a leaky "
                    "one."
                ),
                "1",
                "NL",
            ),
            Output("reference_flow", "Flow at the reference pressure.", "m**3/h", "Q_r"),
            Output("air_changes", "Air changes at the test pressure.", "1/h", "N_f"),
            Output("other_flow", "Flow at the other pressure.", "m**3/h", "Q_x"),
            Output("equivalent_diameter", "Diameter of one round hole with the leakage area.", "mm", "d_e"),
            Output("velocity", "Velocity through the leakage area at the reference pressure.", "m/s", "v_r"),
        ),
        formulas=(
            "Q = κ·ΔPⁿ, κ = Q_f/ΔP_fⁿ",
            "ELA = κ·ΔP_rⁿ·√[ρ/(2·ΔP_r)]/C_d",
            "NL = 1000·(ELA/A_f)·(H/2.5 m)^0.3",
            "Q_x = κ·ΔP_xⁿ, N_f = Q_f/V",
        ),
        assumptions=(
            "The leaks follow one power law over the whole range of pressures.",
            "The exponent is the measured one; where the test gives none, 0.65 is used, as the report does.",
        ),
        limitations=(
            (
                "The leakage area is an equivalent hole, not a real one, and it holds for the reference pressure and "
                "the discharge coefficient it was worked out with. The two usual pairs are 1.0 with 4 Pa and 0.6 with "
                "10 Pa; a leakage area of one pair must not be read with the other."
            ),
            "The normalised leakage of the report is for houses. For other buildings it has no published bands.",
            (
                "For the fit of several measured points, and for the air changes at 50 Pa of the Chinese code, use "
                "mechanical/N-3401."
            ),
            (
                "The flow under wind and temperature is far smaller than the flow of the test. Use mechanical/N-3403 "
                "for it."
            ),
        ),
        sources=(LBNL_LEAKAGE,),
        related=(
            "mechanical/N-3401",
            "mechanical/N-3403",
            "mechanical/N-3404",
            "mechanical/H-7408",
        ),
        formula=_formula,
    )
)
