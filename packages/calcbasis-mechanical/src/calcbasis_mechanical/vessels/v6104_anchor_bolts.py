"""mechanical/V-6104 — anchor bolts of a vertical vessel by the simplified method (bolts on a circle)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6104"
G = 9.80665

THEORY = Source(
    title="Anchor bolt load of a vertical vessel with the neutral axis on the centre line (simplified method): "
    "Brownell, L. E., and Young, E. H., Process Equipment Design, Wiley, 1959, chapter 10; also in Moss, "
    "Pressure Vessel Design Manual, and NB/T 47041",
    license_status="method_cited",
    note="N bolts equally spaced on a circle of diameter D_b resist the moment like a thin ring: the section "
    "modulus of the bolt group is N·D_b/4 per unit bolt area, so the largest bolt tension is "
    "T = 4·M/(N·D_b) − W/N, with the weight relieving every bolt equally. This is exact statics for three or "
    "more bolts rotating about the centre line; it ignores the concrete compression zone, which the full "
    "method (neutral axis shifted towards the compression side) includes. The formula is restated from "
    "memory and follows from statics; the books and the standard were not read.",
)


def _formula(v, ctx):
    count, circle = v["bolt_count"], v["bolt_circle_diameter"]
    weight = v["mass"] * G  # N
    moment = v["overturning_moment"] * 1e6  # N·mm
    uplift = 4.0 * moment / (count * circle) - weight / count  # N per bolt
    tension = max(uplift, 0.0)
    allowable = v["allowable_bolt_stress"]
    out = {
        "bolt_tension": tension / 1e3,
        "required_root_area": tension / allowable,
        "net_uplift_per_bolt": uplift / 1e3,
        "moment_load_per_bolt": 4.0 * moment / (count * circle) / 1e3,
        "weight_per_bolt": weight / count / 1e3,
    }
    if uplift <= 0.0:
        ctx.warn(
            "no_uplift",
            "The weight outweighs the moment: there is no uplift and the bolts only locate the vessel. Codes "
            "and practice still ask for a minimum number and size.",
        )
    area = v["bolt_root_area"]
    if area is not None:
        out["bolt_stress"] = tension / area
        out["utilisation"] = tension / area / allowable
        if out["utilisation"] > 1.0:
            ctx.warn(
                "bolts_overstressed",
                f"Bolt stress {out['bolt_stress']:.4g} MPa exceeds the allowable {allowable:.4g} MPa: use more "
                "or larger bolts, or a larger bolt circle.",
            )
    if count % 4:
        ctx.warn("bolt_count_not_multiple_of_four", "Anchor bolts are normally used in multiples of four.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Anchor bolts of a vertical vessel: simplified method",
        version="1.0.0",
        summary=(
            "Largest anchor bolt tension of a skirt- or leg-supported vertical vessel from the overturning "
            "moment and the weight, with the bolts equally spaced on a circle and the neutral axis on the "
            "centre line; required root area, and stress and utilisation of a chosen bolt."
        ),
        keywords=(
            "anchor bolts",
            "anchor bolt tension",
            "foundation bolts",
            "bolt circle",
            "uplift",
            "overturning moment",
            "skirt base",
            "地脚螺栓",
            "地脚螺栓拉力",
            "地脚螺栓根径面积",
            "基础螺栓",
            "倾覆",
        ),
        inputs=(
            Param(
                "overturning_moment",
                "Moment at the base from wind or earthquake.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
            ),
            Param(
                "mass",
                "Mass that relieves the bolts in this load case: the smallest that can occur with the moment "
                "(empty or erected, without contents).",
                unit="kg",
                symbol="m",
                hard_min=0.0,
            ),
            Param("bolt_count", "Number of anchor bolts.", unit="1", symbol="N", whole=True, hard_min=3.0),
            Param(
                "bolt_circle_diameter",
                "Diameter of the bolt circle.",
                unit="mm",
                symbol="D_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_bolt_stress",
                "Allowable tensile stress of the bolts on the root area for this load case, from the design "
                "code. No default.",
                unit="MPa",
                symbol="S_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_root_area",
                "Root (tensile stress) area of one bolt, corroded if a corrosion allowance applies (optional).",
                unit="mm**2",
                symbol="A_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bolt_tension", "Largest tension in a bolt (zero without uplift).", "kN", "T"),
            Output("required_root_area", "Root area needed per bolt.", "mm**2", "A_req"),
            Output("bolt_stress", "Stress in the chosen bolt.", "MPa", "σ_b"),
            Output("utilisation", "Bolt stress over the allowable.", "1", "σ_b/S_b"),
            Output(
                "net_uplift_per_bolt",
                "4·M/(N·D_b) − W/N; negative when the weight holds the vessel down.",
                "kN",
                "T_net",
                intermediate=True,
            ),
            Output("moment_load_per_bolt", "4·M/(N·D_b).", "kN", "T_M", intermediate=True),
            Output("weight_per_bolt", "W/N.", "kN", "T_W", intermediate=True),
        ),
        formulas=(
            "T = 4·M/(N·D_b) − W/N, W = m·g   (not less than zero)",
            "A_req = T/S_b, σ_b = T/A_b",
        ),
        assumptions=(
            "Bolts equally spaced on one circle; the base rotates about the vessel centre line; no preload.",
            "The shear at the base is carried by friction or by other means, not by bolt tension.",
        ),
        limitations=(
            "Conservative for the bolts against the full method with a concrete compression zone, but it "
            "gives no concrete bearing pressure and no base ring thickness.",
            "No bolt shear, no anchorage length or concrete breakout check, no fatigue from vortex shedding.",
        ),
        sources=(THEORY,),
        related=("mechanical/V-6101", "mechanical/V-6304", "mechanical/V-6305"),
        formula=_formula,
    )
)
