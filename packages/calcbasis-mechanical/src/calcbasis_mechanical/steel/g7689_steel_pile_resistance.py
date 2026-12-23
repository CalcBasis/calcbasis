"""mechanical/G-7689 — structural resistance of driven steel H-piles and pipe piles, after FHWA GEC 012."""

from __future__ import annotations

from math import hypot, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7689"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    pipe = v["shape"] == "pipe"
    fy, modulus = v["yield_strength"], v["elastic_modulus"]
    ratio = modulus / fy

    def need(names):
        missing = [n for n in names if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this case also needs {', '.join(missing)}. No result is returned.",
                hint="Take section values from the table of the pile maker, and soil values from the ground report.",
            )

    if pipe:
        need(("pipe_diameter", "pipe_wall"))
        outer, wall = v["pipe_diameter"], v["pipe_wall"]
        inner = outer - 2.0 * wall
        if inner <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the wall is thicker than the radius of the pipe. No result is returned.",
                hint="Enter the outside diameter and the wall thickness in the same unit.",
            )
        area = pi * (outer**2 - inner**2) / 4.0
        weak = pi * (outer**4 - inner**4) / 64.0
        elastic, plastic = 2.0 * weak / outer, (outer**3 - inner**3) / 6.0
        slender, limit = outer / wall, 0.11 * ratio
    else:
        need(("depth", "flange_width", "flange_thickness", "web_thickness", "area", "strong_inertia"))
        need(("weak_inertia", "weak_elastic_modulus", "weak_plastic_modulus"))
        area, weak = v["area"], v["weak_inertia"]
        elastic, plastic = v["weak_elastic_modulus"], v["weak_plastic_modulus"]
        web = v["depth"] / v["web_thickness"]
        slender = v["flange_width"] / (2.0 * v["flange_thickness"])
        limit = 0.64 * sqrt(min(max(4.0 / sqrt(web), 0.35), 0.76) * ratio)
    if slender > limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the section is slender ({slender:.1f} above {limit:.1f}), so local buckling lowers its strength. No result is returned.",
            hint="Use a thicker section, or find the reduction factor in your code.",
        )
    length = v["free_length"] * 1000.0
    out = {}
    if v["soil"] == "clay":
        need(("undrained_strength",))
        fixity = 1.4 * (modulus * weak / (67.0 * v["undrained_strength"] / 1000.0)) ** 0.25
    elif v["soil"] == "sand":
        need(("modulus_rate",))
        fixity = 1.8 * (modulus * weak / (v["modulus_rate"] / 1.0e6)) ** 0.2
    else:
        fixity = 0.0
    if fixity > 0.0:
        out["fixity_depth"] = fixity / 1000.0
        length += fixity
    squash = fy * area
    strength = squash
    if length > 0.0:
        slenderness = v["length_factor"] * length / sqrt(weak / area)
        critical = pi**2 * modulus * area / slenderness**2
        if not pipe and v["free_length"] > 0.0:
            arm = v["depth"] - v["flange_thickness"]
            twist = v["torsion_constant"]
            if twist is None:
                twist = (2.0 * v["flange_width"] * v["flange_thickness"] ** 3 + arm * v["web_thickness"] ** 3) / 3.0
            warping = pi**2 * modulus * weak * arm**2 / 4.0 / (v["torsion_length_factor"] * length) ** 2
            torsional = (warping + 0.385 * modulus * twist) * area / (v["strong_inertia"] + weak)
            out["torsional_buckling"] = torsional / 1000.0
            if torsional < critical:
                ctx.warn("torsion_governs", "Twisting of the free part governs the buckling strength.")
            critical = min(critical, torsional)
        relative = critical / squash
        strength = squash * 0.658 ** (1.0 / relative) if relative >= 0.44 else 0.877 * critical
        out |= {"slenderness": slenderness, "critical_load": critical / 1000.0}
        if slenderness > 120.0:
            ctx.warn(
                "too_slender", "The slenderness is above 120, the limit for piles that are not fully in the ground."
            )
    if pipe:
        if slender <= 0.07 * ratio:
            moment = fy * plastic
        elif slender <= 0.31 * ratio:
            moment = (0.021 * modulus / slender + fy) * elastic
        else:
            moment = 0.33 * modulus / slender * elastic
    else:
        compact = 0.38 * sqrt(ratio)
        moment = 1.5 * fy * elastic
        if slender > compact:
            moment = (1.0 - (1.0 - elastic / plastic) * (slender - compact) / (0.45 * sqrt(ratio))) * fy * plastic
    severe = v["driving"] == "severe"
    factor = (0.60 if severe else 0.70) if pipe else (0.50 if severe else 0.60)
    axial, both = factor * strength / 1000.0, (0.80 if pipe else 0.70) * strength / 1000.0
    moment /= 1.0e6
    out |= {
        "nominal_axial": strength / 1000.0,
        "axial_resistance": axial,
        "axial_use": v["axial_load"] / axial,
        "combined_axial_resistance": both,
        "weak_moment_resistance": moment,
        "driving_stress_limit": 0.9 * fy,
    }
    strong = moment if pipe else v["strong_moment_resistance"]
    if v["strong_moment"] > 0.0 and strong is None:
        need(("strong_moment_resistance",))
    bending = v["weak_moment"] / moment + (v["strong_moment"] / strong if v["strong_moment"] > 0.0 else 0.0)
    if pipe:
        bending = hypot(v["weak_moment"], v["strong_moment"]) / moment
    share = v["axial_load"] / both
    out["combined_use"] = share / 2.0 + bending if share < 0.2 else share + 8.0 / 9.0 * bending
    if not pipe:
        out["shear_resistance"] = 0.58 * fy * v["depth"] * v["web_thickness"] / 1000.0
        if v["shear"] is not None:
            out["shear_use"] = v["shear"] / out["shear_resistance"]
    if max(out["axial_use"], out["combined_use"], out.get("shear_use", 0.0)) > 1.0:
        ctx.warn("overloaded", "The factored load is above the structural resistance of the pile.")
    if v["driving_stress"] is not None:
        out["driving_use"] = v["driving_stress"] / (0.9 * fy)
        if v["driving_stress"] > 0.9 * fy:
            ctx.warn(
                "driving_damage",
                "The driving stress is above 90 % of yield. Use a smaller hammer, stroke or a heavier pile.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Structural resistance of a driven steel H-pile or pipe pile",
        version="1.0.0",
        summary="Axial, bending and shear resistance of a steel pile as a structural member, with buckling of the free length, depth to fixity, combined loads and the driving stress limit.",
        keywords=(
            "steel H-pile structural resistance",
            "pipe pile axial and bending resistance LRFD",
            "pile depth to fixity buckling",
            "driving stress limit steel pile",
            "H 型钢桩 结构承载力",
            "钢管桩 压弯 结构强度",
            "钢桩 锤击应力 限值 嵌固深度",
        ),
        inputs=(
            Param("shape", "H-pile, or open or empty pipe pile.", kind="choice", choices=("h_pile", "pipe")),
            Param("axial_load", "Factored compression in the pile.", unit="kN", symbol="P_u", **_POS),
            Param(
                "weak_moment",
                "Factored moment about the weak axis, or any axis of a pipe.",
                unit="kN*m",
                symbol="M_uy",
                default=0.0,
                default_reason="Axial load only.",
                hard_min=0.0,
            ),
            Param(
                "strong_moment",
                "Factored moment about the strong axis.",
                unit="kN*m",
                symbol="M_ux",
                default=0.0,
                default_reason="No moment about the strong axis.",
                hard_min=0.0,
            ),
            Param(
                "shear",
                "Factored shear in the plane of the web of an H-pile.",
                unit="kN",
                symbol="V_u",
                required=False,
                **_POS,
            ),
            Param(
                "driving",
                "Good: no damage expected and no pile tip needed. Severe: a pile tip is needed.",
                kind="choice",
                choices=("good", "severe"),
            ),
            Param(
                "driving_stress",
                "Greatest compression stress during driving, from a wave equation analysis.",
                unit="MPa",
                symbol="σ_d",
                required=False,
                **_POS,
            ),
            Param(
                "free_length",
                "Length through air, water or soil that gives no support.",
                unit="m",
                symbol="L_0",
                default=0.0,
                default_reason="Fully embedded pile.",
                hard_min=0.0,
            ),
            Param(
                "soil",
                "Soil below the free length. It gives the depth to fixity. none: no depth is added.",
                kind="choice",
                choices=("none", "clay", "sand"),
                default="none",
                default_reason="Free length only.",
            ),
            Param(
                "undrained_strength",
                "Undrained shear strength of clay.",
                unit="kPa",
                symbol="s_u",
                required=False,
                **_POS,
            ),
            Param(
                "modulus_rate",
                "Growth of the soil modulus of sand per metre of depth.",
                unit="kN/m^3",
                symbol="n_h",
                required=False,
                **_POS,
            ),
            Param(
                "length_factor",
                "Effective length factor for bending.",
                unit="1",
                symbol="K",
                default=1.2,
                default_reason="Toe fixed; head free to move but not to rotate.",
                **_POS,
            ),
            Param(
                "torsion_length_factor",
                "Effective length factor for twisting.",
                unit="1",
                symbol="K_z",
                default=1.0,
                default_reason="Both ends held against twisting.",
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the pile.", unit="MPa", symbol="F_y", **_POS),
            Param("pipe_diameter", "Outside diameter of a pipe pile.", unit="mm", symbol="D", required=False, **_POS),
            Param("pipe_wall", "Wall thickness of a pipe pile.", unit="mm", symbol="t", required=False, **_POS),
            Param("depth", "Depth of the H-pile.", unit="mm", symbol="d", required=False, **_POS),
            Param("flange_width", "Flange width.", unit="mm", symbol="b_f", required=False, **_POS),
            Param("flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", required=False, **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", required=False, **_POS),
            Param("area", "Area of the H-pile.", unit="mm^2", symbol="A_g", required=False, **_POS),
            Param(
                "strong_inertia",
                "Moment of inertia about the strong axis.",
                unit="mm^4",
                symbol="I_x",
                required=False,
                **_POS,
            ),
            Param(
                "weak_inertia",
                "Moment of inertia about the weak axis.",
                unit="mm^4",
                symbol="I_y",
                required=False,
                **_POS,
            ),
            Param(
                "weak_elastic_modulus",
                "Elastic section modulus about the weak axis.",
                unit="mm^3",
                symbol="S_y",
                required=False,
                **_POS,
            ),
            Param(
                "weak_plastic_modulus",
                "Plastic section modulus about the weak axis.",
                unit="mm^3",
                symbol="Z_y",
                required=False,
                **_POS,
            ),
            Param(
                "torsion_constant",
                "Torsion constant of the H-pile. Left out: found from the plates.",
                unit="mm^4",
                symbol="J",
                required=False,
                **_POS,
            ),
            Param(
                "strong_moment_resistance",
                "Factored bending resistance of the H-pile about the strong axis.",
                unit="kN*m",
                symbol="M_rx",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("axial_use", "Axial load over the axial resistance. At most 1.", "1", "η_P"),
            Output("combined_use", "Axial load and bending together. At most 1.", "1", "η_PM"),
            Output("axial_resistance", "Factored axial resistance for axial load alone.", "kN", "P_r"),
            Output("combined_axial_resistance", "Factored axial resistance for the check with bending.", "kN", "P_rc"),
            Output("nominal_axial", "Nominal axial resistance.", "kN", "P_n"),
            Output("weak_moment_resistance", "Bending resistance about the weak axis, or of the pipe.", "kN*m", "M_ry"),
            Output("shear_resistance", "Shear resistance of an H-pile in the plane of the web.", "kN", "V_r"),
            Output("shear_use", "Shear over the shear resistance. At most 1.", "1", "η_V"),
            Output("driving_stress_limit", "Greatest compression stress during driving.", "MPa", "σ_dr"),
            Output("driving_use", "Driving stress over its limit. At most 1.", "1", "η_d"),
            Output("fixity_depth", "Depth to fixity below the ground.", "m", "d_f"),
            Output("slenderness", "Slenderness of the unbraced length.", "1", "λ", intermediate=True),
            Output("critical_load", "Elastic buckling load.", "kN", "P_e", intermediate=True),
            Output("torsional_buckling", "Elastic buckling load for twisting.", "kN", "P_ez", intermediate=True),
        ),
        formulas=(
            "Clay: d_f = 1.4·(E·I_y/(67·s_u))^0.25",
            "Sand: d_f = 1.8·(E·I_y/n_h)^0.2",
            "l = L_0 + d_f; r = √(I_y/A_g); λ = K·l/r ≤ 120",
            "P_e = π²·E·A_g/λ²",
            "P_ez = (π²·E·C_w/(K_z·l)² + 0.385·E·J)·A_g/(I_x + I_y); C_w = I_y·(d − t_f)²/4",
            "P_o = F_y·A_g; P_e/P_o ≥ 0.44: P_n = P_o·0.658^(P_o/P_e); below: P_n = 0.877·P_e",
            "P_r = φ_c·P_n; φ_c for H: 0.60 good, 0.50 severe; pipe: 0.70 good, 0.60 severe",
            "P_rc = φ·P_n; φ = 0.70 H-pile, 0.80 pipe",
            "H-pile: M_ry = 1.5·F_y·S_y up to b_f/(2·t_f) = 0.38·√(E/F_y)",
            "Above: M_ry = (1 − (1 − S_y/Z_y)·(λ_f − 0.38·√(E/F_y))/(0.45·√(E/F_y)))·F_y·Z_y",
            "Pipe: M_r = F_y·Z up to D/t = 0.07·E/F_y; above, (0.021·E·t/D + F_y)·S",
            "V_r = 0.58·F_y·d·t_w; σ_dr = 0.9·F_y",
            "P_u/P_rc < 0.2: η_PM = P_u/(2·P_rc) + m; else P_u/P_rc + 8·m/9; m = M_ux/M_rx + M_uy/M_ry",
        ),
        assumptions=(
            "The pile is vertical and straight, and the soil supports the embedded part against buckling.",
            "The two moments of a pipe are combined as vectors.",
        ),
        limitations=(
            "Structural strength only. The soil often governs, so check the geotechnical resistance and the settlement too.",
            "Enter the section that is left after corrosion.",
            "The depth to fixity is for a first design. Use a lateral pile analysis for the final one.",
            "Growth of the soil modulus in the manual: loose 0.417, medium 1.11, dense 2.78 ksi/ft in dry or moist sand (9400, 25 100 and 62 900 kN/m³); half of that under water.",
            "Pipes filled with concrete, battered piles, splices and pile caps are not covered.",
            "The manual follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("driven_piles", "Sections 8.2.3, 8.3 and 8.5, pages 433 to 458"),
            fhwa("pile_examples", "Tables D-2 and D-3, pages 21 and 22"),
        ),
        related=("mechanical/G-7688",),
        formula=_formula,
    )
)
