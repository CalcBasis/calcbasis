"""Pieces that the calculations of prestressed concrete to GB/T 50010 share."""

from __future__ import annotations

from calcbasis import CalcError, Param

from ..foundations._gb import _LIBRARY, _MOHURD, _read
from ._beam import CONCRETE, SCOPE, compressed, cube, gb50010, need_together, statics, stress_block

__all__ = [
    "BAR_KIND",
    "CONCRETE",
    "CONTROL",
    "DESIGN_STRENGTH",
    "DUCT",
    "METHOD",
    "MODULUS",
    "SCOPE",
    "bending",
    "duct_friction",
    "gb50010",
    "gb50666",
    "interpolate",
    "jgj369",
    "jgj92",
    "limit_depth_prestress",
    "need_together",
    "release_strength",
    "signed",
    "statics",
]

gb50666 = _read(
    "GB 50666-2011, Code for construction of concrete structures",
    _MOHURD,
    2011,
    _LIBRARY + "23c7c06e89.html",
)
jgj369 = _read(
    "JGJ 369-2016, Code for design of prestressed concrete structures",
    _MOHURD,
    2016,
    _LIBRARY + "06268c0497.html",
)
jgj92 = _read(
    "JGJ 92-2016, Technical specification for concrete structures prestressed with unbonded tendons",
    _MOHURD,
    2016,
    _LIBRARY + "3c19ccf862.html",
)
# cube strength, characteristic strength in compression and in tension (Tables 4.1.3-1 and 4.1.3-2), MPa
_CHARACTERISTIC = (
    (20.0, 13.4, 1.54),
    (25.0, 16.7, 1.78),
    (30.0, 20.1, 2.01),
    (35.0, 23.4, 2.20),
    (40.0, 26.8, 2.39),
    (45.0, 29.6, 2.51),
    (50.0, 32.4, 2.64),
    (55.0, 35.5, 2.74),
    (60.0, 38.5, 2.85),
    (65.0, 41.5, 2.93),
    (70.0, 44.5, 2.99),
    (75.0, 47.4, 3.05),
    (80.0, 50.2, 3.11),
)
# wobble per metre, friction of strands and wires, friction of threaded bars (Table 10.2.4)
_DUCTS = {
    "metal_sheath": (0.0015, 0.25, 0.50),
    "plastic_sheath": (0.0015, 0.15, None),
    "steel_tube": (0.0010, 0.30, None),
    "pulled_core": (0.0014, 0.55, 0.60),
    "unbonded": (0.0040, 0.09, None),
}
METHOD = Param(
    "method",
    "pretensioned: the tendons are stressed before the concrete is cast. post_tensioned: they are stressed in ducts of the hard concrete.",
    kind="choice",
    choices=("pretensioned", "post_tensioned"),
)
CONTROL = Param(
    "control_stress",
    "Stress of the tendon at the jack, σ_con (mechanical/R-7001).",
    unit="MPa",
    symbol="σ_con",
    hard_min=0.0,
    hard_min_exclusive=True,
)
MODULUS = Param(
    "tendon_modulus",
    "Elastic modulus of the tendon. 195000 MPa for strands, 205000 MPa for wires, 200000 MPa for threaded bars.",
    unit="MPa",
    symbol="E_p",
    default=195000.0,
    default_reason="strands, Table 4.2.5",
    hard_min=0.0,
    hard_min_exclusive=True,
)
DESIGN_STRENGTH = Param(
    "design_strength",
    "Design strength of the tendon. 1320 MPa for strands and wires of 1860 MPa (Table 4.2.3-2).",
    unit="MPa",
    symbol="f_py",
    hard_min=0.0,
    hard_min_exclusive=True,
)
BAR_KIND = Param(
    "tendon",
    "strand: strands or bundles of wires. threaded_bar: threaded bars, only in metal sheaths or pulled cores.",
    kind="choice",
    choices=("strand", "threaded_bar"),
    default="strand",
    default_reason="the usual tendon",
)
DUCT = (
    Param(
        "duct",
        "metal_sheath: corrugated metal sheath. plastic_sheath: corrugated plastic sheath. steel_tube: steel tube left in the concrete. pulled_core: hole left by a core that is pulled out. unbonded: greased strand in its own cover.",
        kind="choice",
        choices=tuple(_DUCTS),
        default="metal_sheath",
        default_reason="the usual duct",
    ),
    BAR_KIND,
    Param(
        "wobble",
        "Friction factor for the wobble of one metre of duct, if you measured it. Left out: Table 10.2.4.",
        unit="1/m",
        symbol="κ",
        required=False,
        hard_min=0.0,
    ),
    Param(
        "friction",
        "Friction factor between tendon and duct, if you measured it. Left out: Table 10.2.4.",
        unit="1",
        symbol="μ",
        required=False,
        hard_min=0.0,
    ),
)


def duct_friction(v: dict, calc_id: str) -> tuple[float, float]:
    """Wobble factor in 1/m and friction factor, measured or from Table 10.2.4."""
    wobble, strand, bar = _DUCTS[v["duct"]]
    table = strand if v["tendon"] == "strand" else bar
    friction = v["friction"] if v["friction"] is not None else table
    if friction is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: Table 10.2.4 has no friction factor for threaded bars in this duct.",
            hint="Enter friction from a test, or choose metal_sheath or pulled_core.",
        )
    return (v["wobble"] if v["wobble"] is not None else wobble), friction


def interpolate(points, x: float) -> float:
    """Straight lines between points (x, y); the end values outside."""
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def release_strength(cube: float, calc_id: str) -> tuple[float, float]:
    """Characteristic strengths f'_ck and f'_tk for a cube strength at release, by straight lines between the grades."""
    if not 20.0 * (1.0 - 1e-9) <= cube <= 80.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the cube strength must lie between 20 and 80 MPa.",
            hint="The tables of the standard run from C20 to C80.",
        )
    return (
        interpolate([(a, b) for a, b, _ in _CHARACTERISTIC], cube),
        interpolate([(a, c) for a, _, c in _CHARACTERISTIC], cube),
    )


def signed(name: str, text: str, unit: str, symbol: str, default: float | None = None, reason: str = "") -> Param:
    """Input that may be negative."""
    if default is None:
        return Param(name, text, unit=unit, symbol=symbol)
    return Param(name, text, unit=unit, symbol=symbol, default=default, default_reason=reason)


def limit_depth_prestress(grade: str, strength: float, zero_stress: float, modulus: float) -> float:
    """ξ_b of equation 6.2.7-3 for tendons."""
    crush = 0.0033 - max(cube(grade) - 50.0, 0.0) * 1e-5
    return stress_block(grade)[1] / (1.0 + 0.002 / crush + (strength - zero_stress) / (modulus * crush))


def bending(calc_id, ctx, grade, height, flange, bars, tendons, top_bars, top_tendons, limit) -> dict:
    """Bending strength of 6.2.10, 6.2.11 and 6.2.14.

    Steel comes as (force in N, distance to the nearer edge in mm). The force of top bars is a push. The force of
    top tendons is (σ'_p0 - f'_py)·A'_p, a pull if positive. flange: web width, flange width and thickness.
    """
    b, wide, thick = flange
    stress = stress_block(grade)[0] * CONCRETE[grade][0]
    pull = bars[0] + tendons[0]
    if pull <= 0.0:
        raise CalcError(
            "missing_input", f"{calc_id}: the section has no steel in tension.", hint="Enter bar_area or tendon_area."
        )
    edge = (bars[0] * bars[1] + tendons[0] * tendons[1]) / pull
    depth = height - edge
    if depth <= thick or max(bars[1], tendons[1], top_bars[1], top_tendons[1]) >= height:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the steel lies outside the section or in the flange.",
            hint="Check height and the distances of the steel.",
        )
    push = pull - top_bars[0] + top_tendons[0]
    area = push / stress
    x = area / wide if area <= wide * thick else thick + (area - wide * thick) / b
    if x > height:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the concrete cannot balance the steel.",
            hint="Use less steel or a larger section.",
        )
    if top_tendons[0] < 0.0:
        whole = top_bars[0] - top_tendons[0]
        near = (top_bars[0] * top_bars[1] - top_tendons[0] * top_tendons[1]) / whole
    else:
        near = top_bars[1]
    result = {"effective_depth": depth, "pressed_depth": x, "relative_depth": x / depth, "limit_ratio": limit}
    if top_bars[0] > 0.0 and x < 2.0 * near:
        moment = (
            tendons[0] * (height - tendons[1] - top_bars[1])
            + bars[0] * (height - bars[1] - top_bars[1])
            + top_tendons[0] * (top_tendons[1] - top_bars[1])
        )
        ctx.warn("top_bars_not_at_yield", "The pressed zone is too thin for the top bars, so equation 6.2.14 is used.")
    else:
        used = min(x, limit * depth)
        if x > limit * depth * (1.0 + 1e-9):
            ctx.warn(
                "too_much_steel",
                "The pressed zone is above its limit, so the section would fail without warning. The strength is taken at the limit. Use less steel, a larger section or top bars.",
            )
        if used <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{calc_id}: the top steel alone balances the bottom steel.",
                hint="Leave out a part of the top bars.",
            )
        zone, first = compressed(used, b, wide, thick)
        moment = (
            stress * (zone * depth - first)
            + top_bars[0] * (depth - top_bars[1])
            - top_tendons[0] * (depth - top_tendons[1])
        )
    result["moment_strength"] = moment / 1e6
    return result
