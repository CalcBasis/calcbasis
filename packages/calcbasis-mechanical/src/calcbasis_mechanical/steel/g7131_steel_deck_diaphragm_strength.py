"""mechanical/G-7131 — shear strength of a steel deck diaphragm without concrete, AISI S310-20 chapter D."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import check_profile, distribution, group_factor, panel_params, positions, s310
from ._aisi_s100 import basis_param

CALC_ID = "mechanical/G-7131"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
# (LRFD, ASD, LSD) of table B1.1-1
CONNECTION = {
    ("wind", "weld"): (0.75, 2.15, 0.60),
    ("wind", "screw"): (0.80, 2.00, 0.75),
    ("other", "weld"): (0.55, 3.00, 0.40),
    ("other", "screw"): (0.70, 2.30, 0.55),
}
STABILITY = (0.80, 2.00, 0.75)


def _available(value, basis, factors):
    lrfd, asd, lsd = factors
    return value / asd if basis == "ASD" else value * (lrfd if basis == "LRFD" else lsd)


def end_flute_factor(x, width):
    """Smallest n_d/w_t, 1/mm. The pattern goes on in the next panel, and the side lap fasteners are shared."""
    places = sorted({round(v, 3) for v in x})
    count = {p: sum(1 for v in x if abs(v - p) < 0.01) for p in places}
    first, last = places[1] - places[0], places[-1] - places[-2]
    found = []
    for i, place in enumerate(places):
        left = place - places[i - 1] if i else last
        right = places[i + 1] - place if i < len(places) - 1 else first
        found.append(2.0 * count[place] / (left + right))
    return min(found)


def _formula(v, ctx):
    width, length, t, depth = v["cover_width"], v["panel_length"], v["thickness"], v["depth"]
    developed = check_profile(v, CALC_ID)
    xe = positions(v["end_fasteners"], width, CALC_ID, "end_fasteners")
    xp = positions(v["interior_fasteners"], width, CALC_ID, "interior_fasteners") if v["interior_fasteners"] else xe
    n_p, n_s = v["spans"] - 1.0, v["sidelap_connections"]
    span = length / v["spans"]
    if span > 1520.0 and n_s < math.ceil(span / 914.0 * 0.999 - 1.0) * v["spans"]:
        ctx.warn("sidelap_spacing", "With spans above 1.52 m, side lap connections may be at most 914 mm apart.")
    p_f, p_s = v["support_strength"], v["sidelap_strength"]
    lap = sum(1 for x in xe if x > width / 2.0 * 0.98)
    corner = max(1.0 - depth * span / 1e3 / (369.0 * math.sqrt(t)), 0.7)
    beta = n_s * p_s / p_f + 2.0 * n_p * group_factor(xp, width) + 4.0 * group_factor(xe, width)
    per_width = (len(xe) - lap) / width
    strengths = {
        "panel_strength": (2.0 * lap * (corner - 1.0) + beta) * p_f / length,
        "corner_strength": per_width * beta / math.hypot(length * per_width, beta) * p_f,
        "end_strength": end_flute_factor(xe, width) * p_f,
    }
    if v["edge_connections"] is not None:
        p_e = p_f if v["edge_strength"] is None else v["edge_strength"]
        ends = 2.0 * distribution(xe, width) + n_p * distribution(xp, width)
        strengths["edge_strength_line"] = (ends * p_f + v["edge_connections"] * p_e) / length
    else:
        ctx.warn(
            "edge_not_checked", "The edge line to the wall or frame is not checked, as edge_connections is not given."
        )
    buckling = {
        "buckling_strength": 7890.0
        / (1879.0 * (span / 1e3) ** 2)
        * (v["second_moment"] ** 3 * t**3 * v["pitch"] / developed) ** 0.25
        / 1e3
    }
    if v["bearing_length"] is not None:
        for name in ("yield_strength", "bend_radius"):
            if v[name] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: {name} is needed for the web at the end support. No result is returned.",
                    hint=f"Enter {name}, or leave out bearing_length.",
                )
        flat = max(v["web_flat"] - 2.0 * v["bend_radius"], 0.0)
        sine = min(depth / v["web_flat"], 1.0)
        web = 4.36 * t**2 * v["yield_strength"] * sine * (1.0 - 0.04 * math.sqrt(v["bend_radius"] / t))
        web *= (1.0 + 0.25 * math.sqrt(v["bearing_length"] / t)) * (1.0 - 0.025 * math.sqrt(flat / t))
        buckling["web_strength"] = web * (v["pitch"] - v["bottom_flat"] / 2.0) / depth / v["pitch"] / 1e3
    else:
        ctx.warn(
            "web_not_checked", "Buckling of the web at the end support is not checked, as bearing_length is missing."
        )
    basis = v["design_basis"]
    factors = CONNECTION[(v["load_type"], v["connection_type"])]
    use = {name: _available(value, basis, factors) for name, value in strengths.items()}
    use |= {name: _available(value, basis, STABILITY) for name, value in buckling.items()}
    available = min(use.values())
    out = {name: value * 1e3 for name, value in (strengths | buckling).items()}
    out |= {"available_strength": available * 1e3, "utilisation": v["shear"] / (available * 1e3)}
    out |= {"corner_reduction": corner, "connection_factor": beta}
    if out["utilisation"] > 1.0 and not math.isclose(out["utilisation"], 1.0, rel_tol=1e-9):
        ctx.warn(
            "strength_exceeded", f"The utilisation is {out['utilisation']:.2f}. The diaphragm is not strong enough."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel deck diaphragm: shear strength (AISI S310)",
        version="1.0.0",
        summary=(
            "Shear strength per length of a roof, floor or wall diaphragm of bare fluted steel deck, from its support "
            "fasteners, side lap connections, panel buckling and web buckling at the ends."
        ),
        keywords=(
            "steel deck diaphragm shear strength",
            "roof deck diaphragm 36/4 pattern",
            "AISI S310 diaphragm design",
            "SDI diaphragm Sni Snc Sne",
            "sidelap screws deck shear",
            "metal roof deck diaphragm capacity",
            "压型钢板 横隔板 抗剪承载力",
            "屋面板 蒙皮 抗剪 AISI S310",
            "钢屋面 隔板作用 紧固件",
        ),
        inputs=(
            basis_param(),
            Param(
                "load_type",
                "Combinations with wind, or seismic and all others.",
                kind="choice",
                choices=("wind", "other"),
            ),
            Param(
                "connection_type",
                "Weld if any connection is a weld. Screw also for power-actuated fasteners, whose own factors may be lower.",
                kind="choice",
                choices=("weld", "screw"),
            ),
            *panel_params(),
            Param(
                "second_moment",
                "Second moment of area of the full deck per width.",
                unit="mm^4/mm",
                symbol="I_xg",
                **_POS,
            ),
            Param(
                "support_strength", "Nominal shear strength of one support fastener.", unit="kN", symbol="P_nf", **_POS
            ),
            Param(
                "sidelap_strength",
                "Nominal shear strength of one side lap connection.",
                unit="kN",
                symbol="P_ns",
                hard_min=0.0,
            ),
            Param(
                "edge_connections",
                "Number of edge fasteners along the panel length to the wall or frame, between the cross supports.",
                symbol="n_e",
                required=False,
                whole=True,
                hard_min=0.0,
            ),
            Param(
                "edge_strength",
                "Nominal shear strength of one edge fastener. That of the support fastener if left out.",
                unit="kN",
                symbol="P_nfs",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "bearing_length",
                "Bearing length at the end support, to check the web there.",
                unit="mm",
                symbol="N_ext",
                required=False,
                hard_min=19.0,
            ),
            Param(
                "yield_strength",
                "Yield strength of the deck.",
                unit="MPa",
                symbol="F_y",
                required=False,
                hard_min=228.0,
                hard_max=552.0,
            ),
            Param(
                "bend_radius", "Inside bend radius of the deck.", unit="mm", symbol="R", required=False, hard_min=0.0
            ),
            Param(
                "shear",
                "Required shear per length.",
                unit="kN/m",
                symbol="v",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available shear strength per length.", "kN/m", "S_a"),
            Output("utilisation", "Shear over the available strength.", "1", "U"),
            Output("panel_strength", "Nominal strength from all connections of a panel.", "kN/m", "S_ni"),
            Output("corner_strength", "Nominal strength from the corner fastener.", "kN/m", "S_nc"),
            Output("edge_strength_line", "Nominal strength at the edge line.", "kN/m", "S_ne"),
            Output("end_strength", "Nominal strength at the panel end.", "kN/m", "S_np"),
            Output("buckling_strength", "Nominal strength for buckling of the panel.", "kN/m", "S_no"),
            Output("web_strength", "Nominal strength for the web at the end support.", "kN/m", "S_nl"),
            Output("corner_reduction", "Reduction of the corner fastener.", "1", "λ", intermediate=True),
            Output("connection_factor", "Contribution of the connections.", "1", "β", intermediate=True),
        ),
        formulas=(
            "S_ni = [2·A·(λ − 1) + β]·P_nf/L",
            "λ = 1 − D_d·L_v/(369·√t) ≥ 0.7, L_v in m, D_d and t in mm",
            "β = n_s·P_ns/P_nf + 2·n_p·Σx_p²/w² + 4·Σx_e²/w²",
            "S_nc = N·β·P_nf/√(L²·N² + β²)",
            "S_ne = [(2·Σ|x_e|/w + n_p·Σ|x_p|/w)·P_nf + n_e·P_nfs]/L",
            "S_np = min(n_d/w_t)·P_nf",
            "S_no = 4.20·(I_xg³·t³·d/s)^0.25/L_v², kN/m, L_v in m, others in mm",
            "S_nl = P_nw·(d − b_f/2)/(D_d·d)",
            "P_nw = 4.36·t²·F_y·sin θ·(1 − 0.04·√(R/t))·(1 + 0.25·√(N_ext/t))·(1 − 0.025·√(h/t))",
            "S_a = min(φ·S) or min(S/Ω)",
        ),
        assumptions=(
            "Factors for connections with wind: welds φ = 0.75, 0.60 (LSD), Ω = 2.15, screws 0.80, 0.75, 2.00. For other "
            "loads: welds 0.55, 0.40, 3.00, screws 0.70, 0.55, 2.30. For buckling: 0.80, 0.75, 2.00.",
            "x is the distance of a fastener from the panel centre line. A is the number of fasteners in the lap flute, "
            "each of which holds both panels. N counts them once.",
            "Edge panels have the same width and pattern as the others. The flat of the web is w_w − 2·R.",
        ),
        limitations=(
            "Bare deck without holes, without insulation under it, not cellular. Yield strength of 230 to 550 MPa, tensile "
            "strength of 310 to 565 MPa.",
            "With uplift, lower the strength of the support fasteners first.",
            "Chords, collectors and the walls or frames are separate checks.",
        ),
        sources=(s310("B1.1, table B1.1-1, D, D1, D2"),),
        related=("mechanical/G-7132", "mechanical/G-7121", "mechanical/G-7120", "mechanical/G-7127"),
        formula=_formula,
    )
)
