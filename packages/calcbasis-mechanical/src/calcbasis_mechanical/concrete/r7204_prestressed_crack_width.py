"""mechanical/R-7204 — Crack width of a prestressed member (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BOTTOM_FLANGE,
    CONCRETE_GRADE,
    TOP_FLANGE,
    flanges,
    strain_factor,
)
from ._prestress import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-7204"
# relative bond of tendons, Table 7.1.2-2
BOND = {
    "pretensioned_ribbed_bar": 1.0,
    "pretensioned_ribbed_wire": 0.8,
    "pretensioned_strand": 0.6,
    "grouted_ribbed_bar": 0.8,
    "grouted_strand": 0.5,
    "grouted_plain_wire": 0.4,
    "unbonded": None,
}


def _formula(v, ctx):
    b, h = v["width"], v["height"]
    tension = v["member"] == "tension"
    bond = BOND[v["tendon_type"]]
    ap = v["tendon_area"]
    bars = v["bar_count"] * math.pi * v["bar_diameter"] ** 2 / 4.0 if v["bar_count"] else 0.0
    if v["bar_count"] and v["bar_diameter"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the bars need bar_diameter.",
            hint="Enter the diameter, or leave the bars out.",
        )
    if bond is None and not bars:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: with unbonded tendons only plain bars hold the cracks small.",
            hint="Enter bar_count and bar_diameter.",
        )
    wide_top, thick_top, wide_low, thick_low = flanges(v, CALC_ID)
    counted = (0.3 if bond is None else 1.0) * ap
    force = v["zero_force"] * 1e3
    result = {}
    if tension:
        if v["axial_force"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a member in tension needs axial_force.",
                hint="Enter the characteristic axial force.",
            )
        zone = b * h + (wide_top - b) * thick_top + (wide_low - b) * thick_low
        stress = (v["axial_force"] * 1e3 - force) / (ap + bars)
        kind = 2.2
    else:
        given = {k: v[k] for k in ("moment", "zero_eccentricity", "bottom_distance", "tendon_edge")}
        missing = [k for k, x in given.items() if x is None]
        if bars and v["bar_edge"] is None:
            missing.append("bar_edge")
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a member in bending also needs {', '.join(missing)}.",
                hint="See the text of these inputs.",
            )
        zone = 0.5 * b * h + (wide_low - b) * thick_low
        edge = (counted * v["tendon_edge"] + bars * (v["bar_edge"] or 0.0)) / (counted + bars)
        depth = h - edge
        if edge >= v["bottom_distance"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the steel lies above the centroid.",
                hint="Turn the section so that the pulled edge is at the bottom.",
            )
        ep = v["bottom_distance"] - edge - v["zero_eccentricity"]
        reach = ep + v["moment"] * 1e6 / force
        if reach <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the prestressing force lies below the steel, and the moment is too small to crack the section.",
                hint="Check the section with mechanical/R-7202.",
            )
        part = (wide_top - b) * min(thick_top, 0.2 * depth) / (b * depth)
        arm = min(0.87 - 0.12 * (1.0 - part) * (depth / reach) ** 2, 0.87) * depth
        if arm < 0.58 * depth:
            # Below this point the code formula gives a larger stress for a smaller moment.
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the moment is too small for the lever arm of a cracked section (z = {arm / depth:.2f}·h_0, below 0.58·h_0).",
                hint="The section most likely stays closed. Check its edge stress with mechanical/R-7202.",
            )
        stress = (v["moment"] * 1e6 - force * (arm - ep)) / ((counted + bars) * arm)
        result.update({"lever_arm": arm, "load_distance": reach})
        kind = 1.5
    ratio = max((bars + (0.0 if bond is None else ap)) / zone, 0.01)
    rough = 1.0 if v["bar_surface"] == "ribbed" else 0.7
    top = low = 0.0
    if bars:
        top += v["bar_count"] * v["bar_diameter"] ** 2
        low += v["bar_count"] * rough * v["bar_diameter"]
    if bond is not None:
        if v["bundles"] is None or v["strand_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: bonded tendons need bundles and strand_diameter.",
                hint="One bundle is what lies in one duct. In a pretensioned member each strand is a bundle.",
            )
        size = math.sqrt(v["strands_per_bundle"]) * v["strand_diameter"]
        top += v["bundles"] * size**2
        low += v["bundles"] * bond * size
    even = top / low
    cover = min(max(v["cover"], 20.0), 65.0)
    if cover != v["cover"]:
        ctx.warn("cover_limited", "The formula uses a cover between 20 and 65 mm, so it does not follow your cover.")
    if stress <= 0.0:
        ctx.warn(
            "no_crack", "The steel gets no pull beyond the prestress under this load, so the section stays closed."
        )
        stress, uneven, width = 0.0, 0.2, 0.0
    else:
        uneven = strain_factor(v["concrete"], ratio, stress, v["repeated_load"] == "yes")
        width = kind * uneven * stress / v["steel_modulus"] * (1.9 * cover + 0.08 * even / ratio)
    if width > v["allowed_width"] * (1.0 + 1e-9):
        ctx.warn(
            "crack_too_wide",
            f"The crack width of {width:.3g} mm is above the limit of {v['allowed_width']:.3g} mm. Use more plain bars or more prestress.",
        )
    result.update(
        {
            "crack_width": width,
            "utilization": 100.0 * width / v["allowed_width"],
            "steel_stress": stress,
            "strain_factor": uneven,
            "steel_ratio": 100.0 * ratio,
            "equivalent_diameter": even,
            "tension_area": zone,
            "bar_area": bars,
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crack width of a prestressed member (GB/T 50010)",
        version="1.0.0",
        summary="Largest crack width of a prestressed member in bending or tension with bonded or unbonded tendons and plain bars under the characteristic load, to GB/T 50010, 7.1.2 and 7.1.4.",
        keywords=(
            "crack width",
            "prestressed concrete",
            "partial prestress",
            "unbonded tendon",
            "equivalent stress",
            "GB/T 50010",
            "裂缝宽度",
            "预应力混凝土",
            "等效应力",
            "三级裂缝控制",
            "部分预应力",
        ),
        inputs=(
            Param(
                "member",
                "bending: beams and slabs. tension: members in pure tension.",
                kind="choice",
                choices=("bending", "tension"),
                default="bending",
                default_reason="beams and slabs",
            ),
            positive(
                "moment", "Moment under the characteristic load, with the secondary moment.", "kN*m", "M_k", False
            ),
            positive(
                "axial_force", "Axial force under the characteristic load, for a member in tension.", "kN", "N_k", False
            ),
            positive("width", "Width of the section, or of its web.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
            CONCRETE_GRADE,
            positive(
                "zero_force",
                "Prestressing force when the concrete has no stress, after all losses (10.1.13): N_p of 10.1.7 with σ_p0 in place of the stress of the tendons.",
                "kN",
                "N_p0",
            ),
            Param(
                "zero_eccentricity",
                "Distance of this force below the centroid.",
                unit="mm",
                symbol="e_p0",
                required=False,
            ),
            positive(
                "bottom_distance", "Distance from the centroid of the section to the pulled edge.", "mm", "y_b", False
            ),
            positive(
                "tendon_area",
                "Area of the tendons in the tension zone, all tendons for a member in tension.",
                "mm**2",
                "A_p",
            ),
            not_negative(
                "tendon_edge", "Distance from the centre of these tendons to the pulled edge.", "mm", "a_p", False
            ),
            Param(
                "tendon_type",
                "Kind of tendon and how it is bonded.",
                kind="choice",
                choices=(
                    "pretensioned_ribbed_bar",
                    "pretensioned_ribbed_wire",
                    "pretensioned_strand",
                    "grouted_ribbed_bar",
                    "grouted_strand",
                    "grouted_plain_wire",
                    "unbonded",
                ),
            ),
            positive("bundles", "Number of bonded bundles. One bundle is what lies in one duct.", "1", "n_p", False),
            Param(
                "strands_per_bundle",
                "Number of strands or wires in one bundle.",
                unit="1",
                symbol="n_1",
                default=1.0,
                default_reason="single strands",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("strand_diameter", "Diameter of one strand, wire or bar of the tendons.", "mm", "d_p", False),
            positive("bar_count", "Number of plain bars in the tension zone.", "1", "n_s", False),
            positive("bar_diameter", "Diameter of these bars.", "mm", "d_s", False),
            not_negative("bar_edge", "Distance from the centre of these bars to the pulled edge.", "mm", "a_s", False),
            Param(
                "bar_surface",
                "Surface of the plain bars.",
                kind="choice",
                choices=("ribbed", "plain"),
                default="ribbed",
                default_reason="the usual bars",
            ),
            positive("cover", "Concrete between the outermost steel in tension and the surface.", "mm", "c_s"),
            Param(
                "steel_modulus",
                "Elastic modulus of the steel.",
                unit="MPa",
                symbol="E_s",
                default=200000.0,
                default_reason="ribbed bars; take 195000 MPa if there are only strands",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "repeated_load",
                "Whether the load repeats directly on the member. The steel strain then counts as even.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="steady loads",
            ),
            Param(
                "allowed_width",
                "Largest crack width that is allowed (Table 3.4.5).",
                unit="mm",
                symbol="w_lim",
                default=0.2,
                default_reason="prestressed members in environment 1; environment 2a needs 0.1 mm",
                hard_min=0.05,
                hard_max=0.4,
            ),
        ),
        outputs=(
            Output("crack_width", "Largest crack width with long-term effects.", "mm", "w_max"),
            Output("utilization", "Crack width over the limit.", "percent", "η"),
            Output("steel_stress", "Stress of the steel beyond the state without concrete stress.", "MPa", "σ_sk"),
            Output("lever_arm", "Distance between the pull in the steel and the push in the concrete.", "mm", "z"),
            Output("load_distance", "Distance of the push from the steel.", "mm", "e"),
            Output("strain_factor", "Factor for the uneven steel strain between cracks.", "1", "ψ"),
            Output("steel_ratio", "Bonded steel over the concrete area in tension, at least 1 %.", "percent", "ρ_te"),
            Output("equivalent_diameter", "Diameter that stands for all bonded steel.", "mm", "d_eq"),
            Output("tension_area", "Concrete area in tension that counts.", "mm**2", "A_te"),
            Output("bar_area", "Area of the plain bars.", "mm**2", "A_s"),
        ),
        formulas=(
            "w_max = α_cr·ψ·σ_sk/E_s·(1.9·c_s + 0.08·d_eq/ρ_te), α_cr = 1.5 in bending, 2.2 in tension",
            "Bending: σ_sk = [M_k − N_p0·(z − e_p)]/[(α_1·A_p + A_s)·z], α_1 = 1, or 0.3 for unbonded tendons",
            "z = [0.87 − 0.12·(1 − γ'_f)·(h_0/e)²]·h_0, e = e_p + M_k/N_p0, e_p = y_ps − e_p0",
            "y_ps = y_b − a, h_0 = h − a, a = (α_1·A_p·a_p + A_s·a_s)/(α_1·A_p + A_s)",
            "γ'_f = (b'_f − b)·h'_f/(b·h_0), h'_f ≤ 0.2·h_0",
            "Tension: σ_sk = (N_k − N_p0)/(A_p + A_s)",
            "ψ = 1.1 − 0.65·f_tk/(ρ_te·σ_sk), 0.2 ≤ ψ ≤ 1, ψ = 1 for repeated load",
            "ρ_te = (A_s + A_p)/A_te ≥ 0.01, without A_p if unbonded; bending: A_te = 0.5·b·h + (b_f − b)·h_f; tension: the whole section",
            "d_eq = (n_s·d_s² + n_p·d_b²)/(ν_s·n_s·d_s + ν_p·n_p·d_b), d_b = √n_1·d_p",
            "ν_s = 1.0 ribbed, 0.7 plain; ν_p = 1.0, 0.8, 0.6 for pretensioned ribbed bars, ribbed wires, strands; 0.8, 0.5, 0.4 for grouted ribbed bars, strands, plain wires",
            "η = w_max/w_lim, A_s = n_s·π·d_s²/4",
        ),
        assumptions=(
            "The centre of the steel is weighted with the areas that count in σ_sk.",
            "The cover counts as 20 to 65 mm.",
        ),
        limitations=(
            SCOPE,
            "For crack class three. In environment 2a the stress check of mechanical/R-7202 under the quasi-permanent load comes on top.",
            "In bending the moment must be large enough to open the section. Where the code formula gives a lever arm below 0.58·h_0, the calculation stops.",
            "Cracks from shrinkage, temperature and settlement are not covered.",
        ),
        sources=(
            gb50010("7.1.2, Tables 7.1.2-1 and 7.1.2-2", "Crack width and bond of the steel."),
            gb50010("7.1.4", "Equivalent stress of prestressed members."),
            gb50010("3.4.5", "Limits of the crack width."),
        ),
        related=(
            "mechanical/R-7202",
            "mechanical/R-7201",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)
