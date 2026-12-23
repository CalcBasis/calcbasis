"""mechanical/A-9107 — screws and blind rivets in aluminium sheeting (EN 1999-1-4)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, bad, choice, load, need, outside, passes, positive

CALC_ID = "mechanical/A-9107"
PLACE = {"centre": 1.0, "quarter_point": 0.9, "two_quarter_points": 0.7, "one_flange_support": 0.7}
WASHER = {"steel": 1.0, "aluminium": 0.8}


def _bearing(v, strength):
    """(8.2) and (8.9) without the partial factor, N."""
    d, sheet, support = v["diameter"], v["sheet_thickness"], v["support_thickness"]
    if v["support"] == "timber":
        return 1.5 * strength * sheet * d
    t = min(sheet, support)
    most = 1.5 * strength * t * d
    equal = min(2.5 * strength * sqrt(t**3 * d), most)
    share = min(1.0, (support / t - 1.0) / 1.5)
    return equal + share * (most - equal)


def _formula(v, ctx):
    rivet, d, sheet = v["fastener"] == "blind_rivet", v["diameter"], v["sheet_thickness"]
    support, factor = v["support"], v["gamma_m3"]
    if rivet and not 2.6 * (1.0 - EPS) <= d <= 6.4 * (1.0 + EPS):
        raise outside(CALC_ID, "Blind rivets are covered from 2.6 to 6.4 mm.", "Use test results.")
    if rivet and support == "timber":
        raise outside(CALC_ID, "Blind rivets do not hold in timber.", "Use screws.")
    if not rivet and (d < 5.5 * (1.0 - EPS) or (support == "timber" and d > 8.0 * (1.0 + EPS))):
        raise outside(CALC_ID, "Screws need at least 5.5 mm, in timber at most 8 mm.", "Use test results.")
    if v["sheet_proof_strength"] > v["sheet_ultimate_strength"] * (1.0 + EPS):
        raise bad("The proof strength is above the ultimate strength.", "Check the two strengths of the sheet.")
    ultimate = v["sheet_ultimate_strength"]
    weaker = ultimate
    if support != "timber":
        need(v, "support_thickness", "A metal support")
        weaker = min(ultimate, need(v, "support_ultimate_strength", "A metal support"))
    out = {"bearing_resistance": _bearing(v, min(weaker, 260.0)) / factor / 1.0e3}
    shear = [out["bearing_resistance"]]
    if v["net_area"] is not None:
        out["net_resistance"] = v["net_area"] * ultimate / factor / 1.0e3
        shear.append(out["net_resistance"])
    tension, own_tension = [], None
    if rivet:
        own_shear, own_tension = 38.0 * d * d / factor / 1.0e3, 47.0 * d * d / factor / 1.0e3
    else:
        area = need(v, "stress_area", "A screw")
        own_shear, own_tension = 380.0 * area / factor / 1.0e3, 560.0 * area / factor / 1.0e3
    out["fastener_shear"], out["fastener_tension"] = own_shear, own_tension
    if v["tension_force"] > 0.0:
        if sheet > 1.5 * (1.0 + EPS):
            raise outside(CALC_ID, "Pull-through is covered for sheets up to 1.5 mm.", "Use test results.")
        head = need(v, "head_diameter", "Pull-through")
        place = PLACE[v["position"]]
        if v["position"] == "quarter_point" and (v["flange_width"] or 151.0) > 150.0 * (1.0 + EPS):
            place = 0.7
        if rivet:
            if head < 9.5 * (1.0 - EPS):
                raise outside(CALC_ID, "The rivet head is below 9.5 mm.", "Use a larger head.")
            pull = 2.35 * place * sheet * min(v["sheet_proof_strength"], 220.0)
        else:
            if head < 14.0 * (1.0 - EPS):
                raise outside(CALC_ID, "The washer is below 14 mm.", "Use a washer of at least 14 mm, 1 mm thick.")
            span = need(v, "span", "Pull-through at a screw")
            bending = 1.0
            if ultimate >= 215.0 and v["support_place"] == "inner":
                bending = 1.0 if span < 1.5 else 0.5 if span > 4.5 else 1.25 - span / 6.0
            pull = 6.1 * bending * place * WASHER[v["washer"]] * sheet * min(ultimate, 260.0)
            pull *= sqrt(min(head, 30.0) / 22.0)
            if v["profile_depth"] is not None and v["profile_depth"] < 25.0:
                pull *= 0.7
        out["pull_through"] = pull / factor / 1.0e3
        tension.append(out["pull_through"])
        if support == "timber":
            ctx.warn("timber", "Check the hold of the screw in the timber to EN 1995-1-1.")
        else:
            thick = v["support_thickness"]
            if rivet:
                proof = need(v, "support_proof_strength", "Pull-out of a rivet")
                out_ = (
                    0.47 * min(thick, 6.0) * d * min(proof, 350.0)
                    if support == "steel"
                    else 0.20 * min(thick, 6.0) * d * min(proof, 220.0)
                )
            else:
                if not 6.25 * (1.0 - EPS) <= d <= 6.5 * (1.0 + EPS):
                    raise outside(CALC_ID, "Pull-out is covered for screws from 6.25 to 6.5 mm.", "Use test results.")
                most, top = (5.0, 400.0) if support == "steel" else (6.0, 250.0)
                out_ = 0.95 * min(v["support_ultimate_strength"], top) * sqrt(min(thick, most) ** 3 * d)
            out["pull_out"] = out_ / factor / 1.0e3
            tension.append(out["pull_out"])
    force, pull_force = v["shear_force"], v["tension_force"]
    uses = [force / min(shear) + (pull_force / min(tension) if tension else 0.0), force / own_shear]
    uses.append(pull_force / own_tension)
    out["interaction"] = uses[0]
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The fastener")
    if own_shear < min(shear):
        ctx.warn("fastener_shears", "The fastener shears before the sheet gives way. Do not count on equal sharing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Screws and blind rivets in aluminium sheeting (EN 1999-1-4)",
        version="1.0.0",
        summary=(
            "Shear, pull-through and pull-out resistance of self-tapping screws and blind rivets in thin aluminium "
            "sheeting on metal or timber supports by Eurocode 9 part 1-4."
        ),
        keywords=(
            "self-tapping screw aluminium sheeting pull-through",
            "blind rivet aluminum sheet shear resistance",
            "pull-out screw aluminium cladding wind uplift",
            "铝合金薄板 自攻螺钉 拉穿 拉脱",
            "EN 1999-1-4 抽芯铆钉 承载力",
        ),
        inputs=(
            choice(
                "fastener",
                "screw for self-tapping and self-drilling steel screws, blind_rivet for aluminium blind rivets.",
                "screw",
                "blind_rivet",
            ),
            choice("support", "Material of the part below the sheet.", "aluminium", "steel", "timber"),
            load("shear_force", "Design shear force on one fastener.", "kN", "F_v,Ed"),
            load("tension_force", "Design tension force on one fastener.", "kN", "F_t,Ed"),
            positive("diameter", "Nominal diameter of the fastener.", "mm", "d"),
            positive("sheet_thickness", "Thickness of the sheet under the head.", "mm", "t"),
            positive("sheet_ultimate_strength", "Ultimate strength of the sheet.", "MPa", "f_u"),
            positive("sheet_proof_strength", "0.2 % proof strength of the sheet.", "MPa", "f_o"),
            positive("support_thickness", "Thickness of a metal support.", "mm", "t_s", required=False),
            positive(
                "support_ultimate_strength", "Ultimate strength of a metal support.", "MPa", "f_u,s", required=False
            ),
            positive(
                "support_proof_strength",
                "Yield or 0.2 % proof strength of the support, for pull-out of rivets.",
                "MPa",
                "f_o,s",
                required=False,
            ),
            positive("stress_area", "Stress area of the screw.", "mm**2", "A_s", required=False),
            positive(
                "net_area", "Net area of the sheet that belongs to the fastener.", "mm**2", "A_net", required=False
            ),
            positive("head_diameter", "Diameter of the washer or rivet head.", "mm", "d_w", required=False),
            choice(
                "washer",
                "Material of the washer of a screw.",
                *WASHER,
                default="steel",
                default_reason="Carbon or stainless steel washer, the usual one.",
            ),
            choice(
                "position",
                "centre: one fastener in the middle of the flange. quarter_point: one beside the middle. "
                "two_quarter_points: two side by side. one_flange_support: support held by one flange only, such as a "
                "Z-purlin.",
                *PLACE,
                default="centre",
                default_reason="One fastener in the middle of the trough.",
            ),
            positive(
                "flange_width", "Width of the flange, for a fastener beside the middle.", "mm", "b_u", required=False
            ),
            positive("span", "Span of the sheeting, for pull-through at screws.", "m", "L", required=False),
            choice(
                "support_place",
                "inner for a support where the sheeting is in bending, end for an end support or a fastener in the "
                "upper flange.",
                "inner",
                "end",
                default="inner",
                default_reason="The safe choice.",
            ),
            positive("profile_depth", "Depth of the sheeting, if below 25 mm.", "mm", "h", required=False),
            positive(
                "gamma_m3",
                "Partial factor for joints.",
                "1",
                "γ_M3",
                default=1.25,
                default_reason="Recommended value of EN 1999-1-4, section 2.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("bearing_resistance", "Bearing resistance.", "kN", "F_b,Rd"),
            Output("net_resistance", "Resistance of the net section.", "kN", "F_net,Rd"),
            Output("pull_through", "Pull-through resistance.", "kN", "F_p,Rd"),
            Output("pull_out", "Pull-out resistance.", "kN", "F_o,Rd"),
            Output("fastener_shear", "Shear resistance of the fastener itself.", "kN", "F_v,Rd"),
            Output("fastener_tension", "Tension resistance of the fastener itself.", "kN", "F_t,Rd"),
            Output("interaction", "Sum for shear and tension.", "1", "U_1", intermediate=True),
        ),
        formulas=(
            "F_b,Rd = 2.5·f_m·√(t³·d)/γ_M3 ≤ F_b2 for t_s = t, linear up to t_s = 2.5·t",
            "F_b2 = 1.5·f_m·t·d/γ_M3 = F_b,Rd for t_s ≥ 2.5·t and for timber",
            "F_net,Rd = A_net·f_u/γ_M3",
            "F_v,Rd = 380·A_s/γ_M3, F_t,Rd = 560·A_s/γ_M3 for screws",
            "F_v,Rd = 38·d²/γ_M3, F_t,Rd = 47·d²/γ_M3 for rivets",
            "F_p,Rd = 6.1·α_L·α_E·α_M·t·f_u·√(d_w/22)/γ_M3 (screw), 2.35·α_E·t·f_o/γ_M3 (rivet)",
            "α_L = 1 for f_u < 215 MPa or L < 1.5 m, 1.25 − L/6 up to 4.5 m, 0.5 beyond",
            "F_o,Rd = 0.95·f_u,s·√(t_s³·d)/γ_M3 for screws",
            "F_o,Rd = 0.47·t_s·d·f_o,s/γ_M3 (rivet in steel), 0.20·t_s·d·f_o,s/γ_M3 (in aluminium)",
            "U_1 = F_t,Ed/min(F_p,Rd, F_o,Rd) + F_v,Ed/min(F_b,Rd, F_net,Rd)",
            "U = max(U_1, F_v,Ed/F_v,Rd, F_t,Ed/F_t,Rd)",
        ),
        assumptions=(
            "Bearing goes in a straight line between the two thickness ratios. A support thinner than the sheet counts "
            "with its own thickness. f_m is the lower ultimate strength of the two parts.",
            "Strengths above the limits of the code are cut: 260 MPa for the sheet (220 for its proof strength at "
            "rivets); at pull-out 250 (aluminium) and 400 MPa (steel) for screws, 220 and 350 MPa for rivets.",
            "The factor for the place is 1.0, 0.9 (0.7 for flanges wider than 150 mm or of unknown width), 0.7 and 0.7.",
            "Aluminium washers count with 0.8. Sheeting less than 25 mm deep loses 30 % at screws.",
        ),
        limitations=(
            "Based on EN 1999-1-4:2007 with amendment A1:2011. A newer edition (EN 1999-1-4:2023) exists. Check which "
            "edition applies to your project.",
            "Mostly static loads. Fatigue from wind needs tests.",
            "Distances for bearing: 20 mm and 2·d at the end, 10 mm and 1.5·d at the edge, 30 mm and 4·d along, 20 mm "
            "and 2·d across the force.",
            "Rivets of EN AW-5019 in holes at most 0.1 mm wider. Screws of steel or stainless steel, holes as the maker "
            "says. The flange next to a screw is at most 200 mm wide.",
        ),
        sources=(
            Source(
                title="EN 1999-1-4:2007+A1:2011, Eurocode 9: Design of aluminium structures, cold-formed structural "
                "sheeting",
                publisher="CEN",
                license_status="method_cited",
                section="2 and 8, equations (8.1) to (8.15), tables 8.1 to 8.3",
                note="Joints with mechanical fasteners. Method cited; text not reproduced. Read from page images of a "
                "public online copy on 2026-12-23.",
            ),
        ),
        related=("mechanical/A-6101", "mechanical/A-9002", "mechanical/G-7310"),
        formula=_formula,
    )
)
