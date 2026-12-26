"""mechanical/U-8106 — self-accelerating decomposition temperature of a larger package."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ..heat._transient import bessel
from ._common import GAS_CONSTANT, ZERO, bisect, missing, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-8106"


COOLING_PAPER = Source(
    title="ST/SG/AC.10/C.3/2006/55, Test methods for the determination of the self-accelerating decomposition "
    "temperature (working paper with annex)",
    publisher="United Nations, Sub-Committee of Experts on the Transport of Dangerous Goods",
    license_status="method_cited",
    section="Section 28.3.8 of the proposal, annex 2.3.4",
    url="https://digitallibrary.un.org/record/573930/files/ST_SG_AC.10_C.3_2006_55-EN.pdf",
    note="Read for the cooling rate of spheres, drums and boxes, the table of the roots and the examples, which are "
    "used as verification cases. It is a proposal of 2006 by an association, not a rule in force.",
)


def _root(kind: str, biot: float) -> float:
    if kind == "sphere":
        return bisect(lambda z: (1.0 - biot) * math.sin(z) - z * math.cos(z), 1e-9, math.pi)
    if kind == "flat":
        return bisect(lambda z: z * math.sin(z) - biot * math.cos(z), 0.0, math.pi / 2.0)
    return bisect(lambda z: z * bessel(1, z) - biot * bessel(0, z), 0.0, 2.404825557695773)


def _formula(v, ctx):
    shape = v["shape"]
    sides = [v["width"]]
    if shape != "sphere":
        names = ("height",) if shape == "cylinder" else ("height", "depth")
        if any(v[n] is None for n in names):
            raise missing(CALC_ID, f"a {shape} needs {' and '.join(names)}.", "Give the missing size.")
        sides += [v[n] for n in names]
    half = [s / 2000.0 for s in sides]
    capacity, u = 1000.0 * v["density"] * v["specific_heat"], v["heat_transfer"]
    if v["content"] == "liquid":
        # Surface over volume: 3/r, or 2/r and 1/half height, or the sum of 1/half side.
        weights = {"sphere": (3.0,), "cylinder": (2.0, 1.0), "box": (1.0, 1.0, 1.0)}[shape]
        rate = u / capacity * sum(w / r for w, r in zip(weights, half, strict=True))
    else:
        if v["conductivity"] is None:
            raise missing(CALC_ID, "a solid needs its conductivity.", "Give conductivity.")
        k = v["conductivity"]
        kinds = {"sphere": ("sphere",), "cylinder": ("round", "flat"), "box": ("flat", "flat", "flat")}[shape]
        rate = k / capacity * sum((_root(n, u * r / k) / r) ** 2 for n, r in zip(kinds, half, strict=True))
    out = {"cooling_rate": 3600.0 * rate, "half_time": math.log(2.0) / (3600.0 * rate)}
    test = [v[n] for n in ("test_temperature", "test_cooling_rate", "activation_energy")]
    if all(x is None for x in test):
        return out
    if any(x is None for x in test):
        raise missing(
            CALC_ID,
            "the test needs its temperature, its cooling rate and the activation energy.",
            "Give test_temperature, test_cooling_rate and activation_energy together.",
        )
    slope, around = 1000.0 * test[2] / GAS_CONSTANT, test[0] + ZERO
    if around > slope / 4.0:
        raise scope_error(CALC_ID, "the activation energy is too low for a critical state.", "Check it.")
    # Smaller root of T − T²/slope = T_1.
    core = 2.0 * around / (1.0 + math.sqrt(1.0 - 4.0 * around / slope))
    ratio = out["cooling_rate"] / test[1]

    def excess(t: float) -> float:
        return slope * (1.0 / core - 1.0 / t) - 2.0 * math.log(t / core) - math.log(ratio)

    top = slope / 2.0
    if excess(top) < 0.0:
        raise scope_error(CALC_ID, "the package cools too fast for a critical state.", "Check the cooling rates.")
    limit = bisect(excess, 1.0, top)
    package = limit - limit**2 / slope - ZERO
    if package < -200.0:
        raise scope_error(CALC_ID, "the limit is far below any storage temperature.", "Check the data.")
    if ratio > 1.0 + 1e-9:
        ctx.warn("cools_faster", "The package cools faster than the test vessel: the limit is higher than in the test.")
    return out | {
        "package_temperature": package,
        "rounded_temperature": 5.0 * math.ceil(package / 5.0 - 1e-9),
        "core_temperature": limit - ZERO,
        "change": package - test[0],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Self-accelerating decomposition temperature of a larger package from a test",
        version="1.0.0",
        summary=(
            "Cooling rate of a drum, a box or a sphere filled with a liquid or a solid, and the self-accelerating "
            "decomposition temperature (SADT) of this package from that of a small test vessel with its own "
            "cooling rate."
        ),
        keywords=(
            "SADT",
            "self-accelerating decomposition temperature",
            "heat accumulation storage test",
            "Dewar test scale-up",
            "cooling rate of a drum",
            "organic peroxide",
            "self-reactive substance",
            "cooling tempo",
            "自加速分解温度",
            "有机过氧化物",
            "自反应物质",
            "包装放大",
            "杜瓦瓶试验",
            "冷却速率",
        ),
        inputs=(
            Param(
                "content",
                "Liquid that mixes itself, or a solid that conducts the heat.",
                kind="choice",
                choices=("solid", "liquid"),
                required=False,
                default="solid",
                default_reason="on the safe side: the core of a solid is cooled least",
            ),
            Param("shape", "Shape of the package.", kind="choice", choices=("sphere", "cylinder", "box")),
            positive("width", "Diameter of the sphere or cylinder, or first side of the box.", "mm", "b_1"),
            positive("height", "Height of the cylinder or box.", "mm", "b_2", required=False),
            positive("depth", "Third side of the box.", "mm", "b_3", required=False),
            positive(
                "heat_transfer",
                "Heat transfer coefficient on the outside, wall of the package included.",
                "W/(m**2*K)",
                "U",
            ),
            positive("density", "Density of the content, for a powder the bulk density.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat capacity of the content.", "kJ/(kg*K)", "c_p"),
            positive("conductivity", "Thermal conductivity of a solid content.", "W/(m*K)", "λ", required=False),
            temperature(
                "test_temperature",
                "SADT found with the test vessel, as surrounding temperature.",
                "t_1",
                required=False,
            ),
            positive(
                "test_cooling_rate",
                "Cooling rate of the test vessel: slope of the logarithm of the temperature difference, 0.693 over the half time.",
                "1/h",
                "ω_1",
                required=False,
            ),
            positive("activation_energy", "Activation energy of the decomposition.", "kJ/mol", "E_a", required=False),
        ),
        outputs=(
            Output("cooling_rate", "Cooling rate of the package.", "1/h", "ω_2"),
            Output("half_time", "Time in which the temperature difference halves.", "h", "θ_h"),
            Output("package_temperature", "SADT of the package, not rounded.", "degC", "t_2"),
            Output(
                "rounded_temperature",
                "The same, rounded up to a multiple of 5 °C as the test manual does.",
                "degC",
                "t_5",
            ),
            Output("core_temperature", "Temperature of the content at the limit.", "degC", "t_c"),
            Output("change", "Difference to the test vessel.", "delta_degC", "Δ t"),
        ),
        formulas=(
            "liquid: ω = U·S/(V·ρ·c_p); solid: ω = [λ/(ρ·c_p)]·Σ(μ_i/r_i)²",
            (
                "sphere: 1 − μ·cot μ = Bi; flat pair of sides: μ·tan μ = Bi; round side: μ·J_1(μ)/J_0(μ) = Bi; Bi = "
                "U·r_i/λ"
            ),
            "T_1 = T_c1 − R·T_c1²/E_a, T_2 = T_c2 − R·T_c2²/E_a",
            "(E_a/R)·(1/T_c1 − 1/T_c2) = ln[ω_2·T_c2²/(ω_1·T_c1²)]",
        ),
        assumptions=(
            (
                "Two vessels with the same cooling rate behave alike. The cooling rate is that after the start "
                "effects have died out."
            ),
            "Zero order decomposition: the heat release depends on the temperature alone.",
            "At the limit the heat release rises as fast with the temperature as the cooling (Semenov).",
        ),
        limitations=(
            (
                "For solids the likeness of the cooling rates is an approximation: in the comparisons of the source "
                "the result differs by up to about 5 °C from the simulated one, also to the unsafe side."
            ),
            (
                "Decompositions that speed themselves up, with an induction time, need a test in the real size or a "
                "simulation."
            ),
            (
                "The proposal of the source was a working paper; the binding rules are those of the current UN Manual "
                "of Tests and Criteria."
            ),
        ),
        sources=(
            COOLING_PAPER,
            own(
                "Shift of the critical temperature with the cooling rate",
                "Condition of Semenov written for two vessels with the same content; the heat release itself drops out.",
            ),
        ),
        related=(
            "mechanical/U-8104",
            "mechanical/U-8105",
            "mechanical/U-8101",
        ),
        formula=_formula,
    )
)
