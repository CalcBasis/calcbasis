"""mechanical/H-1401 — contact resistance of pressed metal faces."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error
from ._joints import JOINT_GUIDE, SPOT_HSIEH, SPOT_MALKOV

CALC_ID = "mechanical/H-1401"


def _formula(v, ctx):
    k1, k2 = v["conductivity_1"], v["conductivity_2"]
    ks = 2.0 * k1 * k2 / (k1 + k2)
    ratio = v["contact_pressure"] / v["yield_strength"]
    if ratio > 0.3:
        raise scope_error(CALC_ID, "the pressure is more than 0.3 of the yield strength.", "The data end at p/Y = 0.1.")
    if not 1e-4 <= ratio <= 0.1:
        ctx.warn("outside_data", "The data behind the correlations reach from p/Y = 0.0001 to 0.1.")
    rough = v["roughness_sum"]
    spots = ks / SPOT_HSIEH * 2.0 / (3.0 * math.pi) * ratio
    factor = 15.0 / rough if rough <= 10.0 else (30.0 / rough) ** (1.0 / 3.0) if rough <= 30.0 else 1.0
    shape = factor * ratio / 3.0
    malkov = ks / SPOT_MALKOV * (0.118 * shape**0.66 if shape <= 0.01 else 0.32 * (ratio / 3.0) ** 0.86)
    boeschoten = 1.06 * ks / SPOT_HSIEH * ratio / 3.0
    solid = (spots, malkov, boeschoten)
    gap = v["gap_conductivity"] / (rough * 1e-6 * 2.0 / 3.0)
    h = math.prod(solid) ** (1.0 / 3.0) + gap
    out = {
        "conductance": h,
        "contact_resistance": 1.0 / h,
        "conductance_low": min(solid) + gap,
        "conductance_high": max(solid) + gap,
        "solid_hsieh": spots,
        "solid_malkov": malkov,
        "solid_boeschoten": boeschoten,
        "gap_conductance": gap,
        "pressure_ratio": ratio,
        "equal_length": ks / h * 1000.0,
    }
    if v["area"] is not None:
        out["joint_resistance"] = 1.0 / (h * v["area"] * 1e-4)
        if v["heat_flow"] is not None:
            out["temperature_drop"] = v["heat_flow"] * out["joint_resistance"]
    elif v["heat_flow"] is not None:
        raise CalcError("missing_input", f"{CALC_ID}: heat_flow needs area.", hint="Give the area of contact.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal contact resistance of two metal faces pressed together",
        version="1.0.1",
        summary=(
            "Contact conductance and resistance of two metal faces from their conductivity, yield strength, "
            "roughness, the contact pressure and the gas in the gap, by three correlations side by side, with the "
            "temperature drop at the joint."
        ),
        keywords=(
            "thermal contact resistance",
            "contact conductance pressure roughness",
            "joint thermal resistance",
            "interface temperature drop",
            "bolted plate thermal contact",
            "接触热阻",
            "接触热阻计算",
            "压紧面热阻",
            "界面热阻",
            "接触传热系数",
            "固体接触面温降",
        ),
        inputs=(
            positive("conductivity_1", "Conductivity of the first metal.", "W/(m*K)", "k_1"),
            positive("conductivity_2", "Conductivity of the second metal.", "W/(m*K)", "k_2"),
            positive("yield_strength", "Yield strength of the softer metal.", "MPa", "Y"),
            positive("contact_pressure", "Mean pressure over the area of contact.", "MPa", "p"),
            positive("roughness_sum", "Sum of the rms roughness of both faces, with their waviness.", "µm", "i"),
            Param(
                "gap_conductivity",
                "Conductivity of the gas or liquid in the gap; 0 in a vacuum.",
                unit="W/(m*K)",
                symbol="k_g",
                hard_min=0.0,
            ),
            positive("area", "Area of contact.", "cm**2", "A", required=False),
            positive("heat_flow", "Heat flow through the joint.", "W", "Q", required=False),
        ),
        outputs=(
            Output(
                "conductance",
                "Conductance of the contact: geometric mean of the correlations, with the gap.",
                "W/(m**2*K)",
                "h",
            ),
            Output("contact_resistance", "Resistance of the contact per area.", "m**2*K/W", "r"),
            Output("conductance_low", "Lowest of the correlations, with the gap.", "W/(m**2*K)", "h_1"),
            Output("conductance_high", "Highest of the correlations, with the gap.", "W/(m**2*K)", "h_2"),
            Output("solid_hsieh", "Conductance of the spots after Hsieh.", "W/(m**2*K)", "h_H"),
            Output("solid_malkov", "The same after Malkov, or after Shlykov at high pressure.", "W/(m**2*K)", "h_M"),
            Output("solid_boeschoten", "The same after Boeschoten.", "W/(m**2*K)", "h_B"),
            Output("gap_conductance", "Conductance of the gap.", "W/(m**2*K)", "h_g"),
            Output("pressure_ratio", "Contact pressure over yield strength.", "1", "x_p"),
            Output("equal_length", "Length of the metal with the same resistance.", "mm", "l_e"),
            Output("joint_resistance", "Thermal resistance of the joint.", "K/W", "R"),
            Output("temperature_drop", "Temperature drop at the joint.", "delta_degC", "Δt"),
        ),
        formulas=(
            "k_s = 2·k_1·k_2/(k_1 + k_2), x_p = p/Y, H = 3·Y",
            "h_H = 2/(3·π)·k_s/(30 µm)·x_p",
            "S = 15 µm/i (i ≤ 10 µm), (30 µm/i)^(1/3) (i ≤ 30 µm), else 1; z = S·x_p/3",
            "h_M = 0.118·k_s/(40 µm)·z^0.66 up to z = 0.01, above it 0.32·k_s/(40 µm)·(x_p/3)^0.86",
            "h_B = 1.06·k_s/(30 µm)·p/H",
            "h_g = k_g/(2/3·i)",
            "h_1 = min(h_H, h_M, h_B) + h_g, h_2 = max(h_H, h_M, h_B) + h_g, h = (h_H·h_M·h_B)^(1/3) + h_g",
            "r = 1/h, l_e = k_s/h, R = r/A, Δt = Q·R",
        ),
        assumptions=(
            ("Clean, bare faces of metal; heat passes through the spots that touch and through the gap side by side."),
            "The first loading counts: repeated loading and time raise the conductance.",
        ),
        limitations=(
            (
                "Measured values scatter widely around such correlations: use the range, and the side of it that is "
                "safe for your case."
            ),
            (
                "Oxide, paint, bending of thin plates between bolts and wavy faces add resistance. The pressure near "
                "a bolt is far above the mean."
            ),
            "Radiation across the gap is left out.",
            "For very smooth faces solid_malkov falls at z = 0.01, because the equation of Shlykov used above it has no factor for the roughness.",
        ),
        sources=(JOINT_GUIDE,),
        related=(
            "mechanical/H-1402",
            "mechanical/H-1405",
            "mechanical/H-1001",
            "mechanical/H-2102",
        ),
        formula=_formula,
    )
)
