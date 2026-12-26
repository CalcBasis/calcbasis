"""mechanical/G-3306 — elastic critical moment of a monosymmetric I- or T-beam by the energy method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g3309_energy_critical_moment import POINTS, TERMS, _jacobi_max

CALC_ID = "mechanical/G-3306"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_LEVELS = ("top_flange", "shear_centre", "centroid", "bottom_flange")

ENERGY = Source(
    title="Energy method for lateral-torsional buckling of monosymmetric beams, with the Wagner term (own "
    "derivation, restated in our own words)",
    license_status="own_derivation",
    note=(
        "The second variation of the total potential of G-3309 gains the Wagner term ½∫M·β_y·φ′²dx: the "
        "longitudinal bending stress σ = M·z/I_y does work on the rotation of each fibre about the shear centre, "
        "½∫σ·r²·φ′²dA with r² = y² + (z − z_s)², and integrating over the section gives "
        "β_y = (1/I_y)∫z(y² + z²)dA − 2z_s (z downwards from the centroid, so β_y > 0 when the larger flange is on "
        "top, in compression under sagging moment). Thin-walled plate model: shear centre at h_s·I_z2/(I_z1 + I_z2) "
        "below the top flange midline and I_w = I_z1·I_z2·h_s²/(I_z1 + I_z2) from the flanges, I_t = Σbt³/3. Fork "
        "supports, 20-term sine series for u and φ, smallest load factor by Jacobi rotations as in G-3309. Checked "
        "against the uniform-moment closed form, which the one-term solution reproduces exactly."
    ),
)


def _section(v):
    b1, t1, b2, t2 = (
        v["top_flange_width"],
        v["top_flange_thickness"],
        v["bottom_flange_width"],
        v["bottom_flange_thickness"],
    )
    hw, tw = v["web_depth"], v["web_thickness"]
    if (b1 == 0) != (t1 == 0) or (b2 == 0) != (t2 == 0):
        raise CalcError("invalid_value", "A flange needs both a width and a thickness, or neither.", hint="Check b, t.")
    if b1 == 0 and b2 == 0:
        raise CalcError("invalid_value", "At least one flange is needed.", hint="Give a top or bottom flange.")
    hs = hw + (t1 + t2) / 2  # distance between flange midlines (or to the free end of a tee stem)
    a1, a2, aw = b1 * t1, b2 * t2, hw * tw
    area = a1 + a2 + aw
    zw = t1 / 2 + hw / 2
    zc = (a2 * hs + aw * zw) / area  # centroid below the top flange midline
    iy = a1 * zc**2 + a2 * (hs - zc) ** 2 + tw * hw**3 / 12 + aw * (zw - zc) ** 2 + (b1 * t1**3 + b2 * t2**3) / 12
    i1, i2 = t1 * b1**3 / 12, t2 * b2**3 / 12
    iz = i1 + i2 + hw * tw**3 / 12
    it = (b1 * t1**3 + b2 * t2**3 + hw * tw**3) / 3
    zs = hs * i2 / (i1 + i2)
    iw = i1 * i2 * hs**2 / (i1 + i2)
    za, zb = t1 / 2 - zc, hs - t2 / 2 - zc  # web ends from the centroid
    wag = -zc * t1 * (b1**3 / 12 + b1 * zc**2) + (hs - zc) * t2 * (b2**3 / 12 + b2 * (hs - zc) ** 2)
    wag += tw * (zb**4 - za**4) / 4
    beta = wag / iy - 2 * (zs - zc)
    if abs(beta) < 1e-9 * hs:
        beta = 0.0  # doubly symmetric: snap round-off
    level = {"top_flange": 0.0, "shear_centre": zs, "centroid": zc, "bottom_flange": hs}
    return {"area": area, "zc": zc, "iy": iy, "iz": iz, "it": it, "zs": zs, "iw": iw, "beta": beta, "hs": hs,
            "level": level}  # fmt: skip


def load_factor(e, g, s, length, moment, q=0.0, zq=0.0, p=0.0, zp=0.0, a=0.0, terms=TERMS):
    """Critical multiplier; heights z above the shear centre, moment(x) sagging positive, all in N and mm."""
    n = terms
    h = length / POINTS
    xs = [i * h for i in range(POINTS + 1)]
    wts = [h / 3.0 * (1 if i in (0, POINTS) else (4 if i % 2 else 2)) for i in range(POINTS + 1)]
    ms = [moment(x) for x in xs]
    kk = [(k + 1) * math.pi / length for k in range(n)]
    sines = [[math.sin(kk[k] * x) for x in xs] for k in range(n)]
    cosines = [[math.cos(kk[k] * x) for x in xs] for k in range(n)]
    stiff = [e * s["iz"] * kk[k] ** 4 * length / 2.0 for k in range(n)]
    stiff += [(g * s["it"] + e * s["iw"] * kk[k] ** 2) * kk[k] ** 2 * length / 2.0 for k in range(n)]
    gmat = [[0.0] * (2 * n) for _ in range(2 * n)]
    for i in range(n):
        si, ci = sines[i], cosines[i]
        for j in range(n):
            sj = sines[j]
            mint = sum(w * m * a1 * b1 for w, m, a1, b1 in zip(wts, ms, si, sj, strict=True))
            gmat[i][n + j] = gmat[n + j][i] = kk[i] ** 2 * mint
            if j >= i:
                cj = cosines[j]
                wagner = (
                    -s["beta"]
                    * kk[i]
                    * kk[j]
                    * sum(w * m * a1 * b1 for w, m, a1, b1 in zip(wts, ms, ci, cj, strict=True))
                )
                hq = q * zq * sum(w * a1 * b1 for w, a1, b1 in zip(wts, si, sj, strict=True))
                hp = p * zp * math.sin(kk[i] * a) * math.sin(kk[j] * a)
                gmat[n + i][n + j] = gmat[n + j][n + i] = wagner + hq + hp
    scaled = [[gmat[i][j] / math.sqrt(stiff[i] * stiff[j]) for j in range(2 * n)] for i in range(2 * n)]
    mu = _jacobi_max(scaled)
    return 1.0 / mu if mu > 0 else math.inf


def _formula(v, ctx):
    e, g = v["elastic_modulus"], v["shear_modulus"]
    s = _section(v)
    length = v["length"] * 1000.0
    ma, mb = v["end_moment_left"] * 1e6, v["end_moment_right"] * 1e6
    q, p = v["uniform_load"], v["point_load"] * 1e3
    a = v["point_load_position"] * 1000.0 if v["point_load_position"] is not None else length / 2
    if p != 0 and not 0 < a < length:
        raise CalcError("invalid_value", "The point load must lie inside the span.", hint="Give 0 < a < L.")
    if ma == mb == q == p == 0:
        raise CalcError("missing_input", "No load given.", hint="Give end moments, a uniform load or a point load.")

    def moment(x):
        m = ma + (mb - ma) * x / length + q * x * (length - x) / 2.0
        if p:
            m += p * x * (length - a) / length if x <= a else p * a * (length - x) / length
        return m

    zq = s["zs"] - s["level"][v["uniform_load_level"]]
    zp = s["zs"] - s["level"][v["point_load_level"]]
    lam = load_factor(e, g, s, length, moment, q, zq, p, zp, a)
    if not math.isfinite(lam):
        raise CalcError("out_of_scope", "No lateral-torsional buckling under this loading.", hint="Check the loads.")
    mmax = max((moment(length * i / 400.0) for i in range(401)), key=abs)
    mcr = lam * abs(mmax)
    pe = math.pi**2 * e * s["iz"] / length**2
    bh = s["beta"] / 2 * (1 if mmax > 0 else -1)
    m0 = pe * (bh + math.sqrt(bh * bh + (s["iw"] + g * s["it"] * length**2 / (math.pi**2 * e)) / s["iz"]))
    if s["iw"] == 0.0:
        ctx.warn("no_warping_stiffness", "One flange is missing: I_w is taken as zero (tee section).")
    return {
        "critical_moment": mcr / 1e6,
        "load_factor": lam,
        "max_moment": abs(mmax) / 1e6,
        "monosymmetry_constant": s["beta"],
        "uniform_moment_mcr": m0 / 1e6,
        "equivalent_c1": mcr / m0,
        "shear_centre_depth": s["zs"],
        "centroid_depth": s["zc"],
        "inertia_y": s["iy"],
        "inertia_z": s["iz"],
        "torsion_constant": s["it"],
        "warping_constant": s["iw"],
    }


def _p(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, **kw)


_ZERO = {"required": False, "default": 0.0, "hard_min": 0.0}

register(
    Calculation(
        id=CALC_ID,
        name="Elastic critical moment of a monosymmetric I- or T-beam (energy method)",
        version="1.0.1",
        summary=(
            "Elastic critical moment of a fork-supported I-beam with unequal flanges, or a tee, under any mix of end "
            "moments, a uniform load and a point load at the top flange, shear centre, centroid or bottom flange. "
            "Works out the shear centre, warping constant and monosymmetry constant β_y from the plate sizes and "
            "solves the buckling problem by the Rayleigh-Ritz energy method with the Wagner term."
        ),
        keywords=(
            "monosymmetric beam critical moment",
            "unequal flange I beam lateral torsional buckling",
            "tee beam Mcr",
            "Wagner coefficient",
            "单轴对称 工字梁 临界弯矩",
            "T 形梁 侧扭屈曲",
        ),  # fmt: skip
        inputs=(
            _p("length", "Length between fork supports.", "m", "L", **_POS),
            _p(
                "top_flange_width",
                "Top flange width (0 for a tee with its flange at the bottom).",
                "mm",
                "b_1",
                hard_min=0.0,
            ),
            _p("top_flange_thickness", "Top flange thickness (0 if there is none).", "mm", "t_1", hard_min=0.0),
            _p(
                "bottom_flange_width",
                "Bottom flange width (0 for a tee with its flange on top).",
                "mm",
                "b_2",
                hard_min=0.0,
            ),
            _p("bottom_flange_thickness", "Bottom flange thickness (0 if there is none).", "mm", "t_2", hard_min=0.0),
            _p(
                "web_depth",
                "Clear web depth between the flanges (for a tee, the stem below the flange).",
                "mm",
                "h_w",
                **_POS,
            ),
            _p("web_thickness", "Web thickness.", "mm", "t_w", **_POS),
            _p(
                "end_moment_left",
                "Moment at the left end, sagging positive.",
                "kN*m",
                "M_A",
                **{**_ZERO, "hard_min": None},
                default_reason="no end moment",
            ),
            _p(
                "end_moment_right",
                "Moment at the right end, sagging positive.",
                "kN*m",
                "M_B",
                **{**_ZERO, "hard_min": None},
                default_reason="no end moment",
            ),
            _p(
                "uniform_load",
                "Uniform load, downward positive.",
                "kN/m",
                "q",
                **{**_ZERO, "hard_min": None},
                default_reason="no uniform load",
            ),
            Param(
                "uniform_load_level",
                "Where the uniform load acts. top_flange and bottom_flange are the mid-planes of the flanges.",
                kind="choice",
                choices=_LEVELS,
                default="top_flange",
                default_reason="floor or roof loads usually bear on the top flange",
            ),
            _p(
                "point_load",
                "Point load, downward positive.",
                "kN",
                "P",
                **{**_ZERO, "hard_min": None},
                default_reason="no point load",
            ),
            _p(
                "point_load_position",
                "Distance of the point load from the left end (default midspan).",
                "m",
                "a",
                required=False,
            ),
            Param(
                "point_load_level",
                "Where the point load acts. top_flange and bottom_flange are the mid-planes of the flanges.",
                kind="choice",
                choices=_LEVELS,
                default="top_flange",
                default_reason="loads usually bear on the top flange",
            ),
            _p(
                "elastic_modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                required=False,
                default=210000.0,
                default_reason="EN 1993-1-1 3.2.6(1)",
                **_POS,
            ),
            _p(
                "shear_modulus",
                "Shear modulus.",
                "MPa",
                "G",
                required=False,
                default=81000.0,
                default_reason="EN 1993-1-1 3.2.6(1)",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("critical_moment", "Elastic critical moment, at the section of largest moment.", "kN*m", "M_cr"),
            Output("load_factor", "Factor on the given loads at buckling.", "1", "α_cr"),
            Output("max_moment", "Largest moment under the given loads.", "kN*m", "M_max"),
            Output("monosymmetry_constant", "β_y, positive when the larger flange is on top.", "mm", "β_y"),
            Output(
                "uniform_moment_mcr",
                "M_cr under uniform moment of the same sign as M_max.",
                "kN*m",
                "M_cr,0",
                intermediate=True,
            ),
            Output("equivalent_c1", "M_cr/M_cr,0.", "1", "C_1,eq"),
            Output("shear_centre_depth", "Shear centre below the top flange midline.", "mm", "z_s", intermediate=True),
            Output("centroid_depth", "Centroid below the top flange midline.", "mm", "z_c", intermediate=True),
            Output("inertia_y", "Major-axis second moment of area.", "mm**4", "I_y", intermediate=True),
            Output("inertia_z", "Minor-axis second moment of area.", "mm**4", "I_z", intermediate=True),
            Output("torsion_constant", "St Venant torsion constant.", "mm**4", "I_t", intermediate=True),
            Output("warping_constant", "Warping constant.", "mm**6", "I_w", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "U = ½∫(E·I_z·u″² + G·I_t·φ′² + E·I_w·φ″²)dx",
            "W = ½∫q·z_q·φ²dx + ½·P·z_P·φ(a)²",
            "δ²Π = U + ∫M·u″·φ dx + ½∫M·β_y·φ′²dx − W",
            "β_y = (1/I_y)∫z(y² + z²)dA − 2z_s",
            "z_s = h_s·I_z2/(I_z1 + I_z2),   I_w = I_z1·I_z2·h_s²/(I_z1 + I_z2)",
            "M_cr,0 = (π²EI_z/L²)·[β_y/2 + √((β_y/2)² + (I_w + G·I_t·L²/(π²E))/I_z)]",
        ),
        assumptions=(
            "Thin-walled plate model: flanges and web as plates on their midlines (root radii and welds ignored); "
            "the shear centre and I_w come from the flanges alone.",
            "Fork supports at both ends, no intermediate restraint, small displacements, 20 sine terms each for u "
            "and φ.",
        ),
        limitations=(
            "Sections symmetric about the web only; channels, angles, cantilevers and warping or lateral end "
            "fixity are not covered.",
        ),
        sources=(ENERGY,),
        related=("mechanical/G-3309", "mechanical/G-3301"),
        formula=_formula,
    )
)
