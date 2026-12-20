"""mechanical/G-3309 — elastic critical moment of a fork-supported beam by the Rayleigh-Ritz energy method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3309"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
TERMS = 20
POINTS = 400  # Simpson intervals along the span

ENERGY = Source(
    title="Energy method for lateral-torsional buckling (Timoshenko & Gere, Theory of Elastic Stability, ch. 6; "
    "Trahair, Flexural-Torsional Buckling of Structures)",
    license_status="own_derivation",
    note="Second variation of the total potential: ½∫(E·I_z·u″² + G·I_t·φ′² + E·I_w·φ″²)dx + ∫M·u″·φ dx "
    "− ½∫q·z_q·φ²dx − ½·P·z_P·φ(a)². Fork supports (u = φ = 0, u″ = φ″ = 0 at the ends); u and φ are sine "
    "series of 20 terms each and the smallest load factor is found from the generalised eigenvalue problem by "
    "Jacobi rotations. Checked against the closed form for uniform moment.",
)


def _jacobi_max(a: list[list[float]]) -> float:
    """Largest eigenvalue of a symmetric matrix by cyclic Jacobi rotations."""
    n = len(a)
    a = [row[:] for row in a]
    for _ in range(60):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off < 1e-22 * max(1e-300, sum(a[i][i] ** 2 for i in range(n))):
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if abs(apq) < 1e-300:
                    continue
                theta = (a[q][q] - a[p][p]) / (2.0 * apq)
                t = math.copysign(1.0, theta) / (abs(theta) + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0)
                s = t * c
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p] = c * akp - s * akq
                    a[k][q] = s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k] = c * apk - s * aqk
                    a[q][k] = s * apk + c * aqk
    return max(a[i][i] for i in range(n))


def load_factor(e, g, iz, it, iw, length, moment, q=0.0, zq=0.0, p=0.0, zp=0.0, a=0.0, terms=TERMS):
    """Critical multiplier on the given loading. moment(x) in N·mm, q in N/mm, P in N, lengths in mm."""
    n = terms
    h = length / POINTS
    xs = [i * h for i in range(POINTS + 1)]
    wts = [h / 3.0 * (1 if i in (0, POINTS) else (4 if i % 2 else 2)) for i in range(POINTS + 1)]
    ms = [moment(x) for x in xs]
    sines = [[math.sin((k + 1) * math.pi * x / length) for x in xs] for k in range(n)]
    kk = [(k + 1) * math.pi / length for k in range(n)]
    stiff = [e * iz * kk[k] ** 4 * length / 2.0 for k in range(n)]
    stiff += [(g * it * kk[k] ** 2 + e * iw * kk[k] ** 4) * length / 2.0 for k in range(n)]
    gmat = [[0.0] * (2 * n) for _ in range(2 * n)]
    for i in range(n):
        si = sines[i]
        for j in range(n):
            sj = sines[j]
            mint = sum(w * m * a1 * b1 for w, m, a1, b1 in zip(wts, ms, si, sj, strict=True))
            coup = kk[i] ** 2 * mint  # −∫M·u_i″·φ_j dx with u_i″ = −k_i²·sin
            gmat[i][n + j] = gmat[n + j][i] = coup
            if j >= i:
                hq = q * zq * sum(w * a1 * b1 for w, a1, b1 in zip(wts, si, sj, strict=True))
                hp = p * zp * math.sin(kk[i] * a) * math.sin(kk[j] * a)
                gmat[n + i][n + j] = gmat[n + j][n + i] = hq + hp
    scaled = [[gmat[i][j] / math.sqrt(stiff[i] * stiff[j]) for j in range(2 * n)] for i in range(2 * n)]
    mu = _jacobi_max(scaled)
    return 1.0 / mu if mu > 0 else math.inf


def _formula(v, ctx):
    e, g = v["elastic_modulus"], v["shear_modulus"]
    iz, it, iw = v["inertia_z"], v["torsion_constant"], v["warping_constant"]
    length = v["length"]
    ma, mb = v["end_moment_left"] * 1e6, v["end_moment_right"] * 1e6
    q = v["uniform_load"]  # kN/m = N/mm
    p = v["point_load"] * 1e3
    a = v["point_load_position"]
    if p != 0 and not 0 < a < length:
        raise CalcError(
            "invalid_value",
            "The point load must lie inside the span.",
            hint="Give point_load_position between 0 and the length.",
        )
    if ma == mb == q == p == 0:
        raise CalcError("missing_input", "No load given.", hint="Give end moments, a uniform load or a point load.")

    def moment(x):
        m = ma + (mb - ma) * x / length + q * x * (length - x) / 2.0
        if p:
            m += p * x * (length - a) / length if x <= a else p * a * (length - x) / length
        return m

    lam = load_factor(e, g, iz, it, iw, length, moment, q, v["uniform_load_height"], p, v["point_load_height"], a)
    if not math.isfinite(lam):
        raise CalcError("out_of_scope", "No lateral-torsional buckling under this loading.", hint="Check the loads.")
    grid = [moment(length * i / 400.0) for i in range(401)]
    mmax = max(grid, key=abs)
    mcr = lam * abs(mmax)
    m_uniform = math.pi / length * math.sqrt(e * iz * (g * it + math.pi**2 * e * iw / length**2))
    if abs(v["uniform_load_height"]) > 0 or abs(v["point_load_height"]) > 0:
        ctx.warn("load_height_in_factor", "The equivalent C_1 includes the effect of the load height.")
    return {
        "critical_moment": mcr / 1e6,
        "load_factor": lam,
        "max_moment": abs(mmax) / 1e6,
        "uniform_moment_mcr": m_uniform / 1e6,
        "equivalent_c1": mcr / m_uniform,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Elastic critical moment by the energy method (any moment diagram)",
        version="1.0.0",
        summary=(
            "Elastic critical moment of a doubly symmetric beam with fork supports under any combination of "
            "end moments, a uniform load and a point load, each load at its own height above the shear centre. "
            "Solves the buckling eigenvalue problem by the Rayleigh-Ritz energy method with sine series, so no "
            "C_1 or C_2 factor has to be looked up; the equivalent C_1 is reported for comparison."
        ),
        keywords=(
            "elastic critical moment",
            "Mcr energy method",
            "Rayleigh-Ritz lateral torsional buckling",
            "eigenvalue Mcr",
            "load height destabilising",
            "临界弯矩 能量法",
            "侧扭屈曲 特征值",
            "任意弯矩图 临界弯矩",
        ),
        inputs=(
            Param("length", "Length between fork supports.", unit="mm", symbol="L", **_POS),
            Param("inertia_z", "Second moment of area about the minor axis.", unit="mm**4", symbol="I_z", **_POS),
            Param("torsion_constant", "St Venant torsion constant.", unit="mm**4", symbol="I_t", **_POS),
            Param("warping_constant", "Warping constant.", unit="mm**6", symbol="I_w", hard_min=0.0),
            Param(
                "end_moment_left",
                "Moment at the left end, sagging positive.",
                unit="kN*m",
                symbol="M_A",
                required=False,
                default=0.0,
                default_reason="No end moment.",
            ),
            Param(
                "end_moment_right",
                "Moment at the right end, sagging positive.",
                unit="kN*m",
                symbol="M_B",
                required=False,
                default=0.0,
                default_reason="No end moment.",
            ),
            Param(
                "uniform_load",
                "Uniform load, downward positive.",
                unit="kN/m",
                symbol="q",
                required=False,
                default=0.0,
                default_reason="No uniform load.",
            ),
            Param(
                "uniform_load_height",
                "Height of the uniform load above the shear centre (top flange positive).",
                unit="mm",
                symbol="z_q",
                required=False,
                default=0.0,
                default_reason="Load at the shear centre.",
            ),
            Param(
                "point_load",
                "Point load, downward positive.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="No point load.",
            ),
            Param(
                "point_load_position",
                "Distance of the point load from the left end.",
                unit="mm",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="Only needed with a point load.",
                hard_min=0.0,
            ),
            Param(
                "point_load_height",
                "Height of the point load above the shear centre.",
                unit="mm",
                symbol="z_P",
                required=False,
                default=0.0,
                default_reason="Load at the shear centre.",
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                default=210000.0,
                default_reason="Structural steel.",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="MPa",
                symbol="G",
                required=False,
                default=81000.0,
                default_reason="Structural steel.",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("critical_moment", "Elastic critical moment, at the section of largest moment.", "kN*m", "M_cr"),
            Output("load_factor", "Factor on the given loads at buckling.", "1", "α_cr"),
            Output("max_moment", "Largest moment under the given loads.", "kN*m", "M_max"),
            Output("uniform_moment_mcr", "M_cr under uniform moment.", "kN*m", "M_cr,0", intermediate=True),
            Output("equivalent_c1", "M_cr/M_cr,0.", "1", "C_1,eq"),
        ),  # fmt: skip
        formulas=(
            "U = ½∫(E·I_z·u″² + G·I_t·φ′² + E·I_w·φ″²)dx",
            "δ²Π = U + ∫M·u″·φ dx − ½∫q·z_q·φ²dx − ½·P·z_P·φ(a)²",
            "u = Σ a_n·sin(nπx/L),   φ = Σ b_n·sin(nπx/L)",
            "det(K − α_cr·G) = 0,   M_cr = α_cr·M_max",
            "M_cr,0 = (π/L)·√(E·I_z·(G·I_t + π²·E·I_w/L²))",
        ),
        assumptions=(
            "Doubly symmetric section, fork supports at both ends, no intermediate restraint, small displacements.",
            "Twenty sine terms for each of u and φ; point loads converge more slowly than distributed ones.",
        ),
        limitations=(
            "Monosymmetric sections, warping or lateral end fixity, cantilevers and continuous restraint are "
            "not covered.",
        ),
        sources=(ENERGY,),
        related=("mechanical/G-3301", "mechanical/G-3302"),
        formula=_formula,
    )
)
