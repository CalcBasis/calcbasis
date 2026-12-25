"""mechanical/H-6102 — several pipes in one box, duct or tunnel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-6102"


BOX = own(
    "Heat balance of the air in a box with several pipes",
    "Derived from the steady balance of the air between the pipes and the walls; the soil resistance is that of a "
    "cylinder below an isothermal surface.",
)


def _formula(v, ctx):
    inner, wall, hi = 2.0 * (v["width"] + v["height"]) / 1000.0, v["wall_thickness"] / 1000.0, v["inner_coefficient"]
    outer = inner + 8.0 * wall
    box = 1.0 / (inner * hi) + math.log(outer / inner) / (8.0 * v["wall_conductivity"])
    if (v["soil_conductivity"] is None) != (v["depth"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a buried box needs soil_conductivity and depth.", hint="Give both or none."
        )
    if v["depth"] is None:
        box += 1.0 / (outer * v["outer_coefficient"])
    else:
        ratio = 2.0 * math.pi * v["depth"] / 1000.0 / outer
        if ratio <= 1.0 or v["depth"] <= v["height"] / 2.0 + v["wall_thickness"]:
            raise scope_error(CALC_ID, "the box reaches the surface.", "The depth is that of its middle.")
        box += math.acosh(ratio) / (2.0 * math.pi * v["soil_conductivity"])
    pipes, area = [], 0.0
    for row in v["pipes"]:
        d, full = row["diameter"] / 1000.0, (row["diameter"] + 2.0 * row["insulation_thickness"]) / 1000.0
        resistance = math.log(full / d) / (2.0 * math.pi * row["insulation_conductivity"]) + 1.0 / (math.pi * full * hi)
        pipes.append((row["temperature"], 1.0 / resistance))
        area += math.pi / 4.0 * full**2
        if full * 1000.0 > min(v["width"], v["height"]):
            raise scope_error(CALC_ID, "a pipe is larger than the box.", "Check width, height and insulation.")
    if area > v["width"] * v["height"] * 1e-6:
        raise scope_error(CALC_ID, "the pipes do not fit into the box.", "Check width, height and insulation.")
    outside, total = v["outside_temperature"], sum(g for _, g in pipes)
    air = (sum(t * g for t, g in pipes) + v["other_heat"] + outside / box) / (total + 1.0 / box)
    out = {
        "air_temperature": air,
        "heat_loss": (air - outside) / box,
        "heat_given": sum(max(t - air, 0.0) * g for t, g in pipes),
        "heat_taken": sum(max(air - t, 0.0) * g for t, g in pipes),
        "box_resistance": box,
        "pipe_conductance": total,
    }
    hold = v["holding_temperature"]
    if hold is not None:
        need = (hold - outside) / box - sum((t - hold) * g for t, g in pipes) - v["other_heat"]
        out["heater"] = max(need, 0.0)
    if air < 0.0:
        ctx.warn("below_zero", "The air in the box is below 0 °C: water pipes in it can freeze when they stand still.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Several pipes in one box, duct or tunnel: air temperature and heat loss",
        version="1.0.0",
        summary=(
            "Temperature of the air in a utility box above ground or a buried channel that holds several warm and "
            "cold pipes, the heat lost through its walls, the heat that cold pipes take up, and the heater needed "
            "to keep the box above a given temperature."
        ),
        keywords=(
            "utilidor heat loss",
            "pipes in a common box",
            "pipe chase temperature",
            "utility tunnel heat loss",
            "buried pipe duct several pipes",
            "freeze protection utility box",
            "管沟内多根管道热损失",
            "地沟内空气温度",
            "综合管廊散热",
            "多管同沟",
            "管箱防冻",
            "架空管箱热损失",
        ),
        inputs=(
            Param(
                "pipes",
                "The pipes in the box.",
                kind="table",
                min_rows=1,
                max_rows=12,
                fields=(
                    positive("diameter", "Outer diameter of the pipe under its insulation.", "mm", "d_i"),
                    temperature("temperature", "Temperature of the pipe, close to that of the fluid.", "t_i"),
                    Param(
                        "insulation_thickness",
                        "Thickness of its insulation.",
                        unit="mm",
                        symbol="s_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="bare pipe",
                    ),
                    positive(
                        "insulation_conductivity",
                        "Thermal conductivity of its insulation.",
                        "W/(m*K)",
                        "k_i",
                        default=0.04,
                        default_reason="mineral wool; not used for a bare pipe",
                    ),
                ),
            ),
            temperature(
                "outside_temperature",
                "Temperature of the outside air, or of the ground surface for a buried box.",
                "t_o",
            ),
            positive("width", "Width inside the box.", "mm", "b"),
            positive("height", "Height inside the box.", "mm", "h"),
            positive("wall_thickness", "Thickness of the walls.", "mm", "s_w"),
            positive("wall_conductivity", "Thermal conductivity of the walls, mean over the layers.", "W/(m*K)", "k_w"),
            coefficient(
                "inner_coefficient",
                "Coefficient of convection and radiation inside, at the pipes and at the walls.",
                "h_i",
                default=8.0,
                default_reason="usual for still air with radiation",
            ),
            coefficient(
                "outer_coefficient",
                "Coefficient outside a box in the open.",
                "h_o",
                default=25.0,
                default_reason="wind in winter; not used for a buried box",
            ),
            positive(
                "soil_conductivity",
                "Thermal conductivity of the soil around a buried box; leave it out for a box in the open.",
                "W/(m*K)",
                "k_s",
                required=False,
            ),
            positive("depth", "Depth of the middle of a buried box.", "mm", "H", required=False),
            Param(
                "other_heat",
                "Other heat set free in the box, such as that of cables, per length.",
                unit="W/m",
                symbol="q_e",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
            temperature("holding_temperature", "Temperature of the air that has to be held.", "t_h", required=False),
        ),
        outputs=(
            Output("air_temperature", "Temperature of the air in the box.", "degC", "t_b"),
            Output("heat_loss", "Heat through the walls per length of the box; negative if heat flows in.", "W/m", "q"),
            Output("heat_given", "Heat that the warmer pipes give off per length.", "W/m", "q_p"),
            Output("heat_taken", "Heat that the colder pipes take up per length.", "W/m", "q_c"),
            Output(
                "box_resistance", "Resistance from the air in the box to the outside, times length.", "m*K/W", "R_b"
            ),
            Output("pipe_conductance", "Heat flow of all pipes per length and kelvin.", "W/(m*K)", "G_p"),
            Output("heater", "Heater per length that holds the wanted temperature.", "W/m", "q_h"),
        ),
        formulas=(
            "R_i = ln[(d_i + 2·s_i)/d_i]/(2·π·k_i) + 1/[π·(d_i + 2·s_i)·h_i], G_p = Σ 1/R_i",
            "R_b = 1/(P_i·h_i) + s_w/(k_w·P_m) + 1/(P_o·h_o) (in the open)",
            "R_b = 1/(P_i·h_i) + s_w/(k_w·P_m) + arcosh(2·H/D_e)/(2·π·k_s), D_e = P_o/π (buried)",
            "P_i = 2·(b + h), P_o = P_i + 8·s_w, P_m = (P_o − P_i)/ln(P_o/P_i)",
            "t_b = (Σ t_i/R_i + q_e + t_o/R_b)/(G_p + 1/R_b), q = (t_b − t_o)/R_b",
            "q_p = Σ (t_i − t_b)/R_i for t_i > t_b, q_c = Σ (t_b − t_i)/R_i for t_i < t_b",
            "q_h = max[(t_h − t_o)/R_b − Σ (t_i − t_h)/R_i − q_e, 0]",
        ),
        assumptions=(
            "Steady state; the air in the box has one temperature and is not exchanged with the outside.",
            ("The box is long and heat leaves only through its walls; pipes and walls see the air, not each other."),
            (
                "A buried box counts as a round one with the same outer perimeter in soil whose surface has the "
                "outside temperature."
            ),
        ),
        limitations=(
            (
                "Hatches, joints, supports and air that blows through can double the loss: add them to the other side "
                "of the balance or seal the box."
            ),
            (
                "If the warm pipes are shut off, the cold ones freeze: check the box without them too, by leaving "
                "them out of the table."
            ),
            ("Soil that freezes around a buried box conducts better: enter the conductivity of the frozen soil then."),
            "The walls of a box with corners conduct a little more than the mean perimeter says.",
        ),
        sources=(BOX,),
        related=(
            "mechanical/P-802",
            "mechanical/P-812",
            "mechanical/H-6010",
            "mechanical/H-6009",
            "mechanical/P-809",
        ),
        formula=_formula,
    )
)
