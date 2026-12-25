"""mechanical/K-1111 — load that falls into a slack rope or is stopped at once."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DYNAMICS, GRAVITY, optional_zero, positive

CALC_ID = "mechanical/K-1111"


def _formula(v, ctx):
    weight, spring = v["load_mass"] * GRAVITY, v["stiffness"] * 1000.0  # kN, kN/m
    motion = v["load_mass"] * v["speed"] ** 2  # kJ, twice the energy of motion
    hanging = v["start"] == "hanging"
    if hanging and v["drop_height"] > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a hanging load has no free fall.",
            hint="Set start to slack, or drop_height to 0.",
        )
    # Square of the force above the weight, from the balance of energy.
    swing = spring * motion if hanging else weight**2 + spring * (motion + 2.0 * weight * v["drop_height"])
    force = weight + math.sqrt(swing)
    out = {
        "rope_force": force,
        "dynamic_factor": force / weight,
        "stretch": force / spring * 1000.0,
        "static_stretch": weight / spring * 1000.0,
        "frequency": math.sqrt(spring / v["load_mass"]) / (2.0 * math.pi),
        "impact_speed": math.sqrt(v["speed"] ** 2 + 2.0 * GRAVITY * v["drop_height"]),
    }
    design = force
    slip = v["slip_force"]
    if slip is not None:
        if slip <= weight:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the clutch or brake cannot hold the load.",
                hint="Enter a slip force above the weight.",
            )
        design = min(force, slip)
        left = max(swing - (slip - weight) ** 2, 0.0) / (2.0 * spring)  # kJ
        out |= {"force_with_slip": design, "slip_path": left / (slip - weight) * 1000.0}
    if v["permissible_force"] is not None:
        out["utilization"] = 100.0 * design / v["permissible_force"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The force is above the permissible force.")
    if not hanging and v["drop_height"] > 0.0:
        ctx.warn(
            "free_fall", "A free fall into the rope is an accident. Inspect rope, hook and crane before the next lift."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load that falls into a slack rope",
        version="1.0.0",
        summary="Largest rope force when a load falls into a slack rope or a moving load is stopped at once, from the stiffness of rope and crane, with the path of a slipping clutch or brake.",
        keywords=(
            "load drops into slack rope force",
            "shock load on crane rope",
            "sudden stop of a lowering load dynamic factor",
            "slack rope snatch load crane",
            "slip clutch hoist path",
            "吊物 突然 下坠 钢丝绳 冲击力",
            "松绳 冲击 载荷",
            "下降 急停 动载系数",
            "起升 制动 打滑 距离",
        ),
        inputs=(
            Param(
                "start",
                "slack: the load stands or falls while the rope is loose. hanging: the load already hangs still on the rope and moves with it.",
                kind="choice",
                choices=("slack", "hanging"),
            ),
            positive("load_mass", "Mass of load and hook block.", "t", "m"),
            positive(
                "stiffness",
                "Force on the hook for each millimetre that it sinks, from rope and crane together.",
                "kN/mm",
                "c",
            ),
            optional_zero("drop_height", "Free fall before the rope gets tight.", "m", "h", "no free fall"),
            optional_zero(
                "speed", "Speed downward at the start: before the fall, or when the drum stops.", "m/s", "v", "at rest"
            ),
            positive(
                "slip_force", "Force on the hook at which the clutch or brake slips.", "kN", "F_s", required=False
            ),
            positive("permissible_force", "Permissible force on the hook.", "kN", "F_a", required=False),
        ),
        outputs=(
            Output("rope_force", "Largest force on the hook without slip.", "kN", "F"),
            Output("dynamic_factor", "Largest force over the weight.", "1", "ψ"),
            Output("force_with_slip", "Largest force with slip.", "kN", "F_g"),
            Output("slip_path", "How far the hook runs on while clutch or brake slips.", "mm", "s"),
            Output("utilization", "Force in percent of the permissible one.", "percent", "η"),
            Output("stretch", "How far the hook sinks at the largest force.", "mm", "x"),
            Output("static_stretch", "How far it sinks from the weight at rest.", "mm", "x_0"),
            Output("impact_speed", "Speed when the rope gets tight or stops.", "m/s", "v_1"),
            Output("frequency", "Frequency of the swing up and down.", "Hz", "f"),
        ),
        formulas=(
            "G = m·g, x_0 = G/c, v_1 = √(v² + 2·g·h)",
            "slack: F = G + √(G² + c·m·v_1²)",
            "hanging: F = G + v·√(c·m)",
            "ψ = F/G, x = F/c, f = √(c/m)/(2·π)",
            "F_g = min(F, F_s), s = [(F − G)² − (F_s − G)²]/[2·c·(F_s − G)] ≥ 0",
            "η = F_g/F_a",
        ),
        assumptions=(
            "The crane and the rope act as one spring without mass and without damping.",
            "The clutch or brake holds a constant force while it slips.",
        ),
        limitations=(
            "A short rope is stiffer and gives a higher force. Check the shortest rope length that can occur.",
            "The mass of the boom or girder is left out. The page for lifting a load off the ground includes it.",
            "A constant slip force is hard to keep. Use the lowest value for the path and the highest for the force.",
            "This is not a rule for normal work: a code gives its own factors for that.",
        ),
        sources=(DYNAMICS,),
        related=(
            "mechanical/K-1110",
            "mechanical/K-1102",
            "mechanical/K-1105",
            "mechanical/K-1204",
        ),
        formula=_formula,
    )
)
