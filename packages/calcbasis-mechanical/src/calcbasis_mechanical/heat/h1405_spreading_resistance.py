"""mechanical/H-1405 — spreading resistance of a heat source on a plate."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import coefficient, positive, scope_error, temperature
from ._transient import bessel

CALC_ID = "mechanical/H-1405"


TERMS = 400
SPREADING = Source(
    title="Analytical Modeling of Spreading Resistance in Flux Tubes, Half Spaces, and Compound Disks",
    publisher="M. M. Yovanovich, J. R. Culham and P. Teertstra, IEEE Transactions on Components, Packaging, and "
    "Manufacturing Technology, Part A, vol. 21, no. 1, pages 168 to 176",
    year=1998,
    license_status="method_cited",
    section="Equations 11 to 20 and 26 to 30",
    url="https://uwaterloo.ca/microelectronics-heat-transfer-laboratory/sites/default/files/uploads/documents/"
    "spreading_resistance_1-mhtl98-2.pdf",
    note="Read for the series of the disc with an even heat flux over the source and for the short formulas, which "
    "the paper gives as within 10 % of the exact values. The sum for the middle of the source is derived from the "
    "same series.",
)


def _formula(v, ctx):
    if v["shape"] == "circle":
        if v["source_width"] is not None or v["plate_width"] is not None:
            raise CalcError("invalid_value", f"{CALC_ID}: circles have no width.", hint="Choose rectangle.")
        a, b = v["source_size"] / 2000.0, v["plate_size"] / 2000.0
    else:
        sides = [
            (v[f"{n}_size"] / 1000.0, (v[f"{n}_width"] if v[f"{n}_width"] is not None else v[f"{n}_size"]) / 1000.0)
            for n in ("source", "plate")
        ]
        a, b = (math.sqrt(x * y / math.pi) for x, y in sides)
        if max(max(s) / min(s) for s in sides) > 2.0:
            ctx.warn("long_shape", "Sides of more than 2:1 are poorly taken as circles: use mechanical/H-1406.")
        if any(p > q * (1.0 + 1e-9) for p, q in zip(*sides, strict=True)):
            raise scope_error(CALC_ID, "the source is larger than the plate.", "Check the sizes.")
    eps = a / b
    if eps > 1.0 + 1e-9:
        raise scope_error(CALC_ID, "the source is larger than the plate.", "Check the sizes.")
    if eps < 0.01:
        raise scope_error(CALC_ID, "the plate is more than 100 times as wide as the source.", "Take a smaller plate.")
    k, tau = v["conductivity"], v["thickness"] / 1000.0 / b
    biot = v["coefficient"] * b / k

    def cooled(d):
        th = math.tanh(d * tau)
        return (d + biot * th) / (d * th + biot)

    mean = middle = 0.0
    if eps < 1.0 - 1e-9:
        terms = max(TERMS, round(20.0 / eps))
        for n in range(1, terms + 1):
            q = math.pi * (4 * n + 1)
            d = q / 4.0 * (1.0 - 6.0 / q**2 + 6.0 / q**4 - 4716.0 / (5.0 * q**6) + 3902418.0 / (70.0 * q**8))
            j1, j0 = bessel(1, d * eps), bessel(0, d)
            term = cooled(d) / (d * d * j0 * j0)
            mean += j1 * j1 / d * term
            # the terms swing in sign: a weight that falls to zero smoothly takes the ripple of the cut away
            share = n / (terms + 1)
            weight = 1.0 if share < 0.5 else math.cos(math.pi * (share - 0.5)) ** 2
            middle += j1 * term * weight
    spread = 4.0 / (math.pi * eps * k * a) * mean
    peak = 2.0 / (math.pi * k * a) * middle
    even = (v["thickness"] / 1000.0 / k + 1.0 / v["coefficient"]) / (math.pi * b * b)
    short = cooled(math.pi + 1.0 / (math.sqrt(math.pi) * eps)) / (k * a)
    out = {
        "spreading_mean": spread,
        "spreading_max": peak,
        "even_resistance": even,
        "total_mean": even + spread,
        "total_max": even + peak,
        "spreading_share": peak / (even + peak),
        "approximate_mean": max(1.0 - eps, 0.0) ** 1.5 * short / (2.0 * math.sqrt(math.pi)),
        "approximate_max": max(1.0 - eps, 0.0) * short / math.pi,
        "radius_ratio": eps,
        "biot": biot,
    }
    if v["heat_flow"] is not None:
        base = v["coolant_temperature"]
        if base is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: heat_flow needs coolant_temperature.", hint="Give both, or neither."
            )
        out["source_mean"] = base + v["heat_flow"] * out["total_mean"]
        out["source_max"] = base + v["heat_flow"] * out["total_max"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spreading resistance of a small heat source on a base plate",
        version="1.0.0",
        summary=(
            "Resistance that arises because heat from a chip, module or stud spreads into a larger plate that is "
            "cooled on its other side: mean and highest temperature of the source, the share of spreading, and "
            "the short formulas beside the exact series."
        ),
        keywords=(
            "spreading resistance",
            "constriction resistance heat sink base",
            "heat spreader resistance",
            "heat source on plate temperature",
            "chip on heat sink spreading",
            "扩散热阻",
            "扩散热阻计算",
            "热源扩散",
            "底板扩散热阻",
            "芯片散热底板温升",
            "集中热源温升",
        ),
        inputs=(
            Param(
                "shape",
                "Round source on a round plate, or rectangles taken as circles of the same area.",
                kind="choice",
                choices=("circle", "rectangle"),
            ),
            positive("source_size", "Diameter or length of the source.", "mm", "a_1"),
            positive(
                "source_width", "Width of a rectangular source; square when left out.", "mm", "b_1", required=False
            ),
            positive("plate_size", "Diameter or length of the plate.", "mm", "a_2"),
            positive("plate_width", "Width of a rectangular plate; square when left out.", "mm", "b_2", required=False),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            positive("conductivity", "Conductivity of the plate.", "W/(m*K)", "k"),
            coefficient(
                "coefficient",
                "Coefficient on the cooled side, per area of the plate; with fins their whole effect.",
                "h",
            ),
            positive("heat_flow", "Heat flow of the source.", "W", "Q", required=False),
            temperature("coolant_temperature", "Temperature of the coolant.", "t_k", required=False),
        ),
        outputs=(
            Output("spreading_mean", "Spreading resistance for the mean temperature of the source.", "K/W", "R_s"),
            Output("spreading_max", "The same for its middle.", "K/W", "R_x"),
            Output("even_resistance", "Resistance of plate and coolant with heat spread evenly.", "K/W", "R_1"),
            Output("total_mean", "Whole resistance, source mean to coolant.", "K/W", "R_m"),
            Output("total_max", "Whole resistance, source middle to coolant.", "K/W", "R_t"),
            Output("spreading_share", "Share of the spreading in total_max.", "1", "x_s"),
            Output("approximate_mean", "Spreading resistance by the short formula for the mean.", "K/W", "R_a"),
            Output("approximate_max", "The same for the middle.", "K/W", "R_b"),
            Output("radius_ratio", "Radius of the source over that of the plate.", "1", "ε"),
            Output("biot", "Biot number of the cooled side.", "1", "Bi"),
            Output("source_mean", "Mean temperature of the source.", "degC", "t_m"),
            Output("source_max", "Highest temperature of the source.", "degC", "t_x"),
        ),
        formulas=(
            "a = a_1/2 or √(a_1·b_1/π), b = a_2/2 or √(a_2·b_2/π), ε = a/b, τ = t/b, Bi = h·b/k",
            "R_1 = (t/k + 1/h)/(π·b²)",
            "R_s = 4/(π·k·a·ε)·Σ J_1²(δ_n·ε)/(δ_n³·J_0²(δ_n))·φ_n, J_1(δ_n) = 0",
            "φ_n = (δ_n + Bi·tanh(δ_n·τ))/(δ_n·tanh(δ_n·τ) + Bi)",
            "R_x = 2/(π·k·a)·Σ J_1(δ_n·ε)/(δ_n²·J_0²(δ_n))·φ_n",
            ("short: R_a = (1 − ε)^1.5·φ_c/(2·√π·k·a), R_b = (1 − ε)·φ_c/(π·k·a), φ_c = φ_n with δ_c = π + 1/(√π·ε)"),
            "R_m = R_1 + R_s, R_t = R_1 + R_x, x_s = R_x/R_t, t_m = t_k + Q·R_m, t_x = t_k + Q·R_t",
        ),
        assumptions=(
            (
                "The source gives off its heat evenly over its area and sits in the middle of the plate; all other "
                "faces are insulated."
            ),
            "The coefficient is the same over the whole cooled side.",
        ),
        limitations=(
            "Long, narrow sources, sources near an edge and several sources: see mechanical/H-1406.",
            "The contact between source and plate comes on top: see mechanical/H-1402.",
        ),
        sources=(SPREADING,),
        related=(
            "mechanical/H-1406",
            "mechanical/H-1402",
            "mechanical/H-1401",
            "mechanical/H-1303",
        ),
        formula=_formula,
    )
)
