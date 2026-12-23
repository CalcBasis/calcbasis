"""mechanical/G-7715 — thin stiffened web in incomplete diagonal tension, after NACA TN 2661."""

from __future__ import annotations

from math import atan, degrees, log10, pi, sin, sqrt, tan, tanh

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7715"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _critical(v):
    """Elastic shear buckling stress of the panel, formula (32) with the plate coefficient of EN 1993-1-5."""
    d, h = v["clear_spacing"] or v["spacing"], v["clear_depth"] or v["depth"]
    short, long = min(d, h), max(d, h)
    upright, flange = v["upright_restraint"], v["flange_restraint"]
    near, far = (upright, flange) if d <= h else (flange, upright)
    plate = pi**2 / (12.0 * (1.0 - v["poisson_ratio"] ** 2)) * (5.34 + 4.0 * (short / long) ** 2)
    edges = near + 0.5 * (far - near) * (short / long) ** 3
    return plate * v["elastic_modulus"] * (v["web_thickness"] / short) ** 2 * edges


def _angle(k, poisson, upright, flange):
    """Angle of the diagonal tension from formula (30c); all strains are per unit of shear stress over E."""

    def gap(a):
        web = 2.0 * k / sin(2.0 * a) + (1.0 - k) * (1.0 + poisson) * sin(2.0 * a)
        return tan(a) ** 2 * (web + k * tan(a) / upright) - web - k / tan(a) / flange

    low, high = atan(0.05), atan(20.0)
    for _ in range(80):
        mid = 0.5 * (low + high)
        low, high = (mid, high) if gap(mid) < 0.0 else (low, mid)
    return 0.5 * (low + high)


def _formula(v, ctx):
    t, d, he = v["web_thickness"], v["spacing"], v["depth"]
    hu = v["upright_length"] or he
    modulus, poisson = v["elastic_modulus"], v["poisson_ratio"]
    if (v["clear_spacing"] or d) > d or (v["clear_depth"] or he) > he:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a clear size is larger than the centre distance. No result is returned.",
            hint="The clear spacing and the clear depth lie between the rivet or weld lines of the stiffeners and flanges.",
        )
    tau = v["shear"] * 1e3 / (he * t)
    critical = v["critical_stress"] or _critical(v)
    k = tanh(0.5 * log10(tau / critical)) if tau > critical else 0.0
    area = v["upright_area"] / (1.0 + (v["upright_eccentricity"] / v["upright_radius"]) ** 2)
    upright = area / (d * t) + 0.5 * (1.0 - k)
    # Without a flange area the flanges are taken as rigid
    flange = 2.0 * v["flange_area"] / (he * t) + 0.5 * (1.0 - k) if v["flange_area"] else float("inf")
    angle = _angle(k, poisson, upright, flange)
    double = sin(2.0 * angle)
    stress = k * tau * tan(angle) / upright
    out = {
        "shear_stress": tau,
        "critical_shear": critical,
        "tension_factor": k,
        "tension_angle": degrees(angle),
        "effective_upright_area": area,
        "upright_stress": stress,
        "upright_peak_stress": stress * (1.0 + (1.0 - k) * (0.78 - 0.65 * min(1.0, d / hu))),
        "upright_force": stress * area / 1e3,
        "flange_stress": k * tau / tan(angle) / flange,
        "flange_joint_flow": v["shear"] / he * (1.0 + (sqrt(2.0) - 1.0) * k) * 1e3,
        "flange_moment": k * v["shear"] * d**2 * tan(angle) / (12.0 * he),
    }
    # Column check of the stiffener: the web holds a double stiffener, a single one bends from the start
    if v["upright_eccentricity"] > 0.0:
        length, column = 0.5 * hu, stress * area / v["upright_area"]
    else:
        length, column = (hu / sqrt(1.0 + k**2 * (3.0 - 2.0 * d / hu)) if d < 1.5 * hu else hu), stress
    out["upright_slenderness"] = length / v["upright_radius"]
    out["upright_euler_stress"] = pi**2 * modulus / out["upright_slenderness"] ** 2
    if v["upright_allowable"] is not None:
        out["upright_use"] = column / v["upright_allowable"]
    along = 2.0 * k * tau / double + tau * (1.0 - k) * double
    across = -tau * (1.0 - k) * double
    peak = 1.0 + k * v["flange_flexibility_factor"]
    out["web_tension"] = along * peak
    out["web_equivalent_stress"] = sqrt(along**2 - along * across + across**2) * peak
    out["web_use"] = out["web_equivalent_stress"] / v["yield_strength"]
    pure = 4.0 / double**2 + tan(angle) ** 2 / upright + 1.0 / tan(angle) ** 2 / flange
    out["shear_modulus_ratio"] = 1.0 / ((1.0 - k) + k * pure / (2.0 * (1.0 + poisson)))
    if v["flange_inertia_sum"] is not None:
        out["flange_flexibility"] = 0.7 * d * (t / (he * v["flange_inertia_sum"])) ** 0.25
        if out["flange_flexibility"] > 1.0 and v["flange_flexibility_factor"] == 0.0:
            ctx.warn(
                "flexible_flange",
                "The flanges are flexible, so the web stress peaks near the stiffeners. Read C2 from figure 18 of the report.",
            )
        if out["flange_flexibility"] > 4.0:
            ctx.warn(
                "flange_off_chart",
                "The flanges are too flexible for the report, whose figure ends at 4. Take stiffer flanges.",
            )
    if critical > v["yield_strength"] / sqrt(3.0):
        ctx.warn(
            "critical_above_yield",
            "The web yields in shear before it buckles. The elastic buckling stress is too high.",
        )
    if k == 0.0:
        ctx.warn(
            "no_diagonal_tension", "The web does not buckle, so there is no diagonal tension and no stiffener force."
        )
    if out["web_use"] > 1.0:
        ctx.warn(
            "web_yields", "The buckled web yields. The method is elastic, so the stiffener force comes out too low."
        )
    if max(stress, out["upright_peak_stress"]) > v["yield_strength"]:
        ctx.warn(
            "upright_yields", "The stiffener is above its yield strength. Take a larger stiffener or a closer spacing."
        )
    if column > out["upright_euler_stress"] or out.get("upright_use", 0.0) > 1.0:
        ctx.warn("upright_too_slender", "The stiffener buckles as a column. Take a stiffer one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thin web in incomplete diagonal tension: stiffener force, web stress and flange forces, NACA TN 2661",
        version="1.0.0",
        summary="Stiffened thin web that carries shear after it has buckled: share of the shear in the diagonal folds, their angle, the force in the stiffeners and flanges, the web stress and the loss of shear stiffness.",
        keywords=(
            "diagonal tension web",
            "Wagner beam thin web",
            "NACA TN 2661 diagonal tension factor",
            "stiffener force after web buckling",
            "Kuhn incomplete diagonal tension",
            "不完全张力场 薄腹板",
            "对角拉力场 加劲肋 压力",
            "腹板 屈曲后 剪切刚度",
        ),
        inputs=(
            Param("shear", "Shear force in the web panel, with its load factors.", unit="kN", symbol="V", **_POS),
            Param("depth", "Depth between the centroids of the flanges.", unit="mm", symbol="h_e", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t", **_POS),
            Param("spacing", "Centre distance of the stiffeners.", unit="mm", symbol="d", **_POS),
            Param(
                "clear_depth",
                "Clear depth of the web panel. Left out: h_e.",
                unit="mm",
                symbol="h_c",
                required=False,
                **_POS,
            ),
            Param(
                "clear_spacing",
                "Clear width of the web panel. Left out: d.",
                unit="mm",
                symbol="d_c",
                required=False,
                **_POS,
            ),
            Param(
                "upright_length",
                "Length of a stiffener between its end joints. Left out: h_e.",
                unit="mm",
                symbol="h_U",
                required=False,
                **_POS,
            ),
            Param(
                "upright_area",
                "Area of a stiffener, both sides together, without any web.",
                unit="mm^2",
                symbol="A_U",
                **_POS,
            ),
            Param(
                "upright_radius",
                "Radius of gyration of the stiffener about its centroid axis parallel to the web.",
                unit="mm",
                symbol="ρ",
                **_POS,
            ),
            Param(
                "upright_eccentricity",
                "Distance from the web to the centroid of a one-sided stiffener. Zero for a pair.",
                unit="mm",
                symbol="e",
                default=0.0,
                default_reason="Stiffeners in pairs.",
                hard_min=0.0,
            ),
            Param(
                "flange_area",
                "Area of one flange. Left out: rigid flanges.",
                unit="mm^2",
                symbol="A_F",
                required=False,
                **_POS,
            ),
            Param(
                "flange_inertia_sum",
                "Sum of the moments of inertia of the two flanges, each about its own axis across the web.",
                unit="mm^4",
                symbol="I_s",
                required=False,
                **_POS,
            ),
            Param(
                "flange_flexibility_factor",
                "Stress concentration factor of flexible flanges, from figure 18 of the report.",
                unit="1",
                symbol="C_2",
                default=0.0,
                default_reason="Stiff flanges, flexibility up to 1.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "upright_restraint",
                "Edge restraint along the stiffeners: 1 hinged, 1.62 clamped.",
                unit="1",
                symbol="R_h",
                default=1.0,
                default_reason="Hinged edge, safe side.",
                hard_min=0.5,
                hard_max=1.62,
            ),
            Param(
                "flange_restraint",
                "Edge restraint along the flanges: 1 hinged, 1.62 clamped.",
                unit="1",
                symbol="R_d",
                default=1.0,
                default_reason="Hinged edge, safe side.",
                hard_min=0.5,
                hard_max=1.62,
            ),
            Param(
                "critical_stress",
                "Known shear buckling stress of the web, in place of the elastic formula.",
                unit="MPa",
                symbol="τ_k",
                required=False,
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the web and the stiffeners.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "upright_allowable",
                "Column strength of a stiffener as a stress, for its slenderness, from the design code.",
                unit="MPa",
                symbol="σ_a",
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
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                unit="1",
                symbol="ν",
                default=0.3,
                default_reason="Steel.",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("upright_stress", "Mean compression in a stiffener at the web.", "MPa", "σ_U"),
            Output("upright_peak_stress", "Largest value of this stress, at mid-height.", "MPa", "σ_m"),
            Output("upright_force", "Force of a stiffener into the flange joint.", "kN", "P_U"),
            Output("upright_use", "Column stress over the column strength.", "1", "η_U"),
            Output("web_tension", "Largest tension along the folds.", "MPa", "σ_1"),
            Output("web_equivalent_stress", "Equivalent stress in the web.", "MPa", "σ_v"),
            Output("web_use", "Equivalent stress over the yield strength.", "1", "η_w"),
            Output("flange_stress", "Added compression in each flange.", "MPa", "σ_F"),
            Output("flange_moment", "Bending moment of the flange over a stiffener.", "N*m", "M_F"),
            Output("flange_joint_flow", "Force per length in the joint of web and flange.", "N/mm", "q_R"),
            Output("shear_modulus_ratio", "Shear stiffness of the buckled web over that of the flat web.", "1", "g"),
            Output("tension_factor", "Share of the shear carried by diagonal tension.", "1", "k", intermediate=True),
            Output("tension_angle", "Angle of the folds to the beam axis.", "deg", "α", intermediate=True),
            Output("shear_stress", "Nominal shear stress.", "MPa", "τ", intermediate=True),
            Output("critical_shear", "Shear buckling stress.", "MPa", "τ_c", intermediate=True),
            Output("effective_upright_area", "Effective area of a stiffener.", "mm^2", "A_e", intermediate=True),
            Output(
                "upright_slenderness",
                "Slenderness of the stiffener with the help of the web.",
                "1",
                "λ_U",
                intermediate=True,
            ),
            Output("upright_euler_stress", "Euler stress for this slenderness.", "MPa", "σ_E", intermediate=True),
            Output("flange_flexibility", "Flexibility of the flanges.", "1", "ω_d", intermediate=True),
        ),
        formulas=(
            "τ = V/(h_e·t); k = tanh(0.5·log10(τ/τ_c)), 0 if τ ≤ τ_c",
            "τ_c = k_s·E·(t/s)²·(R_1 + 0.5·(R_2 − R_1)·(s/l)³), s ≤ l the clear sides",
            "k_s = π²·(5.34 + 4·(s/l)²)/(12·(1 − ν²)); R_1 along the long sides",
            "A_e = A_U/(1 + (e/ρ)²); r_U = A_e/(d·t) + 0.5·(1 − k)",
            "r_F = 2·A_F/(h_e·t) + 0.5·(1 − k)",
            "σ_U = k·τ·tan α/r_U; σ_F = k·τ·cot α/r_F; P_U = σ_U·A_e",
            "tan² α = (E·ε + σ_F)/(E·ε + σ_U)",
            "E·ε = τ·(2·k/sin 2α + (1 − k)·(1 + ν)·sin 2α)",
            "σ_m = σ_U·(1 + (1 − k)·(0.78 − 0.65·min(1, d/h_U)))",
            "pairs: λ_U = h_U/(ρ·√(1 + k²·(3 − 2·d/h_U))), h_U/ρ from d = 1.5·h_U",
            "one side: λ_U = h_U/(2·ρ), with the stress σ_U·A_e/A_U; σ_E = π²·E/λ_U²",
            "σ_1 = (2·k·τ/sin 2α + τ·(1 − k)·sin 2α)·(1 + k·C_2)",
            "σ_2 = −τ·(1 − k)·sin 2α·(1 + k·C_2); σ_v = √(σ_1² − σ_1·σ_2 + σ_2²)",
            "q_R = V/h_e·(1 + 0.414·k); M_F = k·V·d²·tan α/(12·h_e)",
            "1/g = 1 − k + k·(4/sin² 2α + tan² α/r_U + cot² α/r_F)/(2·(1 + ν))",
            "ω_d = 0.7·d·(t/(h_e·I_s))^0.25",
        ),
        assumptions=(
            "The web is flat, the stiffeners stand at a right angle to the flanges and are fixed to the web.",
            "Web, stiffeners and flanges have the same modulus of elasticity and stay elastic.",
            "The shear is the part that the web carries, after the slope of the flanges is taken off.",
        ),
        limitations=(
            "The share k and the effective width of the web come from tests on aluminium alloy beams. The stress theory holds for any elastic metal, the strength values of the report for those alloys do not, so they are left out.",
            "Local crippling of the stiffener by the folds is not checked. Compare the peak stress with the local strength of the stiffener.",
            "This is an analysis of the working stresses. A building or bridge girder also has to meet the shear rules of its design code.",
            "The end panel needs an end post that takes the pull of the folds. It is not part of this page.",
            "The flange moment leaves out the relief by flexible flanges.",
        ),
        sources=(
            Source(
                title="Technical Note 2661, A Summary of Diagonal Tension, Part I: Methods of Analysis",
                publisher="National Advisory Committee for Aeronautics, 1952",
                url="https://ntrs.nasa.gov/citations/19930083335",
                license_status="public_domain",
                section="Sections 2 to 4, formulas (12) to (35) and (39), figures 15 and 18; examples 1 and 2, pages 56 to 62",
                note="Work of a US federal agency. The line for the peak stress is read from figure 15.",
            ),
            Source(
                title="EN 1993-1-5, Eurocode 3: Design of steel structures, Part 1-5: Plated structural elements",
                publisher="CEN",
                license_status="method_cited",
                section="Annex A.3, buckling coefficient in shear",
            ),
        ),
        related=("mechanical/G-5107", "mechanical/G-3402", "mechanical/G-5101"),
        formula=_formula,
    )
)
