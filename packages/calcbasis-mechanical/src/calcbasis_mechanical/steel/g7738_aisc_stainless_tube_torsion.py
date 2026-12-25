"""mechanical/G-7738 — stainless steel tube in torsion and shear, AISC 370-25 sections G3, G4, G8 and H3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7738"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _round_factor(slender, part, length, low, high, slope, last):
    # buckling coefficient of a round tube; part is (E/F_y) for a long tube or (E/F_y)/sqrt(length/D) for a short one
    power = 1.25 if length == "short" else 1.50
    root = 0.80 if length == "short" else 0.67
    if slender <= low * part**root:
        return 1.0
    if slender <= high * part**root:
        return 1.0 - 0.61 * (slope * sqrt(slender**power / part) - 0.23)
    return last * part / slender**power


def _formula(v, ctx):
    modulus, fy, wall = MODULUS[v["alloy_family"]], v["yield_strength"], v["wall_thickness"]
    out, stiff = {}, modulus / fy
    if v["shape"] == "round":
        outer = v["width"]
        if outer <= 2.0 * wall:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the wall fills the tube. No result is returned.",
                hint="Check the diameter and the wall thickness.",
            )
        if v["length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the length of the round tube is missing. No result is returned.",
                hint="Enter the length of the member.",
            )
        slender, constant = outer / wall, pi * (outer - wall) ** 2 * wall / 2.0
        area = pi * (outer - wall) * wall
        ratio = v["length"] / outer
        if ratio <= 4.21 * sqrt(slender):
            twist = _round_factor(slender, stiff / sqrt(ratio), "short", 0.26, 3.77, 0.54, 2.05)
        else:
            twist = _round_factor(slender, stiff, "long", 0.20, 1.87, 0.77, 1.0)
        if v["shear"] > 0.0 or v["shear_length"] is not None:
            ratio = (v["length"] if v["shear_length"] is None else v["shear_length"]) / outer
            if ratio <= 4.21 * sqrt(slender):
                cut = _round_factor(slender, stiff / sqrt(ratio), "short", 0.32, 4.65, 0.47, 2.67)
            else:
                cut = _round_factor(slender, stiff, "long", 0.24, 2.23, 0.68, 1.30)
            strength = 0.6 * cut * fy * area / 2.0 / 1e3
            out["shear_coefficient"], out["shear_strength"] = cut, 0.90 * strength
            out["allowable_shear"] = strength / 1.67
    else:
        if v["height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the height of the rectangular tube is missing. No result is returned.",
                hint="Enter the outside height, in the direction of the shear force.",
            )
        wide, high = v["width"], v["height"]
        edge = 1.5 * wall if v["outer_radius"] is None else max(v["outer_radius"], wall)
        if min(wide, high) <= 2.0 * edge:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: no flat wall is left between the corners. No result is returned.",
                hint="Check the outside dimensions, the wall thickness and the corner radius.",
            )
        slender, root = (max(wide, high) - 2.0 * edge) / wall, sqrt(stiff)
        constant = 2.0 * (wide - wall) * (high - wall) * wall - 4.5 * (4.0 - pi) * wall**3
        if slender <= 0.74 * root:
            twist = 1.2
        elif slender <= 2.17 * root:
            twist = 1.2 - 0.28 * (slender / root - 0.74)
        elif slender <= 5.99 * root:
            twist = (11.23 * root - slender) / (3.62 * root + 3.55 * slender)
        else:
            twist = 7.56 * stiff / slender**2
        flat = high - 2.0 * edge
        plate = sqrt(5.0 * stiff)
        web = flat / wall / plate
        if web <= 0.33:
            cut = 1.2
        elif web <= 0.97:
            cut = 1.2 - 0.62 * (web - 0.33)
        elif web <= 2.68:
            cut = (5.02 - web) / (1.62 + 3.55 * web)
        else:
            cut = 1.51 / web**2
        strength = 0.6 * fy * 2.0 * flat * wall * cut / 1e3
        out["shear_coefficient"], out["shear_strength"], out["allowable_shear"] = cut, 0.90 * strength, strength / 1.67
    nominal = 0.6 * constant * twist * fy / 1e6
    out |= {
        "design_strength": 0.90 * nominal,
        "allowable_strength": nominal / 1.67,
        "nominal_strength": nominal,
        "torsion_coefficient": twist,
        "torsion_constant": constant / 1e3,
        "slenderness": slender,
    }
    lrfd = v["design_method"] == "LRFD"
    if v["torque"] is not None:
        turn = v["torque"] / out["design_strength" if lrfd else "allowable_strength"]
        push = v["shear"] / out["shear_strength" if lrfd else "allowable_shear"] if v["shear"] > 0.0 else 0.0
        axial, bend = v["axial_ratio"], v["bending_ratio"]
        plain = axial + 8.0 / 9.0 * bend if axial >= 0.2 else axial / 2.0 + bend
        total = plain if turn <= 0.2 else axial + bend + (push + turn) ** 2
        out |= {"torsion_ratio": turn, "shear_ratio": push, "interaction": total}
        if turn <= 0.2:
            ctx.warn(
                "torsion_neglected",
                "The torsion is at most 20 % of the strength. It may be neglected, and the interaction is the one without torsion.",
            )
        if max(turn, push, total) > 1.0:
            ctx.warn("strength_exceeded", "The tube is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel tube in torsion, with shear, bending and axial force (AISC 370-25)",
        version="1.0.0",
        summary="Torsional and shear strength of a round, square or rectangular stainless steel tube, and the interaction of torsion with shear, bending and axial force, ANSI/AISC 370-25 sections G3, G4, G8 and H3.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless HSS torsion",
            "stainless tube torsional strength",
            "stainless HSS shear strength",
            "AISC 370 G8",
            "AISC 370 H3",
            "stainless pipe torsion",
            "combined torsion shear bending stainless",
            "不锈钢管 受扭",
            "不锈钢方管 抗剪",
            "不锈钢管 弯剪扭",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "shape",
                "round, or rectangular (also square, and boxes with one wall thickness).",
                kind="choice",
                choices=("round", "rectangular"),
            ),
            Param("width", "Outside diameter, or outside width.", unit="mm", symbol="B", **_POS),
            Param(
                "height",
                "Rectangular tube: outside height, in the direction of the shear force.",
                unit="mm",
                symbol="H",
                required=False,
                **_POS,
            ),
            Param(
                "wall_thickness",
                "Design wall thickness. Use the design thickness: 0.95 times the nominal one for hollow sections and for parts up to 5 mm, unless the product standard keeps the tolerance within 5 %.",
                unit="mm",
                symbol="t",
                **_POS,
            ),
            Param(
                "outer_radius",
                "Rectangular tube: outside corner radius. Leave out if it is not known: the flat widths are then the outside dimensions minus 3 t.",
                unit="mm",
                symbol="r_o",
                required=False,
                **_POS,
            ),
            Param("length", "Round tube: length of the member.", unit="mm", symbol="L", required=False, **_POS),
            Param(
                "shear_length",
                "Round tube: distance from the largest shear force to the point without shear. Leave out to use the length of the member.",
                unit="mm",
                symbol="L_v",
                required=False,
                **_POS,
            ),
            Param(
                "design_method",
                "LRFD or ASD, for the interaction.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Common in new designs.",
            ),
            Param("torque", "Required torsional strength.", unit="kN*m", symbol="T_r", required=False, hard_min=0.0),
            Param(
                "shear",
                "Required shear strength.",
                unit="kN",
                symbol="V_r",
                hard_min=0.0,
                default=0.0,
                default_reason="No shear force.",
            ),
            Param(
                "axial_ratio",
                "Axial force over available axial strength.",
                unit="1",
                symbol="u_a",
                hard_min=0.0,
                default=0.0,
                default_reason="No axial force.",
            ),
            Param(
                "bending_ratio",
                "Moment over available flexural strength, summed for both axes.",
                unit="1",
                symbol="u_b",
                hard_min=0.0,
                default=0.0,
                default_reason="No bending.",
            ),
        ),
        outputs=(
            Output("design_strength", "Design torsional strength, LRFD.", "kN*m", "φ·T_n"),
            Output("allowable_strength", "Allowable torsional strength, ASD.", "kN*m", "T_n/Ω"),
            Output("nominal_strength", "Nominal torsional strength.", "kN*m", "T_n"),
            Output("shear_strength", "Design shear strength, LRFD.", "kN", "φ·V_n"),
            Output("allowable_shear", "Allowable shear strength, ASD.", "kN", "V_n/Ω"),
            Output("interaction", "Interaction of all forces. At most 1.0.", "1", "U"),
            Output("torsion_ratio", "Torsion over available strength.", "1", "u_T"),
            Output("shear_ratio", "Shear over available strength.", "1", "u_V"),
            Output("torsion_coefficient", "Buckling coefficient in torsion.", "1", "C_v"),
            Output("shear_coefficient", "Buckling coefficient in shear.", "1", "C_vs"),
            Output("torsion_constant", "Torsional constant of the tube.", "cm^3", "C", intermediate=True),
            Output("slenderness", "Diameter, or longer flat width, over wall thickness.", "1", "λ"),
        ),
        formulas=(
            "T_n = 0.6·C·C_v·F_y, φ = 0.90, Ω = 1.67",
            "round: C = π·(D − t)²·t/2, λ = D/t, q = E/F_y",
            "rectangular: C = 2·(B − t)·(H − t)·t − 4.5·(4 − π)·t³, λ = longer flat width/t",
            "round, L/D ≤ 4.21·√λ: p = q/√(L/D), m = 1.25, limits 0.26·p^0.8 and 3.77·p^0.8",
            "C_v = 1; 1 − 0.61·(0.54·√(λ^m/p) − 0.23); 2.05·p/λ^m",
            "round, longer: p = q, m = 1.50, limits 0.20·q^0.67 and 1.87·q^0.67",
            "C_v = 1; 1 − 0.61·(0.77·√(λ^m/q) − 0.23); q/λ^m",
            "rectangular, λ/√q ≤ 0.74: C_v = 1.2; ≤ 2.17: C_v = 1.2 − 0.28·(λ/√q − 0.74)",
            "λ/√q ≤ 5.99: C_v = (11.23·√q − λ)/(3.62·√q + 3.55·λ); above: 7.56·q/λ²",
            "round: V_n = 0.6·C_vs·F_y·A_g/2, with L_v for L",
            "short: 0.32, 4.65, 0.47, 2.67 for 0.26, 3.77, 0.54, 2.05",
            "long: 0.24, 2.23, 0.68, 1.30 for 0.20, 1.87, 0.77, 1.00",
            "rectangular: V_n = 0.6·F_y·2·h·t·C_vs, w = h/(t·√(5·q))",
            "w ≤ 0.33: C_vs = 1.2; w ≤ 0.97: C_vs = 1.2 − 0.62·(w − 0.33)",
            "w ≤ 2.68: C_vs = (5.02 − w)/(1.62 + 3.55·w); above: C_vs = 1.51/w²",
            "u_T > 0.2: U = u_a + u_b + (u_V + u_T)²",
            "u_T ≤ 0.2: U = u_a + 8/9·u_b (u_a ≥ 0.2) or u_a/2 + u_b",
        ),
        assumptions=(
            "The torsion is uniform torsion of a closed tube. The ends are free to warp.",
            "The shear force acts in the direction of the height H.",
        ),
        limitations=(
            "The sum of the bending ratios can also hold bending about two axes.",
            "The tube must be stiff enough: also check the twist.",
            "The strength of the end connection is not checked.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections G2.2, G3, G4, G8 and H3.1, equations G2-8 to G2-11, G3-1, G4-1 to G4-9, G8-1 to G8-13 and H3-1",
                note="Torsion, shear and their interaction. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Area of a thin round tube.",
            ),
        ),
        related=(
            "mechanical/G-7733",
            "mechanical/G-7734",
            "mechanical/G-7737",
            "mechanical/G-7722",
        ),
        formula=_formula,
    )
)
