"""mechanical/G-6107 — GB 50017 dog-bone (reduced beam section) joints: geometry and design rules, 17.3.8."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6107"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
# (17.3.8-1) to (17.3.8-3): ranges as fractions of b_f, h_b, b_f
RANGES = {"a": (0.5, 0.75), "b": (0.65, 0.85), "c": (0.15, 0.25)}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="17.3.8, expressions (17.3.8-1) to (17.3.8-3) and figure 17.3.8",
    note="Dog-bone joints: when the analysis uses the unreduced section, multiply the drift limit of unbraced "
    "frames by 0.95 and the beam deflection limit by 0.90; the moment at the reduced section may be taken as "
    "0.80 times the beam end moment; beam linear stiffness 0.90 times the uniform-section value; strong column "
    "weak beam by (17.2.5-3) and (17.2.5-4); cut by machine; a = (0.5 to 0.75)b_f, b = (0.65 to 0.85)h_b, "
    "c = (0.15 to 0.25)b_f; arc radius r = (4c² + b²)/(8c) (figure 17.3.8). Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-20.",
)
OWN = Source(
    title="Reduced section properties and hinge position of a circular-cut dog-bone",
    publisher="CalcBasis",
    license_status="own_derivation",
    section="Derivation used here",
    note="r = (4c² + b²)/(8c) is the radius of an arc of chord b and sagitta c, so c is read as the cut depth at "
    "each flange edge and the narrowest flange width is b_f − 2c. The plastic modulus of the reduced section is "
    "W_p − 2c·t_f·(h_b − t_f) (both flanges cut on both edges, web unchanged), and the plastic hinge is placed at "
    "the middle of the cut, a + b/2 from the column face. AISC 358 chapter 5 was not read.",
)


def _formula(v, ctx):
    bf, hb, tf = v["flange_width"], v["beam_depth"], v["flange_thickness"]
    a, b, c = v["cut_start"], v["cut_length"], v["cut_depth"]
    if 2.0 * c >= bf:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cuts 2c = {2 * c:g} mm remove the whole flange.",
            hint="Use a cut depth c below b_f/2; 17.3.8 suggests c = 0.15 to 0.25 b_f.",
        )
    if 2.0 * tf >= hb:
        raise CalcError(
            "invalid_value",
            "Twice the flange thickness must be less than the beam depth.",
            hint="Check the beam depth and flange thickness.",
        )
    ratios = {"a": a / bf, "b": b / hb, "c": c / bf}
    out = {
        "cut_start_ratio": ratios["a"],
        "cut_length_ratio": ratios["b"],
        "cut_depth_ratio": ratios["c"],
        "cut_radius": (4.0 * c**2 + b**2) / (8.0 * c),
        "reduced_flange_width": bf - 2.0 * c,
        "hinge_distance": a + b / 2.0,
        "drift_limit_factor": 0.95,
        "deflection_limit_factor": 0.90,
        "stiffness_factor": 0.90,
    }
    outside = [
        f"{k}/{'h_b' if k == 'b' else 'b_f'} = {ratios[k]:.3f} (range {lo:g} to {hi:g})"
        for k, (lo, hi) in RANGES.items()
        if not lo - 1e-12 <= ratios[k] <= hi + 1e-12
    ]
    if outside:
        ctx.warn("outside_17_3_8_ranges", "Outside the ranges of (17.3.8-1) to (17.3.8-3): " + "; ".join(outside))
    wp = v["plastic_modulus"]
    if wp is not None:
        wr = wp - 2.0 * c * tf * (hb - tf)
        if wr <= 0.0:
            raise CalcError(
                "invalid_value",
                "The reduced plastic modulus is not positive; check W_p.",
                hint="Enter the plastic modulus of the whole section about the strong axis.",
            )
        out["reduced_plastic_modulus"] = wr
        out["modulus_ratio"] = wr / wp
        if v["yield_strength"] is not None:
            out["reduced_plastic_moment"] = wr * v["yield_strength"] / 1e6
    if v["end_moment"] is not None:
        out["reduced_section_moment"] = 0.80 * v["end_moment"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="GB 50017 dog-bone (reduced beam section) joint geometry (17.3.8)",
        version="1.0.0",
        summary=(
            "Checks the cut geometry of a dog-bone (reduced beam section) beam-to-column joint against GB 50017-"
            "2017 17.3.8 (a, b, c ranges), gives the arc radius, the narrowest flange width, the plastic hinge "
            "position at the middle of the cut, the reduced plastic modulus and moment, the 0.80 factor on the "
            "beam end moment for the reduced-section check, and the 0.95, 0.90 and 0.90 factors on drift, "
            "deflection limit and beam stiffness."
        ),
        keywords=(
            "GB 50017 17.3.8",
            "reduced beam section",
            "RBS",
            "dog-bone connection",
            "dogbone",
            "plastic hinge location",
            "seismic moment connection",
            "国标",
            "骨形节点",
            "狗骨式节点",
            "梁端削弱",
            "塑性铰外移",
        ),
        inputs=(
            Param("flange_width", "Beam flange width b_f.", unit="mm", symbol="b_f", **_POS),
            Param("beam_depth", "Beam depth h_b.", unit="mm", symbol="h_b", **_POS),
            Param("flange_thickness", "Beam flange thickness t_f.", unit="mm", symbol="t_f", **_POS),
            Param(
                "cut_start",
                "Distance a from the column face to the start of the cut.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
            ),
            Param("cut_length", "Length b of the cut along the beam.", unit="mm", symbol="b", **_POS),
            Param("cut_depth", "Depth c of the cut at each flange edge.", unit="mm", symbol="c", **_POS),
            Param(
                "plastic_modulus",
                "Plastic section modulus W_p of the uncut beam (optional).",
                unit="mm**3",
                symbol="W_p",
                required=False,
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength f_y of the beam, for the reduced plastic moment (optional).",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
            Param(
                "end_moment",
                "Beam end moment at the column face M_end (optional).",
                unit="kN*m",
                symbol="M_end",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("cut_radius", "r = (4c² + b²)/(8c).", "mm", "r"),
            Output("reduced_flange_width", "b_f − 2c.", "mm"),
            Output("hinge_distance", "a + b/2 from the column face.", "mm"),
            Output("reduced_section_moment", "0.80·M_end, the moment for the reduced-section check.", "kN*m"),
            Output("reduced_plastic_modulus", "W_p − 2c·t_f·(h_b − t_f).", "mm**3", "W_p,r"),
            Output("reduced_plastic_moment", "W_p,r·f_y.", "kN*m", "M_p,r"),
            Output("modulus_ratio", "W_p,r/W_p.", "1", intermediate=True),
            Output("cut_start_ratio", "a/b_f (0.5 to 0.75).", "1", intermediate=True),
            Output("cut_length_ratio", "b/h_b (0.65 to 0.85).", "1", intermediate=True),
            Output("cut_depth_ratio", "c/b_f (0.15 to 0.25).", "1", intermediate=True),
            Output("drift_limit_factor", "0.95 on the drift limit of unbraced frames.", "1", intermediate=True),
            Output("deflection_limit_factor", "0.90 on the beam deflection limit.", "1", intermediate=True),
            Output("stiffness_factor", "0.90 on the beam linear stiffness.", "1", intermediate=True),
        ),
        formulas=(
            "a = (0.5 to 0.75)b_f; b = (0.65 to 0.85)h_b; c = (0.15 to 0.25)b_f",
            "r = (4c² + b²)/(8c)   (figure 17.3.8)",
            "M_RBS = 0.80·M_end; drift × 0.95; deflection × 0.90; stiffness × 0.90",
            "W_p,r = W_p − 2c·t_f·(h_b − t_f); hinge at a + b/2",
        ),
        assumptions=("Both flanges are cut by the same circular arcs on both edges.",),
        limitations=(
            "The strong column weak beam checks (17.2.5-3, 17.2.5-4) are separate.",
            "AISC 358 chapter 5 and JGJ 99 were not read; only GB 50017 17.3.8 is followed.",
        ),
        sources=(GB_50017, OWN),
        related=("mechanical/G-6001", "mechanical/G-6007"),
        formula=_formula,
    )
)
