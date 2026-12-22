"""mechanical/M-1502 — torsion of solid bars that are not round."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-1502"
SAINT_VENANT = Source(
    title="Torsion of prismatic bars (Saint-Venant)",
    license_status="own_derivation",
    note="Solution of Poisson's equation for the stress function: Fourier series for the rectangle, closed form for the "
    "ellipse and the equilateral triangle. The two constants of the hexagon, 0.115051 and 0.18767, were calculated for this "
    "page with a conformal map of the circle and checked with a second method.",
)
HEX_CONSTANT, HEX_MODULUS = 0.115051, 0.18767


def rectangle(long: float, short: float) -> tuple[float, float, float]:
    """(torsion constant, torsion modulus, stress at the short side over that at the long side)."""
    ratio = math.pi * long / (2.0 * short)
    series = edge = 0.0
    for n in range(1, 400, 2):
        x = n * ratio

        series += math.tanh(x) / n**5
        edge += 0.0 if x > 700.0 else 1.0 / (n * n * math.cosh(x))
    # Σ ±tanh(x)/n² converges slowly; Σ ±1/n² is Catalan's constant and the rest falls quickly.
    side = 0.9159655941772190
    for k, n in enumerate(range(1, 400, 2)):
        side -= (-1) ** k * (1.0 - math.tanh(n * ratio)) / (n * n)
    constant = long * short**3 * (1.0 / 3.0 - 64.0 / math.pi**5 * short / long * series)
    largest = short * (1.0 - 8.0 / math.pi**2 * edge)
    return constant, constant / largest, short * 8.0 / math.pi**2 * side / largest


def _formula(v, ctx):
    shape, torque = v["shape"], v["torque"] * 1e3
    side = None
    if shape in ("rectangle", "ellipse"):
        need(CALC_ID, v, f"a bar with the shape {shape}", "width", "height")
        long, short = max(v["width"], v["height"]), min(v["width"], v["height"])
        if shape == "rectangle":
            if long / short > 1000.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the rectangle is more than 1000 times as long as thick.",
                    hint="Use the formula of a thin strip, J = b·t³/3.",
                )
            area = long * short
            constant, modulus, side = rectangle(long, short)
        else:
            area = math.pi / 4.0 * long * short
            constant = math.pi * long**3 * short**3 / (16.0 * (long**2 + short**2))
            modulus = math.pi * long * short**2 / 16.0
            side = short / long
    else:
        need(CALC_ID, v, f"a bar with the shape {shape}", "width")
        a = v["width"]
        if shape == "triangle":
            area, constant, modulus = math.sqrt(3.0) / 4.0 * a**2, math.sqrt(3.0) / 80.0 * a**4, a**3 / 20.0
        else:
            area, constant, modulus = math.sqrt(3.0) / 2.0 * a**2, HEX_CONSTANT * a**4, HEX_MODULUS * a**3
    stress = torque / modulus
    rate = torque / (v["shear_modulus"] * constant)
    round_diameter = math.sqrt(4.0 * area / math.pi)
    out = {
        "shear_stress": stress,
        "twist_rate": math.degrees(rate) * 1e3,
        "torsion_constant": constant,
        "torsion_modulus": modulus,
        "area": area,
        "stress_ratio_round": math.pi * round_diameter**3 / 16.0 / modulus,
        "stiffness_ratio_round": constant / (math.pi * round_diameter**4 / 32.0),
    }
    if side is not None:
        out["short_side_stress"] = stress * side
    if v["length"] is not None:
        out["twist_angle"] = math.degrees(rate * v["length"])
    if v["allowable_shear_stress"] is not None:
        out["utilization"] = stress / v["allowable_shear_stress"]
        out["allowable_torque"] = v["allowable_shear_stress"] * modulus / 1e3
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overstressed", "The shear stress is above the allowable one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsion of square, rectangular, hexagonal and elliptic bars",
        version="1.0.0",
        summary="Largest shear stress and twist of a solid bar with rectangular, elliptic, triangular or hexagonal section, compared "
        "with a round bar of the same area.",
        keywords=(
            "torsion of rectangular bar",
            "square bar torsion",
            "hexagon torsion",
            "saint venant torsion",
            "torsion constant",
            "矩形截面扭转",
            "方轴扭转",
            "六角杆扭转",
            "非圆截面扭转",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the section.",
                kind="choice",
                choices=("rectangle", "ellipse", "triangle", "hexagon"),
                default="rectangle",
                default_reason="square and flat bars",
            ),
            positive("torque", "Torque.", "N*m", "T"),
            optional(
                "width",
                "One side of the rectangle, one axis of the ellipse, side of the equilateral triangle, or width across flats of the "
                "hexagon.",
                "mm",
                "a",
            ),
            optional("height", "Other side of the rectangle or other axis of the ellipse.", "mm", "b"),
            optional("length", "Length of the bar.", "mm", "L"),
            Param(
                "shear_modulus",
                "Shear modulus.",
                unit="MPa",
                symbol="G",
                default=79300.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            optional("allowable_shear_stress", "Allowable shear stress.", "MPa", "τ_zul"),
        ),
        outputs=(
            Output("shear_stress", "Largest shear stress, at the middle of the long side.", "MPa", "τ"),
            Output("short_side_stress", "Shear stress at the middle of the short side.", "MPa", "τ_2"),
            Output("twist_rate", "Twist per metre.", "deg/m", "θ_L"),
            Output("twist_angle", "Twist over the length.", "deg", "θ"),
            Output("utilization", "Stress over allowable stress.", "1", "u"),
            Output("allowable_torque", "Torque at the allowable stress.", "N*m", "T_zul"),
            Output("torsion_constant", "Torsion constant.", "mm**4", "J"),
            Output("torsion_modulus", "Torsion section modulus.", "mm**3", "W_t"),
            Output("area", "Area of the section.", "mm**2", "A"),
            Output("stress_ratio_round", "Stress over that in a round bar of the same area.", "1", "k_τ"),
            Output("stiffness_ratio_round", "Stiffness over that of a round bar of the same area.", "1", "k_J"),
        ),
        formulas=(
            "τ = T/W_t, θ_L = T/(G·J), θ = θ_L·L, l = max(a, b), s = min(a, b)",
            "rectangle: J = l·s³·(1/3 − (64/π⁵)·(s/l)·Σ tanh(n·π·l/(2·s))/n⁵)",
            "rectangle: W_t = J/(s·(1 − (8/π²)·Σ 1/(n²·cosh(n·π·l/(2·s))))), n = 1, 3, 5, …",
            "ellipse: J = π·l³·s³/(16·(l² + s²)), W_t = π·l·s²/16",
            "triangle: J = √3·a⁴/80, W_t = a³/20",
            "hexagon: J = 0.115051·a⁴, W_t = 0.18767·a³",
        ),
        assumptions=(
            "The section can warp freely; the torque is constant over the length.",
            "The material stays elastic and the corners are sharp.",
        ),
        limitations=(
            "Where the warping is held, for example at a rigid flange, the stress is higher near the end.",
            "Open and closed thin-walled sections are not covered here.",
        ),
        sources=(SAINT_VENANT,),
        related=("mechanical/M-2005", "mechanical/M-1501", "mechanical/M-5306"),
        formula=_formula,
    )
)
