"""mechanical/A-5201 — aluminium plate girders in bending (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    CLASS,
    EN_NOTE,
    EPS,
    GAMMA_1,
    PROOF,
    RHO_O,
    bad,
    choice,
    en1999,
    load,
    local_factor,
    need,
    optional,
    outside,
    passes,
    positive,
)

CALC_ID = "mechanical/A-5201"


def _formula(v, ctx):
    top, bottom = (v["top_width"], v["top_thickness"]), (v["bottom_width"], v["bottom_thickness"])
    depth, web, extent = v["web_depth"], v["web_thickness"], v["haz_extent"]
    weak = need(v, "haz_proof_factor", "A girder with soft zones") if extent > 0.0 else 1.0
    if min(top[0], bottom[0]) <= web:
        raise bad("A flange must be wider than the web is thick.", "Check the sizes.")
    eps = sqrt(250.0 / v["proof_strength"])
    whole = depth + top[1] + bottom[1]
    edge = min(extent, depth / 2.0)

    def flange(size, share):
        soft = min(size[0], web + 2.0 * extent)
        return share * (size[0] - soft) + min(share, weak) * soft

    def moduli(upper, lower, pressed, share, softened):
        """Upper and lower elastic modulus; the web has thickness share*web over the pressed depth at the top."""
        strips = [(upper, top[1], top[1] / 2.0), (lower, bottom[1], whole - bottom[1] / 2.0)]
        cuts = sorted({0.0, edge, pressed, depth - edge, depth})
        for start, stop in zip(cuts, cuts[1:], strict=False):
            middle = (start + stop) / 2.0
            part = share if middle < pressed else 1.0
            if softened and (middle < edge or middle > depth - edge):
                part = min(part, weak)
            strips.append((part * web, stop - start, top[1] + middle))
        area = sum(b * h for b, h, _ in strips)
        level = sum(b * h * y for b, h, y in strips) / area
        inertia = sum(b * h * (h * h / 12.0 + (y - level) ** 2) for b, h, y in strips)
        return min(inertia / level, inertia / (whole - level)), level

    outstand = ("outstand", v["buckling_class"], v["welds"])
    slender = (top[0] - web) / 2.0 / top[1]
    flange_share = local_factor(*outstand, slender / eps)
    _, level = moduli(flange_share * top[0], bottom[0], 0.0, 1.0, False)
    pressed = level - top[1]
    if not 0.0 < pressed < depth:
        raise outside(CALC_ID, "the neutral axis does not lie in the web.", "Make the flanges more alike.")
    ratio = -(depth - pressed) / pressed
    gradient = 0.7 + 0.3 * ratio if ratio > -1.0 else 0.8 / (1.0 - ratio)
    beta = gradient * depth / web
    web_share = local_factor("internal", v["buckling_class"], v["welds"], beta / eps)
    net, _ = moduli(flange(top, 1.0), flange(bottom, 1.0) - v["hole_width"], 0.0, 1.0, True)
    effective, axis = moduli(flange(top, flange_share), flange(bottom, 1.0), pressed, web_share, True)
    if net <= 0.0:
        raise outside(CALC_ID, "the holes leave no net section in the tension flange.", "Check hole_width.")
    strength = v["proof_strength"] / v["gamma_m1"] / 1.0e6
    first, second = net * strength, effective * strength
    bay = v["moment"] if v["bay_moment"] is None else v["bay_moment"]
    if bay > v["moment"] * (1.0 + EPS):
        raise bad("bay_moment is above the largest moment.", "Check the two moments.")
    use = max(v["moment"] / first, bay / second)
    passes(ctx, use, "The girder")
    return {
        "utilization": use,
        "yield_resistance": first,
        "buckling_resistance": second,
        "net_modulus": net,
        "effective_modulus": effective,
        "flange_factor": flange_share,
        "web_factor": web_share,
        "neutral_axis": axis,
        "stress_ratio": ratio,
        "web_slenderness": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium plate girders in bending (EN 1999-1-1)",
        version="1.0.1",
        summary=(
            "Bending resistance of a welded aluminium I-girder with a slender web and unequal flanges, by "
            "Eurocode 9: yielding at the most stressed section, and local buckling with softening from the "
            "welds within a bay."
        ),
        keywords=(
            "aluminium plate girder bending resistance",
            "slender web girder aluminum effective section modulus",
            "EN 1999 6.7.2 plate girder",
            "铝合金 板梁 受弯承载力",
            "欧标 焊接铝板梁 有效截面",
        ),
        inputs=(
            load("moment", "Largest design moment.", "kN*m", "M_Ed"),
            load(
                "bay_moment",
                (
                    "Moment at 0.4·a from the more stressed end of the bay, a being the distance between stiffeners "
                    "across the web. Without it the largest moment is used."
                ),
                "kN*m",
                "M_a",
                required=False,
            ),
            positive("top_width", "Width of the compression flange.", "mm", "b_f1"),
            positive("top_thickness", "Thickness of the compression flange.", "mm", "t_f1"),
            positive("bottom_width", "Width of the tension flange.", "mm", "b_f2"),
            positive("bottom_thickness", "Thickness of the tension flange.", "mm", "t_f2"),
            positive("web_depth", "Depth of the web between the flanges.", "mm", "h_w"),
            positive("web_thickness", "Web thickness.", "mm", "t_w"),
            CLASS,
            choice(
                "welds",
                "yes if web and flanges are welded together.",
                "no",
                "yes",
                default="yes",
                default_reason="Usual for plate girders.",
            ),
            load(
                "haz_extent",
                "Extent of the soft zone from each weld (A-1204).",
                "mm",
                "b_haz",
                default=0.0,
                default_reason="No softening; not on the safe side for welded alloys that soften.",
            ),
            optional(RHO_O),
            load(
                "hole_width",
                "Total width of the holes in the tension flange.",
                "mm",
                "b_h",
                default=0.0,
                default_reason="No holes.",
            ),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("yield_resistance", "Resistance to yielding.", "kN*m", "M_o1"),
            Output("buckling_resistance", "Resistance with local buckling.", "kN*m", "M_o2"),
            Output("net_modulus", "Section modulus for yielding.", "mm**3", "W_net"),
            Output("effective_modulus", "Section modulus with local buckling.", "mm**3", "W_eff"),
            Output("flange_factor", "Factor on the thickness of the compression flange.", "1", "ρ_f"),
            Output("web_factor", "Factor on the thickness of the pressed part of the web.", "1", "ρ_w"),
            Output("neutral_axis", "Distance from the top to the neutral axis of the effective section.", "mm", "z_1"),
            Output("stress_ratio", "Stress at the lower over the upper edge of the web.", "1", "ψ", intermediate=True),
            Output("web_slenderness", "Slenderness parameter of the web.", "1", "β_w", intermediate=True),
        ),
        formulas=(
            "flange: β_f = (b_f1 − t_w)/(2·t_f1), ρ_f as in A-1605",
            "web: β_w = η·h_w/t_w, η = 0.70 + 0.30·ψ for ψ > −1, otherwise 0.80/(1 − ψ)",
            "soft zones: thickness ρ_o·t; in compression min(ρ_o; ρ)·t",
            "W_net: soft zones and holes; W_eff: soft zones, ρ_f and ρ_w, no holes",
            "M_o1 = W_net·f_o/γ_M1, M_o2 = W_eff·f_o/γ_M1",
            "U = max(M_Ed/M_o1; M_a/M_o2)",
        ),
        assumptions=(
            "The compression flange is held sideways. All parts have the same strength.",
            (
                "ψ is found once, with the reduced compression flange and the full web, as the code permits. No "
                "further rounds are made."
            ),
        ),
        limitations=(
            EN_NOTE,
            ("Webs with stiffeners along the girder are not covered; their stiffeners need the check of 6.7.3."),
            (
                "Also check shear (A-5203), shear with bending (A-5205) and the web against folding in of the "
                "flange (A-5206)."
            ),
        ),
        sources=(en1999("6.7.1 and 6.7.2", "Plate girders under in-plane bending."),),
        related=(
            "mechanical/A-5203",
            "mechanical/A-5205",
            "mechanical/A-5206",
        ),
        formula=_formula,
    )
)
