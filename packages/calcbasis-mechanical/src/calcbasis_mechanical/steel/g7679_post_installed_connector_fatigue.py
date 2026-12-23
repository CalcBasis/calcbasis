"""mechanical/G-7679 — fatigue of post-installed adhesive anchor shear connectors, after FHWA/TX-16/5-6719-01-1, 3.1.7."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import txdot_connectors

CALC_ID = "mechanical/G-7679"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361


def _formula(v, ctx):
    trucks, years, per_truck, stress = v["trucks"], v["years"], v["cycles_per_truck"], v["stress_range"]
    limit = 8.7e6 / (years * per_truck)
    yearly = 365.0 * per_truck * trucks
    out = {"cycles": yearly * years, "traffic_limit": limit}
    if trucks > limit:
        resistance = 15.0 * _KSI
        ctx.warn(
            "infinite_life_design",
            "The traffic calls for infinite life. The stress range must come from the Fatigue I load combination.",
        )
    else:
        resistance = (4.24e15 / out["cycles"]) ** (1.0 / 7.0) * _KSI
        ctx.warn(
            "finite_life_design",
            "The traffic allows a finite life. The stress range must come from the Fatigue II load combination.",
        )
        out["life"] = 4.24e15 / (stress / _KSI) ** 7 / yearly
    out |= {"fatigue_resistance": resistance, "utilisation": stress / resistance}
    if stress > resistance:
        ctx.warn(
            "fatigue_exceeded",
            "The stress range is above the fatigue resistance. Add connectors or move them away from the pier.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of post-installed adhesive anchor shear connectors",
        version="1.0.0",
        summary="Fatigue resistance, use and remaining life of bonded threaded rods that act as shear connectors under truck traffic.",
        keywords=(
            "post-installed shear connector fatigue life",
            "adhesive anchor connector fatigue resistance",
            "threaded rod shear connector stress range",
            "remaining fatigue life strengthened bridge connectors",
            "后装抗剪连接件 疲劳 寿命",
            "植筋式 螺杆 连接件 疲劳强度",
            "加固桥梁 连接件 应力幅",
        ),
        inputs=(
            Param("stress_range", "Shear stress range in the critical connector.", unit="MPa", symbol="Δf", **_POS),
            Param(
                "trucks",
                "Trucks per day in one lane, averaged over the remaining life.",
                unit="1",
                symbol="ADTT",
                **_POS,
            ),
            Param("years", "Remaining life that is wanted.", unit="1", symbol="Y", hard_max=200.0, **_POS),
            Param(
                "cycles_per_truck",
                "Stress cycles per truck: 1.0, or 1.5 within a tenth of the span from an interior support.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="Continuous spans above 12 m (40 ft), away from the interior supports.",
                hard_max=10.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilisation", "Stress range over the resistance. At most 1.", "1", "η_f"),
            Output("fatigue_resistance", "Fatigue resistance.", "MPa", "f_n"),
            Output("life", "Life in years at this stress range. Only for finite life design.", "1", "Y_a"),
            Output("cycles", "Stress cycles in the wanted life.", "1", "N"),
            Output("traffic_limit", "Traffic above which infinite life is needed, in trucks per day.", "1", "ADTT_lim"),
        ),
        formulas=(
            "ADTT_lim = 8 700 000/(Y·n)",
            "N = 365·Y·n·ADTT",
            "ADTT ≤ ADTT_lim: f_n = (4.24·10^15/N)^(1/7) in ksi",
            "ADTT > ADTT_lim: f_n = 15 ksi = 103.4 MPa",
            "Y_a = 4.24·10^15/(Δf^7·365·n·ADTT), with Δf in ksi",
        ),
        assumptions=("The connectors are ASTM A193 B7 threaded rods in a structural adhesive.",),
        limitations=(
            "The rules rest on tests of rods with a diameter of 19 and 22 mm (3/4 and 7/8 in).",
            "Find the stress range with a model that lets the deck slip. The report uses a spring of 900 kip/in (158 kN/mm) for each connector. A model without slip gives far too much.",
            "Fatigue of the girder itself is not covered.",
            "The report dates from 2016 and follows Load Factor Design of the AASHTO Standard Specifications of 2002. Check the rules that your project uses.",
        ),
        sources=(txdot_connectors("3.1.7 and Appendix A", "Equations 3.2 to 3.5 with the fatigue check of Girder B."),),
        related=("mechanical/G-7678",),
        formula=_formula,
    )
)
