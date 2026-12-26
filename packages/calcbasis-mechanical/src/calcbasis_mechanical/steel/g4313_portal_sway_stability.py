"""mechanical/G-4313 — sway and elastic critical load factor of a single-span portal frame by hand methods."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4313"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

DERIVED = Source(
    title="Antisymmetric sway of a symmetric single-span portal frame: slope deflection and column stability",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="In sway the apex has no moment, so each rafter of slope length s holds the eaves with k = 3·E·I_r/s. Column on "
    "a pin: φ·tan φ = k·h/(E·I_c). Column fixed at the base: tan φ = −φ·E·I_c/(k·h). Then α_cr = φ²·E·I_c/(h²·N) with N "
    "the force in one column. Compared with a finite element frame with geometric stiffness in the test cases.",
)
EN = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures — Part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="5.2.1(3), (4)B, expression (5.2); 5.2.2(5)B, (6)B, expression (5.4)",
    note="Estimate α_cr = (H/V)·(h/δ), limit of 10 for elastic first-order analysis, and the sway factor 1/(1 − 1/α_cr) "
    "from α_cr of 3 on. Text not reproduced.",
)


def eaves_stiffness(e, inertia, slope_length):
    return 3.0 * e * inertia / slope_length


def buckling_angle(base, ratio):
    """φ = h·√(N/EI) at buckling for ratio = k·h/(E·I_c)."""
    lo, hi = (0.0, math.pi / 2.0) if base == "pinned" else (math.pi / 2.0, math.pi)
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if base == "pinned":
            low = mid * math.sin(mid) < ratio * math.cos(mid)
        else:  # ratio·sin φ + φ·cos φ falls through zero
            low = ratio * math.sin(mid) + mid * math.cos(mid) > 0.0
        lo, hi = (mid, hi) if low else (lo, mid)
    return (lo + hi) / 2.0


def _formula(v, ctx):
    span, h, rise, e = v["span"], v["column_height"], v["rafter_rise"], v["elastic_modulus"]
    s = math.hypot(span / 2.0, rise)
    ei = e * v["column_inertia"]
    k = eaves_stiffness(e, v["rafter_inertia"], s)
    ratio = k * h / ei
    # sway for a unit force at the eaves (N), half on each column
    if v["base"] == "pinned":
        flex = h**3 / (6.0 * ei) + h**2 / (2.0 * k)
    else:
        turn = 6.0 / (ratio + 4.0)  # eaves rotation over the sway angle
        flex = h**3 / (2.0 * ei * (12.0 - 6.0 * turn))
    total = v["vertical_load"] * 1e3
    phi = buckling_angle(v["base"], ratio)
    alpha = 2.0 * phi**2 * ei / (h**2 * total)
    out = {
        "critical_load_factor": alpha,
        "simple_critical_factor": h / (flex * total),
        "sway_stiffness": 1.0 / flex,
        "buckling_length_factor": math.pi / phi,
        "rafter_stiffness_ratio": ratio,
        "rafter_length": s,
        "buckling_angle": phi,
    }
    if alpha <= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the critical load factor is {alpha:.2f}; the frame buckles under this load. No result is returned.",
            hint="Use heavier columns or rafters, or brace the frame.",
        )
    if alpha < 3.0:
        ctx.warn("very_flexible", "α_cr is below 3: use a second-order analysis, not the sway factor.")
    else:
        out["sway_factor"] = 1.0 / (1.0 - 1.0 / alpha)
        if alpha < 10.0:
            ctx.warn("second_order", "α_cr is below 10: second-order effects of sway count in elastic analysis.")
    if v["horizontal_force"] is not None:
        sway = v["horizontal_force"] * 1e3 * flex
        mean, spread = eaves_moment(v, sway, k, ei, h), spread_moment(v, s)
        out |= {
            "sway": sway,
            "sway_ratio": h / sway,
            "eaves_moment": (mean + spread) / 1e6,
            "far_eaves_moment": abs(mean - spread) / 1e6,
        }
    if rise > span / 4.0 * (1.0 + 1e-9):
        ctx.warn(
            "steep_rafter", "The roof is steeper than 1:2, outside the range of the simple formula in EN 1993-1-1."
        )
    return out


def eaves_moment(v, sway, k, ei, h):
    """First-order moment at both eaves with half of the horizontal force at each, in N·mm."""
    if v["base"] == "pinned":
        return v["horizontal_force"] * 1e3 * h / 2.0
    return k * 6.0 / (k * h / ei + 4.0) * sway / h


def spread_moment(v, s):
    """Eaves moment, in N·mm, of half the horizontal force pushing each eaves inward: a force at one eaves is the sway
    case plus this symmetric case, in which the apex of a pitched frame rises."""
    h, rise = v["column_height"], v["rafter_rise"]
    if rise == 0.0:
        return 0.0
    column, rafter = 2.0 * v["elastic_modulus"] * v["column_inertia"] / h, 2.0 * v["elastic_modulus"] * v["rafter_inertia"] / s  # fmt: skip
    # slope deflection for 1 mm of inward movement: chord rotations −1/h of the column and 1/f of the rafter
    a, b = 1.0 / h, 1.0 / rise
    if v["base"] == "pinned":
        turn = (3.0 * rafter * b - 1.5 * column * a) / (1.5 * column + 2.0 * rafter)
        top, foot = 1.5 * column * (turn + a), 0.0
    else:
        turn = 1.5 * (rafter * b - column * a) / (column + rafter)
        top, foot = column * (2.0 * turn + 3.0 * a), column * (turn + 3.0 * a)
    ends = rafter * (3.0 * turn - 6.0 * b)  # sum of the end moments of the rafter
    force = (top + foot) * a - ends * b
    return abs(top) / force * v["horizontal_force"] * 1e3 / 2.0


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Portal frame sway and critical load factor by hand",
        version="1.1.0",
        summary=(
            "Sway under a horizontal force at the eaves, elastic critical load factor and column buckling length of a "
            "single-span portal frame, flat or pitched, with pinned or fixed bases."
        ),
        keywords=(
            "portal frame sway",
            "portal frame critical load factor",
            "alpha cr portal frame",
            "portal frame buckling length",
            "pitched roof frame deflection",
            "门式刚架 侧移",
            "门式刚架 临界荷载系数",
            "刚架柱 计算长度",
        ),
        inputs=(
            Param("base", "Column bases.", kind="choice", choices=("pinned", "fixed")),
            _mm("span", "Span between the columns.", "L", **_POS),
            _mm("column_height", "Height of the columns to the eaves.", "h", **_POS),
            _mm(
                "rafter_rise",
                "Rise of the apex above the eaves.",
                "f",
                default=0.0,
                default_reason="Flat beam.",
                hard_min=0.0,
            ),
            Param("column_inertia", "Second moment of area of a column.", unit="mm^4", symbol="I_c", **_POS),
            Param("rafter_inertia", "Second moment of area of the rafter.", unit="mm^4", symbol="I_r", **_POS),
            Param(
                "vertical_load", "Whole vertical load on the frame, half on each column.", unit="kN", symbol="V", **_POS
            ),
            Param(
                "horizontal_force",
                "Whole horizontal force, acting at one eaves.",
                unit="kN",
                symbol="H",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="Steel, EN 1993-1-1 3.2.6.",
                **_POS,
            ),
        ),
        outputs=(
            Output("critical_load_factor", "Elastic critical load factor of sway.", "1", "α_cr"),
            Output("sway_factor", "Factor on sway moments, from α_cr of 3 on.", "1", "k_s"),
            Output("buckling_length_factor", "Buckling length of a column over its height, in the frame.", "1", "K"),
            Output("sway", "Sway, the mean of the two eaves.", "mm", "δ"),
            Output("sway_ratio", "Column height over the sway.", "1", "h/δ"),
            Output(
                "eaves_moment", "Moment at the eaves where the horizontal force acts, the larger one.", "kN*m", "M_e"
            ),
            Output("far_eaves_moment", "Moment at the other eaves.", "kN*m", "M_e2"),
            Output(
                "simple_critical_factor", "Estimate from the sway by EN 1993-1-1 (5.2), for comparison.", "1", "α_s"
            ),
            Output("sway_stiffness", "Horizontal force for a sway of 1 mm.", "N/mm", "S", intermediate=True),
            Output(
                "rafter_stiffness_ratio",
                "Stiffness of the rafter against that of the column.",
                "1",
                "ρ",
                intermediate=True,
            ),
            Output("rafter_length", "Length of the rafter from eaves to apex.", "mm", "s", intermediate=True),
            Output("buckling_angle", "Root of the stability equation.", "1", "φ", intermediate=True),
        ),
        formulas=(
            "s = √((L/2)² + f²);  ρ = 3·I_r·h/(I_c·s)",
            "φ·tan φ = ρ (pinned);  tan φ = −φ/ρ (fixed)",
            "α_cr = 2·φ²·E·I_c/(h²·V)",
            "δ = H·h³/(6·E·I_c)·(1 + 3/ρ) (pinned)",
            "δ = H·h³/(24·E·I_c)·(ρ + 4)/(ρ + 1) (fixed)",
            "α_s = H·h/(V·δ)",
            "M_e = M_a + M_s, M_e2 = |M_a − M_s|, M_a from H/2 at each eaves, M_s from H/2 inward at each eaves (0 for f = 0)",
        ),
        assumptions=(
            "Symmetric frame with rigid eaves joints, uniform columns and a uniform rafter, linear elastic.",
            "The vertical load goes into the columns equally. Axial strain and shear strain are left out.",
        ),
        limitations=(
            "The axial force in the rafter is not counted. In a pitched frame with a low roof and a long span it lowers α_cr; "
            "use mechanical/G-4314 there.",
            "Haunches, tapered members, semi-rigid bases and several spans are not covered.",
            "Snap-through of the rafter is not checked.",
        ),
        sources=(DERIVED, EN),
        related=("mechanical/G-4305", "mechanical/G-4306", "mechanical/G-4314", "mechanical/G-9101"),
        formula=_formula,
    )
)
