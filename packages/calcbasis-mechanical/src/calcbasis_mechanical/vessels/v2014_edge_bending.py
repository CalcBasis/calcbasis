"""mechanical/V-2014 — edge bending (discontinuity) stresses where a cylinder meets a hemispherical head or
a cylinder of another thickness."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p231_fill_pressurizing_volume import ELASTIC_MODULUS

CALC_ID = "mechanical/V-2014"

JUNCTIONS = ("hemispherical_head", "thickness_change")

EDGE_BENDING = Source(
    title="Bending of a cylindrical shell loaded along its edge (Timoshenko and Woinowsky-Krieger, Theory of "
    "Plates and Shells, chapter 15; restated in pressure vessel texts as discontinuity analysis)",
    license_status="public_domain",
    note="The radial deflection obeys d⁴w/dx⁴ + 4·β⁴·w = 0 with β⁴ = 3·(1 − ν²)/(R²·t²) and "
    "D = E·t³/(12·(1 − ν²)); the solutions decay as e^(−βx). The governing equation, β, D and the membrane "
    "displacements of cylinder and sphere were checked on 2026-12-17 against the MIT OpenCourseWare notes "
    "22.314J, Structural design notes topic C, appendix 1 (equations 4, 7, 22, 26 and 28). The junction is "
    "solved here from continuity of deflection, slope, moment and shear rather than from tabulated edge "
    "coefficients. For a cylinder and hemisphere of equal thickness the result reproduces the classical "
    "values, edge shear p/(8·β), no edge moment, largest axial stress 1.293·p·R/(2·t) and largest hoop "
    "stress 1.032·p·R/t for ν = 0.3; these two factors are quoted from memory of Timoshenko's example and "
    "agree with this calculation. Timoshenko's book itself was not opened.",
    url="https://ocw.mit.edu/courses/22-314j-structural-mechanics-in-nuclear-power-technology-fall-2006/",
)


def beta(nu: float, radius: float, t: float) -> float:
    return (3.0 * (1.0 - nu**2)) ** 0.25 / math.sqrt(radius * t)


def _solve(matrix: list[list[float]], rhs: list[float]) -> list[float]:
    n = len(rhs)
    a = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        a[col], a[pivot] = a[pivot], a[col]
        for r in range(col + 1, n):
            f = a[r][col] / a[col][col]
            for c in range(col, n + 1):
                a[r][c] -= f * a[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (a[r][n] - sum(a[r][c] * x[c] for c in range(r + 1, n))) / a[r][r]
    return x


def junction(delta_1: float, delta_2: float, b1: float, d1: float, b2: float, d2: float) -> tuple[float, ...]:
    """Constants (A1, B1, A2, B2) of w_i = e^(−β_i·x_i)·(A_i·cos β_i·x_i + B_i·sin β_i·x_i), x_i measured away
    from the junction into shell i, for free membrane displacements delta_1 and delta_2."""
    matrix = [
        [1.0, 0.0, -1.0, 0.0],  # deflection
        [-b1, b1, -b2, b2],  # slope (x_1 and x_2 run in opposite directions)
        [0.0, d1 * b1**2, 0.0, -d2 * b2**2],  # moment D·w''
        [d1 * b1**3, d1 * b1**3, d2 * b2**3, d2 * b2**3],  # shear D·w'''
    ]
    return tuple(_solve(matrix, [delta_2 - delta_1, 0.0, 0.0, 0.0]))


def scan(
    a: float, b: float, bet: float, d: float, e_mod: float, radius: float, t: float, nu: float, sm: float, sh: float
):
    """Largest meridional and circumferential surface stress along one shell, with their distances."""
    best_m, x_m, best_h, x_h = -math.inf, 0.0, -math.inf, 0.0
    steps = 4000
    for i in range(steps + 1):
        x = 2.0 * math.pi / bet * i / steps
        decay = math.exp(-bet * x)
        c, s = math.cos(bet * x), math.sin(bet * x)
        w = decay * (a * c + b * s)
        bending = 6.0 * d * abs(2.0 * bet**2 * decay * (a * s - b * c)) / t**2
        meridional = sm + bending
        hoop = sh + e_mod * w / radius + nu * bending
        if meridional > best_m:
            best_m, x_m = meridional, x
        if hoop > best_h:
            best_h, x_h = hoop, x
    return best_m, x_m, best_h, x_h


def _formula(v, ctx):
    kind, p, radius, t1, nu = v["junction"], v["pressure"], v["mean_radius"], v["thickness"], v["poisson_ratio"]
    e_mod = v["elastic_modulus"] * 1e3
    t2 = v["adjoining_thickness"]
    if t2 is None:
        if kind == "thickness_change":
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a thickness change needs adjoining_thickness.",
                hint="Give the thickness of the second cylinder.",
            )
        t2 = t1
    for t in (t1, t2):
        if radius / t < 5.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: radius over thickness is {radius / t:.3g}; thin-shell bending theory needs at "
                "least 5 and is good from about 10.",
                hint="For thick walls use a finite element model.",
            )
    b1, b2 = beta(nu, radius, t1), beta(nu, radius, t2)
    d1 = e_mod * t1**3 / (12.0 * (1.0 - nu**2))
    d2 = e_mod * t2**3 / (12.0 * (1.0 - nu**2))
    delta_1 = p * radius**2 * (1.0 - nu / 2.0) / (e_mod * t1)
    sm1, sh1 = p * radius / (2.0 * t1), p * radius / t1
    if kind == "hemispherical_head":
        delta_2 = p * radius**2 * (1.0 - nu) / (2.0 * e_mod * t2)
        sm2 = sh2 = p * radius / (2.0 * t2)
    else:
        delta_2 = p * radius**2 * (1.0 - nu / 2.0) / (e_mod * t2)
        sm2, sh2 = p * radius / (2.0 * t2), p * radius / t2
    a1, bb1, a2, bb2 = junction(delta_1, delta_2, b1, d1, b2, d2)
    m1, xm1, h1, xh1 = scan(a1, bb1, b1, d1, e_mod, radius, t1, nu, sm1, sh1)
    m2, xm2, h2, xh2 = scan(a2, bb2, b2, d2, e_mod, radius, t2, nu, sm2, sh2)
    if radius / min(t1, t2) < 10.0:
        ctx.warn(
            "moderately_thick_shell",
            f"Radius over thickness is {radius / min(t1, t2):.3g}, below 10: thin-shell results are approximate.",
        )
    ctx.warn(
        "stress_locations",
        f"Shell 1: largest meridional stress {xm1:.4g} mm from the junction, largest circumferential stress "
        f"{xh1:.4g} mm from it. Adjoining shell: {xm2:.4g} mm and {xh2:.4g} mm.",
    )
    return {
        "attenuation_parameter": b1,
        "decay_length": math.pi / b1,
        "edge_shear": 2.0 * d1 * b1**3 * abs(a1 + bb1),
        "edge_moment": 2.0 * d1 * b1**2 * abs(bb1),
        "junction_displacement": delta_1 + a1,
        "meridional_stress_shell": m1,
        "circumferential_stress_shell": h1,
        "meridional_stress_adjoining": m2,
        "circumferential_stress_adjoining": h2,
        "meridional_stress_factor": m1 / sm1,
        "circumferential_stress_factor": h1 / sh1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Edge bending and discontinuity stress at a shell junction",
        version="1.0.0",
        summary=(
            "Discontinuity stresses under internal pressure where a cylinder joins a hemispherical head or a "
            "cylinder of another thickness: decay length of the edge bending, edge shear and moment, and the "
            "largest axial and hoop surface stresses on both sides of the junction."
        ),
        keywords=(
            "discontinuity stress",
            "edge bending",
            "junction stress",
            "decay length",
            "attenuation length",
            "thickness transition",
            "secondary stress",
            "边缘应力",
            "不连续应力",
            "衰减长度",
            "厚度突变",
            "边缘弯曲",
        ),
        inputs=(
            Param(
                "junction",
                "What the cylinder joins: hemispherical_head, or thickness_change to a cylinder of the same "
                "mean radius and another thickness.",
                kind="choice",
                choices=JUNCTIONS,
            ),
            Param(
                "pressure", "Internal gauge pressure.", unit="MPa", symbol="P", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "mean_radius",
                "Mean radius of the cylinder (and of the head or second cylinder).",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the cylinder (shell 1).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "adjoining_thickness",
                "Thickness of the head or of the second cylinder. Needed for a thickness change; left out for a "
                "hemispherical head, the head has the thickness of the cylinder.",
                unit="mm",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ELASTIC_MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output(
                "meridional_stress_shell",
                "Largest axial surface stress in the cylinder: membrane plus bending.",
                "MPa",
                "σ_x",
            ),
            Output(
                "circumferential_stress_shell",
                "Largest hoop surface stress in the cylinder.",
                "MPa",
                "σ_θ",
            ),
            Output(
                "meridional_stress_adjoining",
                "Largest meridional surface stress in the head or second cylinder.",
                "MPa",
                "σ_x2",
            ),
            Output(
                "circumferential_stress_adjoining",
                "Largest hoop surface stress in the head or second cylinder.",
                "MPa",
                "σ_θ2",
            ),
            Output(
                "meridional_stress_factor",
                "Largest axial stress in the cylinder over its membrane value P·R/(2·t).",
                "",
                "K_x",
            ),
            Output(
                "circumferential_stress_factor",
                "Largest hoop stress in the cylinder over its membrane value P·R/t.",
                "",
                "K_θ",
            ),
            Output("decay_length", "Distance π/β over which the edge bending falls to 4 %.", "mm", "l_d"),
            Output("edge_shear", "Shear force per unit circumference at the junction.", "N/mm", "Q_0"),
            Output("edge_moment", "Bending moment per unit circumference at the junction.", "N", "M_0"),
            Output("junction_displacement", "Radial growth of the junction.", "mm", "w_0"),
            Output("attenuation_parameter", "β of the cylinder.", "1/mm", "β", intermediate=True),
        ),
        formulas=(
            "β = [3·(1 − ν²)]^(1/4)/√(R·t), D = E·t³/(12·(1 − ν²)), l_d = π/β",
            "w_i(x) = e^(−β_i·x)·(A_i·cos β_i·x + B_i·sin β_i·x), added to the free growth δ_i",
            "δ_cylinder = P·R²·(1 − ν/2)/(E·t), δ_sphere = P·R²·(1 − ν)/(2·E·t)",
            "A_i, B_i from equal deflection, slope, moment D·w'' and shear D·w''' at the junction",
            "σ_x = σ_x,membrane ± 6·D·|w''|/t², σ_θ = σ_θ,membrane + E·w/R ± ν·6·D·|w''|/t²",
        ),
        assumptions=(
            "Thin elastic shells of the same mean radius and material; the junction is far from any other "
            "discontinuity (more than the decay length).",
            "The hemisphere near its edge bends like a cylinder of the same radius and thickness (the usual "
            "approximation for a steep shell edge).",
            "Pressure is the only load; the stresses reported are the largest tensile surface stresses.",
        ),
        limitations=(
            "Not for ellipsoidal, torispherical or conical heads, where the membrane forces themselves change "
            "at the junction; not for an offset of the mid-surfaces or a tapered transition.",
            "Radius over thickness below 5 is refused, below 10 gives a warning.",
            "These are secondary (self-limiting) stresses: a design code compares them with a larger limit "
            "than the membrane stress. This calculation gives the stresses, not the code check.",
        ),
        sources=(EDGE_BENDING,),
        related=("mechanical/V-2001", "mechanical/V-2002", "mechanical/V-2103", "mechanical/V-7103"),
        formula=_formula,
    )
)
