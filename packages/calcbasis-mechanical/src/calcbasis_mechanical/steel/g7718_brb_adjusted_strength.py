"""mechanical/G-7718 — core strain and adjusted strengths of a buckling-restrained brace, AISC 341-22 section F4."""

from __future__ import annotations

from math import cos, radians, sin

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7718"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    angle, height = v["angle"], v["story_height"]
    lean = radians(angle)
    drift = v["design_drift"] / height
    expected = max(0.02, 2.0 * drift)
    low, high = v["core_yield_min"], v["core_yield_max"]
    if high < low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the largest core yield stress is below the smallest. No result is returned.",
            hint="Enter the range that the project allows for the steel of the core.",
        )
    reach = sin(2.0 * lean) / (2.0 * v["yield_length_ratio"])
    needed = v["required_strength"] * 1e3 / (v["resistance_factor"] * low)
    area = v["core_area"] or needed
    length = height / sin(lean)
    tension = v["hardening_factor"] * high * area / 1e3
    press = v["compression_factor"] * tension
    stiff = v["stiffness_factor"] * v["elastic_modulus"] * area / length / 1e6
    out = {
        "needed_core_area": needed,
        "design_strength": v["resistance_factor"] * low * area / 1e3,
        "use": needed / area,
        "design_strain": drift * reach * 100.0,
        "expected_strain": expected * reach * 100.0,
        "strain_ductility": expected * reach * v["elastic_modulus"] / low,
        "brace_deformation": expected * height * cos(lean) * 1e3,
        "adjusted_tension": tension,
        "adjusted_compression": press,
        "connection_force": press / (1.5 if v["design_method"] == "ASD" else 1.0),
        "chevron_beam_force": (press - tension) * sin(lean),
        "story_shear": (press + tension) * cos(lean),
        "brace_length": length,
        "axial_stiffness": stiff,
        "lateral_stiffness": stiff * cos(lean) ** 2,
    }
    if out["use"] > 1.0:
        ctx.warn("core_too_small", "The core area is too small for the required strength.")
    if v["compression_factor"] > 1.3:
        ctx.warn(
            "force_distribution",
            "β is above 1.3. Braces in tension must then carry 30 % to 70 % of the horizontal force on each line.",
        )
    if v["tested_strain"] is not None and out["expected_strain"] > v["tested_strain"]:
        ctx.warn(
            "strain_above_tests",
            "The strain is above that of the tests. Take a longer yielding length or a stiffer frame.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling-restrained brace: core area, core strain and adjusted strengths for the frame (AISC 341-22)",
        version="2.0.0",
        summary="Core of a buckling-restrained brace in a braced frame, its strain at the design and the expected story drift, and the largest forces that it gives to connections, beams and columns.",
        keywords=(
            "buckling-restrained brace core strain",
            "BRB adjusted brace strength",
            "BRBF yield length ratio",
            "BRB omega beta factors",
            "防屈曲支撑 芯材应变",
            "屈曲约束支撑 调整后 承载力",
            "BRB 支撑 连接 内力",
            "NEHRP brief buckling-restrained braced frame",
        ),
        inputs=(
            Param(
                "required_strength",
                "Axial force of the brace from the analysis with its load factors.",
                unit="kN",
                symbol="P_u",
                **_POS,
            ),
            Param("angle", "Angle of the brace to the horizontal.", unit="deg", symbol="α", hard_max=85.0, **_POS),
            Param("story_height", "Height of the story.", unit="m", symbol="h", **_POS),
            Param(
                "design_drift",
                "Design story drift, the elastic drift times its amplification factor.",
                unit="m",
                symbol="D",
                **_POS,
            ),
            Param(
                "yield_length_ratio",
                "Length of the yielding core over the length between the work points.",
                unit="1",
                symbol="Y",
                default=0.5,
                default_reason="Value of the example in the brief.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "core_yield_min",
                "Smallest yield stress allowed for the core.",
                unit="MPa",
                symbol="F_1",
                default=262.0,
                default_reason="38 ksi, lower end of the range in the brief.",
                **_POS,
            ),
            Param(
                "core_yield_max",
                "Largest yield stress allowed for the core: the upper end of the coupon range, or R_y·F_ysc when no coupon test is made.",
                unit="MPa",
                symbol="F_2",
                default=317.0,
                default_reason="46 ksi, upper end of the range in the brief.",
                **_POS,
            ),
            Param(
                "core_area",
                "Chosen area of the core. Left out: the needed area.",
                unit="mm^2",
                symbol="A_c",
                required=False,
                **_POS,
            ),
            Param(
                "hardening_factor",
                "Strain hardening factor from the tests, usually 1.3 to 1.5.",
                unit="1",
                symbol="ω",
                default=1.5,
                default_reason="Upper end of the usual range.",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "compression_factor",
                "Compression over tension from the tests, usually 1.05 to 1.15.",
                unit="1",
                symbol="β",
                default=1.15,
                default_reason="Upper end of the usual range.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "stiffness_factor",
                "Elastic stiffness of the whole brace over that of a bar with the core area, usually 1.3 to 1.7.",
                unit="1",
                symbol="K_F",
                default=1.5,
                default_reason="Middle of the usual range.",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "resistance_factor",
                "Resistance factor for yielding of the core.",
                unit="1",
                symbol="φ",
                default=0.9,
                default_reason="AISC 341-22, section F4.5b.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "design_method",
                "LRFD or ASD. It sets the force level factor α_s of the connection force, 1.0 or 1.5.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Strength design.",
            ),
            Param(
                "tested_strain",
                "Core strain in percent that the tests reached.",
                unit="1",
                symbol="ε_t",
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
            Output("needed_core_area", "Core area that the required strength needs.", "mm^2", "A_n"),
            Output("use", "Needed area over the chosen area.", "1", "η"),
            Output("expected_strain", "Core strain in percent at the expected drift.", "1", "ε_e"),
            Output("strain_ductility", "This strain over the yield strain.", "1", "μ"),
            Output("adjusted_tension", "Largest tension of the brace.", "kN", "T"),
            Output("adjusted_compression", "Largest compression of the brace.", "kN", "C"),
            Output("connection_force", "Force for the connections and gussets.", "kN", "P_c"),
            Output(
                "chevron_beam_force", "Upward force on the beam above two braces that meet at its middle.", "kN", "V_b"
            ),
            Output("story_shear", "Story shear of a pair of braces at these forces.", "kN", "V_s"),
            Output("axial_stiffness", "Axial stiffness of the brace.", "kN/mm", "k"),
            Output("lateral_stiffness", "Sideways stiffness that one brace gives to the story.", "kN/mm", "k_h"),
            Output("design_strength", "Design strength of the brace.", "kN", "P_d"),
            Output("design_strain", "Core strain in percent at the design drift.", "1", "ε_d", intermediate=True),
            Output(
                "brace_deformation",
                "Change of length of the brace at the expected drift.",
                "mm",
                "D_b",
                intermediate=True,
            ),
            Output("brace_length", "Length between the work points.", "m", "L_w", intermediate=True),
        ),
        formulas=(
            "A_n = P_u/(φ·F_1); P_d = φ·F_1·A_c; η = A_n/A_c",
            "θ_d = D/h; θ_e = max(0.02, 2·θ_d)",
            "ε = θ·sin(2·α)/(2·Y), as percent for θ_d and θ_e",
            "D_b = θ_e·h·cos α; L_w = h/sin α; μ = ε_e·E/F_1",
            "T = ω·F_2·A_c; C = β·T; P_c = C/α_s, α_s = 1.0 (LRFD), 1.5 (ASD)",
            "V_b = (C − T)·sin α; V_s = (C + T)·cos α",
            "k = K_F·E·A_c/L_w; k_h = k·cos² α",
        ),
        assumptions=(
            "The floors do not change their length and the columns do not shorten, so the story only racks.",
            "All deformation sits in the yielding core.",
        ),
        limitations=(
            "Combined buckling of the brace with its gussets and casing needs a separate check.",
            "Use the factors of the tests at the expected strain. The defaults are only the upper ends of the usual ranges.",
            "The gussets, the beam and the columns need their own checks with these forces. The gravity load of the beam is not taken off.",
            "The maker of the brace proves its strain capacity and the factors by tests. This page uses the factors that you enter.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections F4.2, F4.2a, F4.2b, F4.3, F4.4a, F4.4c, F4.5b and F4.6c",
                note="Expected drift, adjusted strengths, resistance factor and required strength of connections. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="NIST GCR 15-917-34, Seismic Design of Steel Buckling-Restrained Braced Frames, NEHRP Seismic Design Technical Brief No. 11",
                publisher="National Institute of Standards and Technology, 2015",
                url="https://nvlpubs.nist.gov/nistpubs/gcr/2015/NIST.GCR.15-917-34.pdf",
                license_status="method_cited",
                section="Sections 3 to 5, equation 1, pages 8 to 21",
                note="Core strain, usual ranges of the factors and the stiffness factor. The forces on the beam and the story shear follow from statics. The brief itself rests on the 2010 edition of AISC 341.",
            ),
        ),
        related=(
            "mechanical/G-8507",
            "mechanical/G-7133",
        ),
        formula=_formula,
    )
)
