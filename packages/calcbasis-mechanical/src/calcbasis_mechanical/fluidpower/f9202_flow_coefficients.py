"""mechanical/F-9202 — flow coefficients of pneumatic valves."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import exactly_one
from ._oil import positive
from .f9201_pneumatic_valve_flow import ISO6358_PREVIEW, MATHWORKS_ISO6358

SMC_COEFFICIENTS = Source(
    title="Flow-rate characteristics of fluid control equipment (Best Pneumatics)",
    publisher="SMC",
    license_status="method_cited",
    url="https://cdn.smcworld.com/catalog/BEST-Guide-en/pdf/7-p0002-0016-ryutaiseigyo_en.pdf",
    note="Read for the relation S = 5.0·C between the effective area in mm² and the sonic conductance in dm³/(s·bar).",
)
MD_STANDARDS = Source(
    title="Sorting out the truth about pneumatic standards",
    publisher="Machine Design",
    license_status="method_cited",
    url="https://www.machinedesign.com/archive/sorting-out-truth-about-pneumatic-standards",
    note="Read as a check: S = 5·C, S/Cv = 18 for valves with b from 0.3 to 0.5, and the remark that valves with the same "
    "Cv but b = 0.1 and 0.5 differ by more than 30 % in their largest flow.",
)
CV_BRIDGE = Source(
    title="CalcBasis derivation: Kv and Cv of a pneumatic component from C and b",
    license_status="own_derivation",
    note="Kv is defined with water at a small pressure drop. For a drop near zero the ellipse of ISO 6358 has the same form, "
    "and setting both equal gives Kv from C and b.",
)
RHO_AIR, RHO_WATER = 1.185, 1000.0
"""Air at 1 bar and 20 °C as in ISO 6358, and water, kg/m³."""
CV_PER_KV = 1000.0 / 60.0 / 3.785411784 * math.sqrt(0.06894757293168)
"""US gallons per minute at 1 psi over m³/h at 1 bar."""

CALC_ID = "mechanical/F-9202"


def _formula(v, ctx):
    names = ("sonic_conductance", "effective_area", "kv", "cv", "nominal_flow")
    given = exactly_one(CALC_ID, v, names, "One coefficient of the valve.")
    b = v["critical_pressure_ratio"]
    kv_per_c = 3.6 * math.sqrt(2.0 * RHO_AIR / RHO_WATER / (1.0 - b))
    ratio = 6.0 / 7.0
    share = 1.0 if ratio <= b else math.sqrt(1.0 - ((ratio - b) / (1.0 - b)) ** 2)
    flow_per_c = 60.0 * 7.0 * share
    per_c = {
        "sonic_conductance": 1.0,
        "effective_area": 5.0,
        "kv": kv_per_c,
        "cv": kv_per_c * CV_PER_KV,
        "nominal_flow": flow_per_c,
    }
    conductance = v[given] / per_c[given]
    out = {f"{name}_result": conductance * factor for name, factor in per_c.items()}
    out["choked_flow"] = 60.0 * conductance * 7.0
    out["area_over_cv"] = 5.0 / per_c["cv"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic valve coefficients: C and b, Cv, Kv, effective area S and nominal flow",
        version="1.0.0",
        summary=(
            "Turns one flow coefficient of a pneumatic valve or fitting into the others: sonic conductance C, "
            "effective area S, Cv, Kv and the nominal flow from 6 to 5 bar, with the critical pressure ratio b "
            "that the older coefficients leave out."
        ),
        keywords=(
            "Cv to C sonic conductance",
            "Kv to C pneumatic valve",
            "effective area S mm2 to Cv",
            "nominal flow rate Qn 6 to 5 bar",
            "convert pneumatic valve flow coefficients",
            "Cv值 与 声速流导 C",
            "有效截面积 S 与 Cv",
            "标准额定流量 气动阀",
            "气动阀 Kv C b",
            "流导 C 值 有效面积",
        ),
        inputs=(
            positive("sonic_conductance", "Sonic conductance C, in L/(s·bar).", "L/(s*bar)", "C", required=False),
            positive("effective_area", "Effective area S.", "mm**2", "S", required=False),
            positive("kv", "Kv: m³/h of water at 1 bar.", "1", "K_v", required=False),
            positive("cv", "Cv: US gallons per minute of water at 1 psi.", "1", "C_v", required=False),
            positive(
                "nominal_flow",
                "Nominal flow from 7 to 6 bar absolute (6 to 5 bar gauge), as volume at 1 bar and 20 °C.",
                "L/min",
                "Q_n",
                required=False,
            ),
            Param(
                "critical_pressure_ratio",
                "Critical pressure ratio b.",
                symbol="b",
                required=False,
                default=0.3,
                default_reason="middle value of pneumatic valves",
                hard_min=0.0,
                hard_max=0.9,
                soft_max=0.55,
                range_reason="0.528 is the value of an ideal nozzle",
            ),
        ),
        outputs=(
            Output("sonic_conductance_result", "Sonic conductance.", "L/(s*bar)", "C_1"),
            Output("effective_area_result", "Effective area.", "mm**2", "S_1"),
            Output("kv_result", "Kv.", "1", "K_v1"),
            Output("cv_result", "Cv.", "1", "C_v1"),
            Output("nominal_flow_result", "Nominal flow from 6 to 5 bar.", "L/min", "Q_n1"),
            Output("choked_flow", "Largest flow at 6 bar into the open air.", "L/min", "Q_max"),
            Output("area_over_cv", "S over Cv for this b.", "1", "k_S"),
        ),
        formulas=(
            "S = 5·C, S in mm², C in dm³/(s·bar)",
            "K_v = 3.6·C·√[2·ρ_0/(ρ_w·(1 − b))], ρ_0 = 1.185, ρ_w = 1000 kg/m³",
            "C_v = 1.1561·K_v",
            "Q_n = 60·C·7·√{1 − [(6/7 − b)/(1 − b)]²}",
            "Q_max = 60·C·7",
            "k_S = S/C_v",
        ),
        assumptions=(("The flow follows the ellipse of ISO 6358 with the exponent 0.5, at 20 °C."),),
        limitations=(
            (
                "Cv and Kv say nothing about b. When b is not known, the largest flow is uncertain by about 15 % "
                "either way."
            ),
            ("The test standards allow 15 % of scatter, and some makers give Cv = S/18 whatever b is."),
            (
                "A nominal flow is also given for 0 °C or for 1.013 bar: check the reference of the data sheet, "
                "see mechanical/F-9001."
            ),
        ),
        sources=(
            CV_BRIDGE,
            SMC_COEFFICIENTS,
            MD_STANDARDS,
            ISO6358_PREVIEW,
            MATHWORKS_ISO6358,
        ),
        related=(
            "mechanical/F-9201",
            "mechanical/F-9206",
            "mechanical/F-9212",
            "mechanical/F-9205",
        ),
        formula=_formula,
    )
)
