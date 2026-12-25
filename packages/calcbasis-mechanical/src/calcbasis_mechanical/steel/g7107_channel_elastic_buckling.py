"""mechanical/G-7107 — elastic local and distortional buckling of a cold-formed channel by finite strips."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._finite_strip import channel, load_factor, refine, signature

CALC_ID = "mechanical/G-7107"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
E_AISI = 203395.3  # 29,500 ksi

METHOD = Source(
    title="Semi-analytical finite strip method for thin-walled sections, own derivation",
    license_status="own_derivation",
    note="Stiffness matrices integrated numerically from thin plate theory with one half sine wave along the member; "
    "the buckling load is found by counting negative pivots.",
)
GUIDE = Source(
    title="AISI CF06-1, Direct Strength Method (DSM) Design Guide, June 2006 (B. W. Schafer)",
    publisher="American Iron and Steel Institute",
    url="https://core.ac.uk/download/229129358.pdf",
    license_status="method_cited",
    section="3.2.1 and 3.2.3",
    note="Printed finite strip results for a lipped channel and a track, used as verification cases. Read as extracted "
    "text on 2026-12-22. Method cited; text not reproduced.",
)


def _flattest(curve, start):
    """Index of the flattest rising point after the local minimum, or None if the curve has none."""
    slopes = [math.log(b[1] / a[1]) for a, b in zip(curve, curve[1:], strict=False)]
    for i in range(start + 1, len(slopes) - 1):
        if slopes[i] <= 0.0:
            return None
        if slopes[i] < slopes[i - 1] and slopes[i] <= slopes[i + 1]:
            return i
    return None


def _formula(v, ctx):
    d, b, c, t, r = v["depth"], v["flange_width"], v["lip_length"] or 0.0, v["thickness"], v["inside_radius"]
    rm = r + t / 2.0
    if d <= 2.0 * (r + t) or b <= (2.0 if c else 1.0) * (r + t) or (c and c <= r + t):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the corners do not fit into this shape.",
            hint="Check the outside dimensions and the inside radius. Leave lip_length out for a plain channel.",
        )
    if 2.0 * c >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lips meet each other.",
            hint="Use a lip shorter than half of the depth.",
        )
    slender = max(d, b) / t
    if slender > 2000.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: depth or flange is more than 2000 times the thickness.",
            hint="Check the dimensions; the strip model is made for cold-formed sections.",
        )
    if slender > 300.0:
        ctx.warn("very_slender", "Depth or flange is more than 300 times the thickness.")
    points = channel(d, b, c, t, r)
    bending, fy, e, nu = v["loading"] == "bending", v["yield_strength"], v["elastic_modulus"], 0.3
    h = d - t
    stress = [fy * 2.0 * y / h if bending else fy for _, y in points]
    # area and modulus of the midline, exact arcs
    arcs = 4 if c else 2
    lip = c - t / 2.0 - rm if c else 0.0
    flat = b - t - 2.0 * rm if c else b - t / 2.0 - rm
    web, offset = h - 2.0 * rm, rm * (1.0 - 2.0 / math.pi)
    length = web + 2.0 * flat + 2.0 * lip + arcs * math.pi * rm / 2.0
    inertia = web**3 / 12.0 + flat * h * h / 2.0
    inertia += arcs * (rm**3 * (math.pi / 4.0 - 2.0 / math.pi) + math.pi * rm / 2.0 * (h / 2.0 - offset) ** 2)
    if c:
        inertia += 2.0 * (lip**3 / 12.0 + lip * (h / 2.0 - rm - lip / 2.0) ** 2)
    first_yield = fy * t * (inertia * 2.0 / h / 1e6 if bending else length / 1e3)
    curve = signature(points, t, stress, 0.3 * b, 9.0 * max(d, b), e, nu)
    lows = [i for i in range(1, len(curve) - 1) if curve[i][1] <= curve[i - 1][1] and curve[i][1] < curve[i + 1][1]]
    if not lows:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the curve has no local minimum, so local buckling cannot be told apart.",
            hint="The section is stocky: yielding governs, not local buckling.",
        )
    args = (points, t, stress, e, nu)
    waves = [refine(curve, i, *args) for i in lows]
    local = min(waves[:-1], key=lambda w: w[1]) if len(waves) > 1 else waves[0]
    distortional = waves[-1] if len(waves) > 1 else None
    if distortional is None and c:
        i = _flattest(curve, lows[0])
        if i is None:
            ctx.warn("no_distortional_mode", "The curve shows no distortional mode, so none is given.")
        else:
            where = math.sqrt(curve[i][0] * curve[i + 1][0])
            distortional = where, load_factor(points, t, stress, where, e, nu, curve[i][1], 1e-6)
            ctx.warn(
                "distortional_no_minimum",
                "The curve has no minimum for distortional buckling. The value is taken where it is flattest.",
            )
    elif distortional is None:
        ctx.warn("one_mode", "Without lips there is one mode. Use it for local and for distortional buckling.")
        distortional = local
    out = {}
    unit = "moment" if bending else "load"
    out[f"yield_{unit}"] = first_yield
    out[f"local_buckling_{unit}"] = local[1] * first_yield
    out |= {"local_ratio": local[1], "local_stress": local[1] * fy, "local_half_wavelength": local[0]}
    if distortional is not None:
        out[f"distortional_buckling_{unit}"] = distortional[1] * first_yield
        out |= {
            "distortional_ratio": distortional[1],
            "distortional_stress": distortional[1] * fy,
            "distortional_half_wavelength": distortional[0],
        }
    return out


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **{**_POS, **extra})


register(
    Calculation(
        id=CALC_ID,
        name="Elastic local and distortional buckling of a cold-formed channel (finite strip)",
        version="1.0.1",
        summary=(
            "Elastic local and distortional buckling load or moment of a lipped or plain cold-formed channel, from a "
            "finite strip analysis of the whole section. These are the inputs of the Direct Strength Method."
        ),
        keywords=(
            "finite strip method buckling",
            "elastic local buckling load channel",
            "distortional buckling stress lipped channel",
            "signature curve half-wavelength",
            "Pcrl Pcrd Mcrl Mcrd",
            "CUFSM alternative",
            "cold-formed steel elastic buckling",
            "有限条法 屈曲",
            "冷弯型钢 局部屈曲 畸变屈曲 应力",
            "卷边槽钢 弹性屈曲",
        ),
        inputs=(
            Param(
                "loading",
                "compression: uniform. bending: about the axis of symmetry, with first yield at the flange.",
                kind="choice",
                choices=("compression", "bending"),
            ),
            _mm("depth", "Outside depth of the web.", "D"),
            _mm("flange_width", "Outside flange width.", "B"),
            _mm("lip_length", "Outside lip length. Leave out for a track or plain channel.", "C", required=False),
            _mm("thickness", "Steel thickness without coating.", "t", hard_max=25.0),
            _mm("inside_radius", "Inside corner radius.", "R"),
            Param(
                "yield_strength",
                "Yield stress, for the yield load and the ratios.",
                unit="MPa",
                symbol="F_y",
                hard_min=150.0,
                hard_max=700.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. Poisson's ratio is 0.3.",
                unit="MPa",
                symbol="E",
                default=E_AISI,
                default_reason="29,500 ksi, the value used for cold-formed steel in the United States.",
                hard_min=150000.0,
                hard_max=250000.0,
            ),
        ),
        outputs=(
            Output("local_buckling_load", "Elastic local buckling load.", "kN", "P_crl"),
            Output("distortional_buckling_load", "Elastic distortional buckling load.", "kN", "P_crd"),
            Output("yield_load", "Yield load of the section.", "kN", "P_y"),
            Output("local_buckling_moment", "Elastic local buckling moment.", "kN*m", "M_crl"),
            Output("distortional_buckling_moment", "Elastic distortional buckling moment.", "kN*m", "M_crd"),
            Output("yield_moment", "Moment at first yield of the flange midline.", "kN*m", "M_y"),
            Output("local_ratio", "Local buckling over first yield.", "1", "α_l"),
            Output("distortional_ratio", "Distortional buckling over first yield.", "1", "α_d"),
            Output("local_stress", "Local buckling stress.", "MPa", "F_crl", intermediate=True),
            Output("distortional_stress", "Distortional buckling stress.", "MPa", "F_crd", intermediate=True),
            Output("local_half_wavelength", "Half-wavelength of local buckling.", "mm", "L_crl", intermediate=True),
            Output(
                "distortional_half_wavelength",
                "Half-wavelength of distortional buckling.",
                "mm",
                "L_crd",
                intermediate=True,
            ),
        ),
        formulas=(
            "det(K(L) − α·K_g(L)) = 0",
            "α_l = min α(L) (first minimum), α_d = min α(L) (last minimum)",
            "P_y = A·F_y, M_y = S·F_y",
            "P_cr = α·P_y, M_cr = α·M_y",
        ),
        assumptions=(
            "K and K_g are the elastic and geometric stiffness of the strips for the half-wavelength L.",
            "The ends are free to warp and do not translate, and the member is long against the half-wavelength.",
            "The top flange is in compression in bending. No sheathing or bracing restrains it.",
            "S refers to the midline of the flange.",
        ),
        limitations=(
            "Lengths up to nine times the depth are searched. Global buckling of the member is not covered.",
            "Channels with lips at right angles or without lips. No web stiffeners, holes, Z sections or hats.",
            "Where the curve has no second minimum, the distortional value depends on judgement.",
        ),
        sources=(METHOD, GUIDE),
        related=("mechanical/G-7105", "mechanical/G-7106", "mechanical/G-7113"),
        formula=_formula,
    )
)
