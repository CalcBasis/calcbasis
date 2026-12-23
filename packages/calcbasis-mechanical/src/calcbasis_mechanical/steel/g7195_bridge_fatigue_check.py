"""mechanical/G-7195 — load-induced fatigue of a steel bridge detail, AASHTO LRFD 6.6.1.2 in the FHWA handbook."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7195"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    tension, compression = v["tensile_stress"], v["compressive_stress"]
    swing = tension + compression
    if swing == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stress range is zero. No result is returned.",
            hint="Enter the live load stress of the fatigue truck in tension, in compression or both.",
        )
    threshold, constant, trucks = v["fatigue_threshold"], v["detail_constant"], v["trucks_per_day"]
    out = {
        "utilisation": 1.5 * swing / threshold,
        "stress_range": swing,
        "range_infinite": 1.5 * swing,
        "range_finite": 0.75 * swing,
    }
    out["infinite_life_ratio"] = out["utilisation"]
    if constant is not None:
        per_day = v["cycles_per_truck"] * 365.0
        years = v["design_life"]
        limit = constant / (0.5 * threshold) ** 3 / (per_day * years)
        out["traffic_limit"] = limit
        if trucks is not None:
            single = v["lane_fraction"] * trucks
            cycles = per_day * years * single
            resistance = (constant / cycles) ** (1.0 / 3.0)
            out |= {"single_lane_trucks": single, "cycles": cycles, "finite_resistance": resistance}
            out["finite_life_ratio"] = 0.75 * swing / resistance
            if out["infinite_life_ratio"] > 1.0:
                out["life"] = constant / (0.75 * swing) ** 3 / (per_day * single)
            if single < limit:
                out["utilisation"] = min(out["infinite_life_ratio"], out["finite_life_ratio"])
            elif out["infinite_life_ratio"] > 1.0:
                ctx.warn(
                    "infinite_life_needed",
                    "The truck traffic is so high that the detail must be designed for infinite life.",
                )
    if v["permanent_compression"] > 1.5 * tension:
        ctx.warn(
            "no_net_tension",
            "The permanent compression is above the Fatigue I tension: the detail need not be checked.",
        )
    elif out["utilisation"] > 1.0:
        ctx.warn("overstressed", "The stress range is above the fatigue resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue check of a steel bridge detail (AASHTO LRFD Fatigue I and II)",
        version="1.0.0",
        summary="Stress range of a welded or bolted bridge detail from the fatigue truck, checked for infinite life and for a finite life with the daily truck traffic.",
        keywords=(
            "AASHTO fatigue limit state Fatigue I Fatigue II",
            "bridge detail category fatigue stress range",
            "infinite life fatigue threshold steel bridge",
            "ADTT single lane truck traffic fatigue",
            "钢桥 疲劳 验算 应力幅 细节类别",
            "无限寿命 常幅疲劳极限 桥梁",
            "日均卡车交通量 疲劳寿命",
        ),
        inputs=(
            Param(
                "tensile_stress",
                "Unfactored tensile stress from the fatigue truck, with its dynamic load allowance of 15 %.",
                unit="MPa",
                symbol="f_LL,t",
                hard_min=0.0,
            ),
            Param(
                "compressive_stress",
                "Unfactored compressive stress from the fatigue truck, as a positive value.",
                unit="MPa",
                symbol="f_LL,c",
                default=0.0,
                default_reason="The stress does not change sign.",
                hard_min=0.0,
            ),
            Param(
                "fatigue_threshold",
                "Constant amplitude fatigue threshold of the detail category.",
                unit="MPa",
                symbol="ΔF_TH",
                **_POS,
            ),
            Param(
                "permanent_compression",
                "Unfactored permanent compressive stress at the detail, as a positive value.",
                unit="MPa",
                symbol="f_DC",
                default=0.0,
                default_reason="The detail is in tension.",
                hard_min=0.0,
            ),
            Param(
                "detail_constant",
                "Constant A of the detail category. Needed for a finite life. 1 ksi³ = 327.7 MPa³.",
                unit="MPa^3",
                symbol="A",
                required=False,
                **_POS,
            ),
            Param(
                "trucks_per_day",
                "Trucks per day in one direction, averaged over the design life.",
                unit="1",
                symbol="ADTT",
                required=False,
                **_POS,
            ),
            Param(
                "lane_fraction",
                "Share of the trucks in a single lane.",
                unit="1",
                symbol="p",
                default=1.0,
                default_reason="One lane. The example uses 0.80 for three lanes.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "cycles_per_truck",
                "Stress cycles per truck.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="Value used in the example for a long girder.",
                hard_max=20.0,
                **_POS,
            ),
            Param(
                "design_life",
                "Design life in years.",
                unit="1",
                symbol="Y",
                default=75.0,
                default_reason="AASHTO LRFD design life.",
                hard_max=200.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilisation", "Stress range over the fatigue resistance.", "1", "U"),
            Output("infinite_life_ratio", "Ratio for infinite life (Fatigue I).", "1", "U_I"),
            Output("finite_life_ratio", "Ratio for the design life (Fatigue II).", "1", "U_II"),
            Output("life", "Life in years when infinite life is not reached.", "1", "Y_f"),
            Output("traffic_limit", "Trucks per day in one lane above which infinite life is needed.", "1", "ADTT_lim"),
            Output("stress_range", "Unfactored stress range.", "MPa", "Δf", intermediate=True),
            Output("range_infinite", "Fatigue I stress range.", "MPa", "Δf_I", intermediate=True),
            Output("range_finite", "Fatigue II stress range.", "MPa", "Δf_II", intermediate=True),
            Output("single_lane_trucks", "Trucks per day in a single lane.", "1", "ADTT_SL", intermediate=True),
            Output("cycles", "Stress cycles in the design life.", "1", "N", intermediate=True),
            Output("finite_resistance", "Fatigue resistance for the design life.", "MPa", "ΔF_n", intermediate=True),
        ),
        formulas=(
            "Δf = f_LL,t + f_LL,c",
            "Fatigue I: Δf_I = 1.5·Δf ≤ ΔF_TH",
            "Fatigue II: Δf_II = 0.75·Δf ≤ ΔF_n = (A/N)^(1/3)",
            "N = 365·Y·n·ADTT_SL, ADTT_SL = p·ADTT",
            "ADTT_lim = A/(ΔF_TH/2)³/(365·Y·n)",
            "ADTT_SL < ADTT_lim: U = min(U_I, U_II), otherwise U = U_I",
            "Y_f = A/(0.75·Δf)³/(365·n·ADTT_SL)",
            "No check is needed for f_DC > 1.5·f_LL,t",
        ),
        assumptions=(
            "The stresses are nominal stresses at the detail from one fatigue truck with a rear axle spacing of 9.14 m.",
            "ADTT_lim is where the two limit states give the same result. It agrees with the values 745 and 1,290 that the example quotes for categories C′ and C.",
        ),
        limitations=(
            "The threshold and the constant A come from the detail category table and must be entered.",
            "Fatigue from distortion of the web and the special rule for web shear are not covered.",
            "The shear range of stud connectors is in mechanical/G-7189.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("fatigue", "3.1 (Fatigue I and II)"),
            fhwa("i_girder", "10.2.3.1 (load-induced fatigue)"),
        ),
        related=(
            "mechanical/G-7189",
            "mechanical/G-7152",
            "mechanical/G-7194",
        ),
        formula=_formula,
    )
)
