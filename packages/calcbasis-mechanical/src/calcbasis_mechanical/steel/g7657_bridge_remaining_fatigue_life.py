"""mechanical/G-7657 — remaining fatigue life of a steel bridge detail, AASHTO MBE 7.2 in the FHWA fatigue and fracture manual, chapter 8."""

from __future__ import annotations

from math import exp, log
from statistics import NormalDist

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7657"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_NORMAL = NormalDist()
_KEEP = {"minimum": 0.039, "evaluation_1": 0.074, "evaluation_2": 0.12, "mean": 0.18}
_ROUTE = {"major": 0.9, "secondary": 0.95, "rural": 1.0}


def _formula(v, ctx):
    lanes, span, age = v["lanes"], v["span"], v["age"]
    presence = 1.0
    if v["member"] == "longitudinal":
        presence = 0.988 + 6.87e-5 * span / 0.3048 + 4.01e-6 * v["trucks_per_day"] + 0.0107 / lanes
        if v["measured_range"] is None and not (30.0 * 0.3048 <= span <= 220.0 * 0.3048 and 2.0 <= lanes <= 4.0):
            ctx.warn(
                "outside_tested_range",
                "The factor for trucks side by side was developed for spans of 9 to 67 m and 2 to 4 lanes.",
            )
    measured = v["measured_range"]
    if measured is None:
        if v["stress_range"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the stress range is missing. No result is returned.",
                hint="Enter stress_range from the fatigue truck, or measured_range from strain records.",
            )
        effective = presence * v["estimate_factor"] * 0.8 * v["stress_range"]
        largest = presence * 1.75 * v["stress_range"]
    else:
        effective = v["estimate_factor"] * measured
        largest = 2.2 * measured
    out = {
        "effective_range": effective,
        "largest_range": largest,
        "infinite_life_ratio": largest / v["fatigue_threshold"],
    }
    if measured is None:
        out["presence_factor"] = presence
    if v["permanent_compression"] >= 2.2 * v["tension_share"] * effective:
        ctx.warn(
            "no_net_tension",
            "The permanent compression is above the tension from traffic: no fatigue damage is expected.",
        )
        return out
    if largest <= v["fatigue_threshold"]:
        ctx.warn("infinite_life", "The largest stress range is below the fatigue threshold: the life is not limited.")
        return out
    growth = v["traffic_growth"]

    def years(factor):
        now = factor * v["detail_constant"] / (365.0 * v["cycles_per_truck"] * v["single_lane_trucks"] * effective**3)
        if growth == 0.0:
            return now
        return log(now * growth * (1.0 + growth) ** (age - 1.0) + 1.0) / log(1.0 + growth)

    def index(life):
        members = v["load_path_members"]
        path = 0.8 if members <= 2.0 else 0.9 if members == 3.0 else 1.0
        spans = 1.0 if v["continuous"] == "yes" else 0.9
        return (life - age) / max(life, 100.0) * path * spans * _ROUTE[v["route"]]

    life = years(v["life_factor"])
    out |= {"life": life, "remaining_life": life - age, "serviceability_index": index(life)}
    if v["mean_life_factor"] is not None:
        middle = 2.19 * years(v["mean_life_factor"])
        gone = _NORMAL.cdf((log(age / middle) + 0.27) / 0.73) if age > 0.0 else 0.0
        keep = _KEEP[v["life_level"]]
        updated = middle * exp(0.73 * _NORMAL.inv_cdf(keep * (1.0 - gone) + gone) - 0.27)
        out |= {
            "updated_life": updated,
            "updated_remaining_life": updated - age,
            "updated_index": index(updated),
            "elapsed_probability": gone,
        }
    if life < age:
        ctx.warn(
            "life_used_up",
            "The estimated life is shorter than the present age. Refine the estimate, inspect or retrofit.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Remaining fatigue life of a steel bridge detail (AASHTO MBE)",
        version="1.0.0",
        summary="Total and remaining fatigue life in years from the truck traffic, the fatigue serviceability index and the life updated for a detail without cracks.",
        keywords=(
            "remaining fatigue life steel bridge MBE",
            "fatigue serviceability index Q",
            "evaluation 1 life evaluation 2 life mean life",
            "updated fatigue life no cracking found truncated distribution",
            "钢桥 剩余疲劳寿命 评估",
            "疲劳服役指数 既有桥梁",
            "细节 寿命 卡车交通量增长",
        ),
        inputs=(
            Param(
                "stress_range",
                "Unfactored stress range from the fatigue truck, with its dynamic load allowance.",
                unit="MPa",
                symbol="f_r",
                required=False,
                **_POS,
            ),
            Param(
                "measured_range",
                "Effective stress range from strain records, used in place of the calculated one.",
                unit="MPa",
                symbol="f_m",
                required=False,
                **_POS,
            ),
            Param(
                "estimate_factor",
                "Partial load factor of the stress range estimate.",
                unit="1",
                symbol="R_s",
                default=1.0,
                default_reason="Simplified analysis with the code truck. The manual gives 0.95 and 0.90 for better data, and 0.85 for measured strains.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "detail_constant",
                "Constant A of the detail category. 1 ksi³ = 327.7 MPa³.",
                unit="MPa^3",
                symbol="A",
                **_POS,
            ),
            Param(
                "fatigue_threshold",
                "Constant amplitude fatigue threshold of the detail category.",
                unit="MPa",
                symbol="F_TH",
                **_POS,
            ),
            Param(
                "life_factor",
                "Resistance factor of the chosen life level and detail category.",
                unit="1",
                symbol="R_R",
                default=1.0,
                default_reason="Minimum life.",
                **_POS,
            ),
            Param(
                "life_level",
                "Life level that belongs to the resistance factor.",
                kind="choice",
                choices=("minimum", "evaluation_1", "evaluation_2", "mean"),
                default="minimum",
                default_reason="Goes with the resistance factor 1.0.",
            ),
            Param(
                "mean_life_factor",
                "Resistance factor of the mean life. It gives the updated life of a detail without cracks.",
                unit="1",
                symbol="R_Rm",
                required=False,
                **_POS,
            ),
            Param("single_lane_trucks", "Present trucks per day in a single lane.", unit="1", symbol="ADTT_SL", **_POS),
            Param("trucks_per_day", "Present trucks per day in both directions.", unit="1", symbol="ADTT", **_POS),
            Param(
                "traffic_growth",
                "Yearly growth of the traffic as a fraction.",
                unit="1",
                symbol="g",
                default=0.0,
                default_reason="Constant traffic.",
                hard_min=0.0,
                hard_max=0.2,
            ),
            Param("age", "Present age of the detail in years.", unit="1", symbol="a", hard_min=0.0, hard_max=300.0),
            Param(
                "cycles_per_truck",
                "Stress cycles per truck.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="Value used in the example for a simple span.",
                **_POS,
            ),
            Param(
                "member",
                "Direction of the member. A transverse member takes no factor for trucks side by side.",
                kind="choice",
                choices=("longitudinal", "transverse"),
                default="longitudinal",
                default_reason="Main girder.",
            ),
            Param("span", "Span length.", unit="m", symbol="L", **_POS),
            Param(
                "lanes",
                "Number of striped lanes.",
                unit="1",
                symbol="n_L",
                default=2,
                default_reason="Two lanes.",
                whole=True,
                hard_max=12.0,
                **_POS,
            ),
            Param(
                "tension_share",
                "Share of the effective stress range that is tension.",
                unit="1",
                symbol="k_t",
                default=1.0,
                default_reason="The whole range is tension.",
                hard_max=1.0,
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
                "load_path_members",
                "Number of members that share the load.",
                unit="1",
                symbol="n_G",
                default=4,
                default_reason="Four or more girders.",
                whole=True,
                hard_max=50.0,
                **_POS,
            ),
            Param(
                "continuous",
                "Whether the span is continuous.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Simple span.",
            ),
            Param(
                "route",
                "Importance of the route: 'major' for interstate, major arterial or other critical routes, 'secondary' for secondary arterials and urban areas, 'rural' for rural or low traffic roads.",
                kind="choice",
                choices=("major", "secondary", "rural"),
                default="major",
                default_reason="Cautious choice.",
            ),
        ),
        outputs=(
            Output("life", "Total fatigue life in years.", "1", "Y"),
            Output(
                "remaining_life",
                "Remaining life in years. Negative when the estimate is shorter than the age.",
                "1",
                "Y_rem",
            ),
            Output("serviceability_index", "Fatigue serviceability index.", "1", "Q"),
            Output("updated_life", "Life in years, updated because no crack was found.", "1", "Y_u"),
            Output("updated_remaining_life", "Remaining life in years after the update.", "1", "Y_ur"),
            Output("updated_index", "Fatigue serviceability index after the update.", "1", "Q_u"),
            Output("infinite_life_ratio", "Largest stress range over the fatigue threshold.", "1", "η_inf"),
            Output("effective_range", "Effective stress range.", "MPa", "f_eff", intermediate=True),
            Output("largest_range", "Largest stress range.", "MPa", "f_max", intermediate=True),
            Output("presence_factor", "Factor for trucks side by side.", "1", "R_p", intermediate=True),
            Output(
                "elapsed_probability",
                "Probability of a life shorter than the present age, before the update.",
                "1",
                "P",
                intermediate=True,
            ),
        ),
        formulas=(
            "R_p = 0.988 + 6.87e-5·L + 4.01e-6·ADTT + 0.0107/n_L, with L in ft",
            "f_eff = R_p·R_s·0.8·f_r; f_max = R_p·1.75·f_r",
            "f_eff = R_s·f_m; f_max = 2.2·f_m (measured)",
            "Y = ln(R_R·A/(365·n·ADTT_SL·f_eff³)·g·(1+g)^(a−1) + 1)/ln(1+g)",
            "Q = (Y − a)/max(Y, 100)·G·R·I",
            "P = Φ((ln(a/(2.19·Y_m)) + 0.27)/0.73)",
            "Y_u = 2.19·Y_m·exp(0.73·Φ⁻¹(x·(1−P) + P) − 0.27)",
        ),
        assumptions=(
            "The life follows a lognormal distribution, as in the source.",
            "The traffic grows by a fixed rate from the first year on.",
            "Factors: G = 0.8, 0.9, 1.0 for up to 2, 3, more members; R = 0.9 or 1.0; I = 0.9, 0.95, 1.0. x = 0.039, 0.074, 0.12, 0.18 for the four life levels.",
        ),
        limitations=(
            "For details without visible cracks. The update is valid only when an inspection found no crack.",
            "Only stress in the plane of the plates. Fatigue from distortion has no life estimate.",
            "Detail category values and resistance factors come from the specification and are inputs.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "fatigue_fracture",
                "8.1 to 8.4",
                "Equations 8.1.1.2-1 to 8.4.3.2.3-2 and the examples in 8.3.3 and 8.4.3.2.4.",
            ),
        ),
        related=(
            "mechanical/G-7195",
            "mechanical/G-7656",
            "mechanical/G-7190",
        ),
        formula=_formula,
    )
)
