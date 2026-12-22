"""mechanical/G-9308 — stresses and lateral stability of an I-beam lifted by two vertical slings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9308"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_N_END, _N_MID = 8, 32
_GAUSS = (
    (0.2386191860831969, 0.46791393457269104),
    (0.6612093864662645, 0.36076157304813861),
    (0.9324695142031521, 0.17132449237917036),
)

THEORY = Source(
    title="Energy analysis of a doubly symmetric beam hanging from two vertical slings (own derivation, restated in "
    "our own words)",
    license_status="own_derivation",
    note=(
        "Vertical slings give no lateral restraint, so the beam is free to roll about the attachment points, a "
        "height y_r above its centroid, and to bend sideways between them. For a small rotation φ(x) the lateral "
        "moment is −M·φ, which gives u″ = −Mφ/(EI_z) exactly, and the lateral displacement drops out of the second "
        "variation: 2δ²Π = ∫(GI_t·φ′² + EI_w·φ″²)dx + Σ R·y_r·φ_s² − ∫M²φ²/(EI_z)dx, with R = wL/2 at each lift "
        "point s. Multiplying the weight by λ scales the second term by λ and the third by λ², and the smallest λ "
        "that makes the form singular is found by counting negative pivots. For a beam that does not twist it is "
        "λ = y_r/z₀ with z₀ = ∫M²dx/(EI_z·wL), the shift of the centre of gravity per radian of roll. An initial "
        "parabolic sweep adds the load −∫M·u₀″·φ dx and a lift-point offset e adds R·e·φ_s; the tilt follows from "
        "the linear system. Solved with cubic Hermite elements. Checked against the rigid-roll closed form and, "
        "for a very high attachment, against the fork-supported beam of G-3309."
    ),
)


def _ldl(k, f=None):
    """In-place banded LDLᵀ (half-bandwidth 3); returns the number of negative pivots and the solution for f."""
    n = len(k)
    neg = 0
    x = list(f) if f is not None else None
    for c in range(n):
        d = k[c][0]
        if d < 0:
            neg += 1
        if d == 0:
            d = 1e-300
        for r in range(c + 1, min(c + 4, n)):
            m = k[c][r - c] / d
            if m:
                for j in range(r, min(c + 4, n)):
                    k[r][j - r] -= m * k[c][j - c]
                if x is not None:
                    x[r] -= m * x[c]
    if x is not None:
        for c in range(n - 1, -1, -1):
            s = x[c]
            for r in range(c + 1, min(c + 4, n)):
                s -= k[c][r - c] * x[r]
            x[c] = s / k[c][0]
    return neg, x


def _shape(t, le):
    n = (1 - 3 * t * t + 2 * t**3, le * (t - 2 * t * t + t**3), 3 * t * t - 2 * t**3, le * (t**3 - t * t))
    d1 = ((6 * t * t - 6 * t) / le, 1 - 4 * t + 3 * t * t, (6 * t - 6 * t * t) / le, 3 * t * t - 2 * t)
    d2 = ((12 * t - 6) / le**2, (6 * t - 4) / le, (6 - 12 * t) / le**2, (6 * t - 2) / le)
    return n, d1, d2


def _formula(v, ctx):
    h, b, tf, tw = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    if 2 * tf >= h or tw > b:
        raise CalcError("invalid_value", "The plates do not form an I-section.", hint="Check h, b, t_f and t_w.")
    length, a = v["length"] * 1000.0, v["overhang"] * 1000.0
    if a >= length / 2:
        raise CalcError("invalid_value", "The overhang must be less than half the length.", hint="Give a < L/2.")
    e, g, yr = v["elastic_modulus"], v["shear_modulus"], v["roll_axis_height"]
    w = v["self_weight"] * v["dynamic_factor"]  # kN/m = N/mm
    hw, hs = h - 2 * tf, h - tf
    iy = (b * h**3 - (b - tw) * hw**3) / 12
    iz = (2 * tf * b**3 + hw * tw**3) / 12
    it = (2 * b * tf**3 + hw * tw**3) / 3
    iw = tf * b**3 * hs**2 / 24
    r = w * length / 2

    def moment(x):
        return -w * x * x / 2 + r * max(x - a, 0.0) + r * max(x - (length - a), 0.0)

    xs = [a * k / _N_END for k in range(_N_END)] if a > 0 else []
    s1 = len(xs)
    xs += [a + (length - 2 * a) * k / _N_MID for k in range(_N_MID + 1)]
    s2 = len(xs) - 1
    if a > 0:
        xs += [length - a + a * k / _N_END for k in range(1, _N_END + 1)]
    nd = 2 * len(xs)
    scale = length  # the rotation gradient is scaled by L to condition the matrix
    ks, km = [[0.0] * 4 for _ in range(nd)], [[0.0] * 4 for _ in range(nd)]
    fm = [0.0] * nd
    m2 = 0.0
    for k in range(len(xs) - 1):
        le = xs[k + 1] - xs[k]
        for gx, gw in _GAUSS:
            for t in ((1 - gx) / 2, (1 + gx) / 2):
                wt = gw * le / 2
                m = moment(xs[k] + t * le)
                m2 += wt * m * m
                n, d1, d2 = _shape(t, le)
                for i in range(4):
                    si = 1.0 if i % 2 == 0 else 1 / scale
                    fm[2 * k + i] += wt * m * n[i] * si
                    for j in range(i, 4):
                        sj = si if j % 2 == 0 else si / scale
                        ks[2 * k + i][j - i] += (
                            wt
                            * (g * it * d1[i] * d1[j] + e * iw * d2[i] * d2[j])
                            * (si * (1.0 if j % 2 == 0 else 1 / scale))
                        )
                        km[2 * k + i][j - i] += wt * m * m / (e * iz) * n[i] * n[j] * sj
    lifts = (2 * s1, 2 * s2)

    def matrix(lam):
        out = [[p - lam * lam * q for p, q in zip(rs, rm, strict=True)] for rs, rm in zip(ks, km, strict=True)]
        for d in lifts:
            out[d][0] += lam * r * yr
        return out

    z0 = m2 / (e * iz * w * length)
    hi = yr / z0  # the beam that does not twist is an upper bound
    lo = 0.0
    hi *= 1 + 1e-9
    for _ in range(80):
        mid = (lo + hi) / 2
        if _ldl(matrix(mid))[0]:
            hi = mid
        else:
            lo = mid
    lam = (lo + hi) / 2
    m_mid, m_lift = moment(length / 2), moment(a)
    m_max = max(abs(m_mid), abs(m_lift))
    out = {
        "stability_factor": lam,
        "rigid_roll_factor": yr / z0,
        "sling_force": r / 1e3,
        "moment_midspan": m_mid / 1e6,
        "moment_lift_point": m_lift / 1e6 if a > 0 else 0.0,
        "bending_stress": m_max * h / 2 / iy,
        "cg_shift_per_radian": z0,
        "inertia_z": iz,
        "torsion_constant": it,
        "warping_constant": iw,
    }
    if lam <= 1:
        ctx.warn("unstable_lift", "The beam rolls over under its own weight with this lifting arrangement.")
        return out
    curv = 8 * v["initial_sweep"] / length**2
    f = [curv * q for q in fm]
    if sum(f[::2]) < 0:
        f = [-q for q in f]
    for d in lifts:
        f[d] += r * v["lift_offset"]
    phi = _ldl(matrix(1.0), f)[1]
    tilt = max((abs(p) for p in phi[::2]), default=0.0)
    worst = 0.0
    for k in range(len(xs) - 1):
        le = xs[k + 1] - xs[k]
        q = [phi[2 * k], phi[2 * k + 1] / scale, phi[2 * k + 2], phi[2 * k + 3] / scale]
        for t in (0.0, 0.5, 1.0):
            n, _d1, d2 = _shape(t, le)
            ph = sum(p * s for p, s in zip(n, q, strict=True))
            m = moment(xs[k] + t * le)
            sy, sz = m * h / 2 / iy, -m * ph * b / 2 / iz
            sw = e * hs * b / 4 * sum(p * s for p, s in zip(d2, q, strict=True))
            worst = max(worst, abs(sy + sz + sw), abs(sy - sz - sw), abs(sy + sz - sw), abs(sy - sz + sw))
    out["tilt_midspan"] = abs(phi[2 * ((s1 + s2) // 2)]) * 180 / math.pi
    out["tilt_max"] = tilt * 180 / math.pi
    out["combined_stress"] = worst
    if tilt > 0.2:
        ctx.warn("large_tilt", "The tilt is beyond the small-rotation range of the analysis; change the arrangement.")
    return out


def _p(key, text, unit, symbol, **kw):
    return Param(key, text, unit=unit, symbol=symbol, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Lifting an I-beam with two vertical slings: stresses, roll stability and tilt",
        version="1.0.0",
        tier="open",
        summary=(
            "Self-weight stresses and lateral stability of a doubly symmetric I-beam hanging from two symmetric "
            "vertical slings: the factor on the weight at which the beam rolls over and buckles sideways, allowing "
            "for lateral bending, twist and warping, and the tilt and combined stress caused by an initial sweep "
            "and an offset of the lift points."
        ),
        keywords=(
            "beam lifting stability",
            "hanging beam roll",
            "erection of slender girder",
            "钢梁吊装稳定",
            "起吊 侧扭屈曲",
        ),
        inputs=(
            _p("depth", "Overall depth.", "mm", "h", **_POS),
            _p("flange_width", "Flange width.", "mm", "b", **_POS),
            _p("flange_thickness", "Flange thickness.", "mm", "t_f", **_POS),
            _p("web_thickness", "Web thickness.", "mm", "t_w", **_POS),
            _p("length", "Length of the beam.", "m", "L", **_POS),
            _p("overhang", "Distance from each end to its lift point.", "m", "a", hard_min=0.0),
            _p("self_weight", "Weight of the beam per length.", "kN/m", "w", **_POS),
            _p("roll_axis_height", "Height of the sling attachment above the centroid.", "mm", "y_r", **_POS),
            _p(
                "dynamic_factor",
                "Factor on the weight for hoisting.",
                "1",
                "ψ",
                required=False,
                default=1.0,
                default_reason="static weight",
                **_POS,
            ),
            _p(
                "initial_sweep",
                "Initial sideways bow at mid-length over the full length (parabola).",
                "mm",
                "δ_0",
                required=False,
                default=0.0,
                default_reason="straight beam",
                hard_min=0.0,
            ),
            _p(
                "lift_offset",
                "Sideways offset of both lift points from the web, on the unfavourable side.",
                "mm",
                "e_l",
                required=False,
                default=0.0,
                default_reason="lift points centred on the web",
                hard_min=0.0,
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
        ),
        outputs=(
            Output("stability_factor", "Factor on the weight at which the hanging beam becomes unstable.", "1", "λ_cr"),
            Output("tilt_max", "Largest tilt from sweep and lift-point offset.", "deg", "φ_max"),
            Output("tilt_midspan", "Tilt at mid-length.", "deg", "φ_mid"),
            Output(
                "combined_stress", "Largest flange-tip stress with tilt (biaxial bending and warping).", "MPa", "σ_max"
            ),
            Output("bending_stress", "Largest bending stress of the upright beam.", "MPa", "σ_b"),
            Output("sling_force", "Force in each vertical sling.", "kN", "R"),
            Output("moment_midspan", "Moment at mid-length, sagging positive.", "kN*m", "M_mid"),
            Output("moment_lift_point", "Moment at the lift points, hogging negative.", "kN*m", "M_lift"),
            Output("rigid_roll_factor", "The same factor for a beam that does not twist, y_r/z_0.", "1", "λ_r"),
            Output(
                "cg_shift_per_radian", "Sideways shift of the centre of gravity per radian of roll.", "mm", "z_0", True
            ),
            Output("inertia_z", "Second moment of area about the weak axis.", "mm**4", "I_z", True),
            Output("torsion_constant", "St Venant torsion constant, Σbt³/3.", "mm**4", "I_t", True),
            Output("warping_constant", "Warping constant, t_f·b³·h_s²/24.", "mm**6", "I_w", True),
        ),
        formulas=(
            "R = ψ·w·L/2;   u″ = −M·φ/(E·I_z)",
            "∫(GI_t·φ′² + EI_w·φ″²)dx + λ·Σ R·y_r·φ_s²",
            "   − λ²·∫M²·φ²/(E·I_z)dx = 0  →  λ_cr",
            "λ_r = y_r/z_0;   z_0 = ∫M²dx/(E·I_z·ψ·w·L)",
        ),
        assumptions=(
            "Vertical slings (spreader beam) that swing freely, placed symmetrically and attached at the same height; "
            "the attachment does not deform.",
            "Linear elastic behaviour, small rotations, root radii ignored.",
        ),
        limitations=(
            "Doubly symmetric uniform I-sections only. Inclined slings add axial compression and are not covered, "
            "nor are wind, swinging, local bending at the clamps, or a beam seated on supports or a truck.",
        ),
        sources=(THEORY,),
        related=("mechanical/G-3309", "mechanical/G-9306", "mechanical/G-9307"),
        formula=_formula,
    )
)
