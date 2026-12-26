"""mechanical/H-5009 — thickness for a permitted drop of temperature to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._gb50264 import AIR, LAMBDA, SURFACE, gb50264, outer_diameter_line, rounded

CALC_ID = "mechanical/H-5009"


DROP = gb50264(
    "Clause 5.3.14 and its notes",
    "Read for the equation of the thickness for a permitted drop of temperature, the temperatures at the branches of a "
    "main and the mass flow; the notes derive it from the balance of heat with the mean logarithmic difference.",
)


def _formula(v, ctx):
    outside, bore, air = v["pipe_diameter"] / 1000.0, v["bore"] / 1000.0, v["ambient_temperature"]
    if bore >= outside:
        raise scope_error(CALC_ID, "the bore is not smaller than the pipe.", "Check the diameters.")
    start, end = v["start_temperature"], v["end_temperature"]
    if start == end or (start - air) * (end - air) <= 0.0 or abs(end - air) >= abs(start - air):
        raise scope_error(
            CALC_ID, "the end does not lie between the start and the air.", "Check the three temperatures."
        )
    if len(v["sections"]) > 1 and start < air:
        ctx.warn("cold_main", "The clause is written for warm liquids; for a cold one the same balance is used.")
    parts = [row["length"] / (bore**2 * row["velocity"]) for row in v["sections"]]
    whole, k = sum(parts), v["conductivity"]
    carried = v["liquid_density"] * v["liquid_heat"]
    load, critical = 8.0 * k * v["hanger_factor"] * whole / carried, 2.0 * k / v["surface_coefficient"]
    wanted = load / math.log((start - air) / (end - air))
    outer = outer_diameter_line(outside, wanted, critical)
    if outer > 150.0 * outside:
        raise scope_error(
            CALC_ID,
            "the insulation would be more than 70 times as thick as the pipe.",
            "Allow a larger drop, or raise the flow.",
        )
    thickness = (outer - outside) / 2.0 * 1000.0
    if thickness == 0.0:
        ctx.warn("none_needed", "The bare pipe already keeps the drop.")
    outer = outside + 2.0 * rounded(thickness) / 1000.0
    reached = air + (start - air) * math.exp(-load / (math.log(outer / outside) + critical / outer))
    flow = 2827.4 * bore**2 * v["sections"][0]["velocity"] * v["liquid_density"]
    out = {"first_flow": flow, "thickness": thickness, "rounded_thickness": rounded(thickness), "actual_end": reached}
    passed = 0.0
    for number, part in enumerate(parts[:-1], 1):
        passed += part
        out[f"node_{number}"] = start - (start - end) * passed / whole
    # heat leaves by each section in proportion to its length and mean difference
    lost, before, factor = 0.0, start - air, math.log((start - air) / (reached - air)) / whole
    for part, row in zip(parts, v["sections"], strict=True):
        after = before * math.exp(-factor * part)
        lost += math.pi / 4.0 * bore**2 * row["velocity"] * carried * (before - after)
        before = after
    out["heat_loss"] = lost / v["hanger_factor"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thickness of insulation for a permitted temperature drop along a pipe (GB 50264)",
        version="1.0.0",
        summary=(
            "Thickness of insulation that lets a liquid arrive at the end of a pipe, or of a main with branches, "
            "with a given temperature, the temperature at the branches, and the end temperature with the rounded "
            "thickness, after GB 50264-2013."
        ),
        keywords=(
            "GB 50264 temperature drop insulation thickness",
            "liquid pipeline temperature drop insulation",
            "main with branches temperature at nodes",
            "允许温度降保温厚度",
            "管道温降 保温厚度",
            "液体管道 沿程温降",
            "有分支管道 结点温度",
            "GB 50264 5.3.14",
            "介质温降",
        ),
        inputs=(
            positive("pipe_diameter", "Outer diameter of the pipe or main.", "mm", "D_0"),
            positive("bore", "Inner diameter of the pipe or main.", "mm", "D"),
            temperature("start_temperature", "Temperature of the liquid at the start.", "T_A"),
            temperature("end_temperature", "Temperature wanted at the end.", "T_B"),
            AIR,
            Param(
                "sections",
                "Pipe from start to end, cut at every branch; one row for a pipe without branches.",
                kind="table",
                min_rows=1,
                max_rows=5,
                fields=(
                    positive("length", "Length of the section.", "m", "L_i"),
                    positive("velocity", "Velocity of the liquid in it.", "m/s", "W_i"),
                ),
            ),
            LAMBDA,
            SURFACE,
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ"),
            positive("liquid_heat", "Specific heat of the liquid.", "J/(kg*K)", "C"),
            Param(
                "hanger_factor",
                "Factor for the heat lost at hangers: 1.1 for large to 1.2 for small pipes.",
                unit="1",
                symbol="K_r",
                hard_min=1.0,
                hard_max=1.5,
                default=1.2,
                default_reason="small pipes, on the safe side",
            ),
        ),
        outputs=(
            Output("first_flow", "Mass flow in the first section.", "kg/h", "q_m1"),
            Output(
                "node_1",
                "Temperature at the end of section 1, where the next section or a branch begins.",
                "degC",
                "T_C1",
            ),
            Output(
                "node_2",
                "Temperature at the end of section 2, where the next section or a branch begins.",
                "degC",
                "T_C2",
            ),
            Output(
                "node_3",
                "Temperature at the end of section 3, where the next section or a branch begins.",
                "degC",
                "T_C3",
            ),
            Output(
                "node_4",
                "Temperature at the end of section 4, where the next section or a branch begins.",
                "degC",
                "T_C4",
            ),
            Output("thickness", "Thickness needed, the same all along.", "mm", "δ"),
            Output("rounded_thickness", "Next step of 10 mm.", "mm", "δ_r"),
            Output("actual_end", "Temperature at the end with the rounded thickness.", "degC", "T_Br"),
            Output(
                "heat_loss",
                "Heat lost by the whole length with the rounded thickness, without the hangers.",
                "kW",
                "Q_L",
            ),
        ),
        formulas=(
            "q_mi = 2827.4·D²·W_i·ρ (kg/h, with D in m, W_i in m/s)",
            "X = Σ L_i/(D²·W_i)",
            "ln(D_1/D_0) = 8·λ·K_r·X/{ρ·C·ln[(T_A − T_a)/(T_B − T_a)]} − 2·λ/(D_1·α_s)",
            "δ = (D_1 − D_0)/2, δ_r = 10 mm·⌈δ/10 mm⌉",
            "T_Ci = T_C(i−1) − (T_A − T_B)·(L_i/q_mi)/Σ(L_i/q_mi)",
            "T_Br = T_a + (T_A − T_a)·exp{−8·λ·K_r·X/[ρ·C·(ln(D_1/D_0) + 2·λ/(D_1·α_s))]} for δ_r",
        ),
        assumptions=(
            (
                "Steady flow of a liquid that does not freeze or evaporate; the heat of friction is left out, on the "
                "safe side."
            ),
            "The main has one diameter and one thickness from start to end, as the code asks for.",
            (
                "For several sections the equation of the code for one length is used with the sum of L/(D²·W), which "
                "follows from the same balance of heat."
            ),
        ),
        limitations=(
            (
                "The temperatures at the branches follow the straight rule of the code; for a large drop the true "
                "curve is steeper at the start."
            ),
            "To size a branch run this again with the temperature of its node as start_temperature.",
            ("For steam and gases the drop of pressure changes the temperature too: use mechanical/P-808 with care."),
            "The hanger factor also covers small fittings; valves and flanges without insulation add length.",
        ),
        sources=(DROP,),
        related=(
            "mechanical/P-808",
            "mechanical/H-5008",
            "mechanical/H-6010",
            "mechanical/H-5013",
        ),
        formula=_formula,
    )
)
