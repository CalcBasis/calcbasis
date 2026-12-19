"""mechanical/G-5209 — unstiffened beam web at an end support, AISC 360 sections J10.2 and J10.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import BASIS, available
from .g5203_aisc_web_local_crippling import E_PARAM, crippling

CALC_ID = "mechanical/G-5209"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter J, sections J10.2 (web local "
    "yielding) and J10.3 (web local crippling)",
    publisher="AISC",
    license_status="method_cited",
    section="J10.2, equation J10-3; J10.3, equations J10-5a and J10-5b",
    note="Beam end reaction, force within d of the member end: R_n = F_yw·t_w·(2.5k + l_b), with l_b not less "
    "than k for end beam reactions; φ = 1.00, Ω = 1.50. Force within d/2 of the end: R_n = 0.40·t_w²·[1 + "
    "3(l_b/d)(t_w/t_f)^1.5]·√(E·F_yw·t_f/t_w)·Q_f for l_b/d ≤ 0.2, and the bracket [1 + (4l_b/d − 0.2)"
    "(t_w/t_f)^1.5] for l_b/d > 0.2; φ = 0.75, Ω = 2.00; Q_f = 1.0 for wide-flange sections. Where the "
    "required strength exceeds the available strength, stiffeners or a doubler are required. Method cited; "
    "text not reproduced. Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on "
    "2026-12-19; the 2022 edition was not read.",
)

YIELD = (1.00, 1.50)
CRIPPLE = (0.75, 2.00)


def needed_nominal(required: float, basis: str, phi: float, omega: float) -> float:
    """R_n that makes the available strength equal the required strength."""
    return required / phi if basis == "LRFD" else required * omega


def yield_bearing_length(rn: float, fyw: float, tw: float, k: float) -> float:
    """Smallest l_b (mm) with F_yw·t_w·(2.5k + l_b) ≥ R_n (rn in N); 0 when k alone suffices."""
    return max(rn / (fyw * tw) - 2.5 * k, 0.0)


def cripple_bearing_length(rn: float, tw: float, tf: float, d: float, fyw: float, e: float) -> float:
    """Smallest l_b (mm) for the 0.40 crippling expression to reach R_n (rn in N)."""
    base = 0.40 * tw**2 * math.sqrt(e * fyw * tf / tw)
    thin = (tw / tf) ** 1.5
    need = rn / base - 1.0
    if need <= 0.0:
        return 0.0
    lb = need * d / (3.0 * thin)
    if lb <= 0.2 * d:
        return lb
    return (need / thin + 0.2) * d / 4.0


def _formula(v, ctx):
    tw, tf, d, k = v["web_thickness"], v["flange_thickness"], v["depth"], v["k_distance"]
    fyw, e, basis = v["web_yield_strength"], v["elastic_modulus"], v["design_basis"]
    if k <= tf or k >= d / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: k = {k:g} mm must lie between t_f = {tf:g} mm and d/2 = {d / 2:g} mm. No result is returned.",
            hint="k is the flange thickness plus the fillet (or weld leg), from the section table.",
        )
    lb = v["bearing_length"]
    lb_yield = lb
    if lb < k:
        ctx.warn("bearing_length_raised", "For an end reaction l_b is not taken less than k in J10.2: k is used.")
        lb_yield = k
    yield_n = fyw * tw * (2.5 * k + lb_yield) / 1000.0
    cripple_n, _, bracket = crippling(tw, tf, d, lb, fyw, e, 0.0)
    cripple_n /= 1000.0
    out = {
        "yielding_strength": available(yield_n, basis, *YIELD),
        "crippling_strength": available(cripple_n, basis, *CRIPPLE),
        "yielding_nominal": yield_n,
        "crippling_nominal": cripple_n,
        "bearing_ratio": lb / d,
        "crippling_term": bracket,
    }
    out["available_strength"] = min(out["yielding_strength"], out["crippling_strength"])
    rr = v["required_reaction"]
    if rr is not None:
        out["utilization"] = rr / out["available_strength"]
        ly = yield_bearing_length(needed_nominal(rr, basis, *YIELD) * 1000.0, fyw, tw, k)
        lc = cripple_bearing_length(needed_nominal(rr, basis, *CRIPPLE) * 1000.0, tw, tf, d, fyw, e)
        out["yielding_bearing_length"] = ly
        out["crippling_bearing_length"] = lc
        out["required_bearing_length"] = max(ly, lc)
        if out["utilization"] > 1.0 + 1e-12:
            ctx.warn(
                "strength_exceeded",
                f"The reaction is {out['utilization']:.2f} times the available strength: lengthen the bearing to "
                f"{out['required_bearing_length']:.0f} mm or add bearing stiffeners.",
            )
    return out


def _p(name, description, symbol, **k):
    return Param(name, description, unit="mm", symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Beam web at an end support without stiffeners: yielding and crippling (AISC 360 J10.2, J10.3)",
        version="1.0.0",
        summary=(
            "Checks the web of a beam that sits on a support or bearing plate at its end, without bearing "
            "stiffeners, by AISC 360 J10.2 (web local yielding, 2.5k + l_b) and J10.3 (web local crippling with "
            "the 0.40 factor for a force within d/2 of the end). Returns the governing available reaction and, "
            "for a given reaction, the shortest bearing length that works."
        ),
        keywords=(
            "AISC 360 J10",
            "beam bearing on support",
            "end reaction",
            "unstiffened beam end",
            "bearing length required",
            "web local yielding",
            "web crippling",
            "beam seat bearing",
            "美标",
            "梁端支座",
            "梁搁置",
            "支承长度",
            "腹板局部屈服",
            "腹板局部压屈",
            "不设加劲肋",
        ),
        inputs=(
            _p("web_thickness", "Thickness of the web.", "t_w"),
            _p("flange_thickness", "Thickness of the bottom flange.", "t_f"),
            _p("depth", "Full depth of the beam.", "d"),
            _p("k_distance", "Outer face of the flange to the web toe of the fillet (k from the section table).", "k"),
            _p("bearing_length", "Length of bearing along the beam (support or bearing plate).", "l_b"),
            Param(
                "web_yield_strength",
                "Specified minimum yield stress of the web.",
                unit="MPa",
                symbol="F_yw",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            E_PARAM,
            BASIS,
            Param(
                "required_reaction",
                "End reaction on the same basis (LRFD or ASD). Optional.",
                unit="kN",
                symbol="R_r",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("available_strength", "Lesser of the two available strengths.", "kN", "R_c"),
            Output("yielding_strength", "Available web local yielding strength.", "kN"),
            Output("crippling_strength", "Available web local crippling strength.", "kN"),
            Output("utilization", "R_r/R_c, when the reaction is given.", "1"),
            Output("required_bearing_length", "Shortest l_b that satisfies both checks, when R_r is given.", "mm"),
            Output("yielding_bearing_length", "Shortest l_b for web local yielding.", "mm", intermediate=True),
            Output("crippling_bearing_length", "Shortest l_b for web local crippling.", "mm", intermediate=True),
            Output("yielding_nominal", "Nominal yielding strength.", "kN", intermediate=True),
            Output("crippling_nominal", "Nominal crippling strength.", "kN", intermediate=True),
            Output("bearing_ratio", "l_b/d.", "1", intermediate=True),
            Output("crippling_term", "Bracket term of J10-5a or J10-5b.", "1", intermediate=True),
        ),
        formulas=(
            "R_n,y = F_yw·t_w·(2.5k + l_b),   l_b ≥ k;   φ = 1.00, Ω = 1.50",
            "l_b/d ≤ 0.2: R_n,c = 0.40·t_w²·[1 + 3(l_b/d)(t_w/t_f)^1.5]·√(E·F_yw·t_f/t_w)",
            "l_b/d > 0.2: R_n,c = 0.40·t_w²·[1 + (4l_b/d − 0.2)(t_w/t_f)^1.5]·√(E·F_yw·t_f/t_w)",
            "R_c = min(φ_y·R_n,y, φ_c·R_n,c);   φ_c = 0.75, Ω_c = 2.00",
        ),
        assumptions=(
            "The reaction acts within d/2 of the beam end, through the bottom flange of a wide-flange section "
            "(Q_f = 1.0).",
            "The required bearing length is found by solving each expression for l_b.",
        ),
        limitations=(
            "Bearing on the support material, the bearing plate itself and web sidesway buckling (G-5204) are not "
            "checked; bearing stiffeners are not designed.",
            "The EN 1993-1-5 check of the same detail is G-5206 (load type c).",
            "This follows the 2016 edition; AISC 360-22 was not read, so check the edition your project uses.",
        ),
        sources=(AISC_J10,),
        related=("mechanical/G-5202", "mechanical/G-5203", "mechanical/G-5206", "mechanical/G-6314"),
        formula=_formula,
    )
)
