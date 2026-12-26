"""mechanical/Z-6404 — chain pull and power of an apron conveyor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import POWER, SIDE_PRESSURE, G

CALC_ID = "mechanical/Z-6404"


def _formula(v, ctx):
    level, lift, chain = v["length"], v["lift"], v["apron_line_mass"]
    if level == 0.0 and lift == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the conveyor has no length.", hint="Give length or lift.")
    skirts = 0.0
    if v["skirt_length"] > 0.0 and v["layer_depth"] > 0.0:
        for name in ("bulk_density", "pressure_ratio", "skirt_friction"):
            if v[name] is None:
                raise CalcError("missing_input", f"{CALC_ID}: the skirts need {name}.", hint="Or leave the skirts out.")
        side = v["pressure_ratio"] * v["bulk_density"] * G * (v["layer_depth"] / 1000.0) ** 2 / 2.0
        skirts = 2.0 * v["skirt_friction"] * side * v["skirt_length"] / 1000.0
    rolling = v["rolling_friction"] * G * level * (v["line_load"] + 2.0 * chain) / 1000.0
    lifting = v["line_load"] * G * lift / 1000.0
    drive = rolling + lifting + skirts + v["feed_force"]
    # the empty run hangs on the head wheel where its weight along the slope exceeds its friction
    hanging = max(0.0, chain * G * (lift - v["rolling_friction"] * level) / 1000.0)
    if drive < 0.0:
        ctx.warn(
            "drives_itself", "The load drives the conveyor: it needs a brake, and the friction is on the safe side."
        )
    tight = v["low_tension"] + max(0.0, drive) + hanging
    return {
        "chain_pull": tight,
        "drive_force": drive,
        "friction_force": rolling,
        "lift_force": lifting,
        "skirt_force": skirts,
        "strand_pull": tight / v["strands"],
        "motor_power": max(0.0, drive) * v["speed"] / 60.0 / v["efficiency"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Chain pull and power of an apron conveyor",
        version="1.0.0",
        summary="Pull of the chains of an apron or slat conveyor from rolling friction of both runs, lift, friction along fixed skirts and the feed, with the power and the pull per strand.",
        keywords=(
            "apron conveyor chain pull",
            "slat conveyor power",
            "skirt friction",
            "chain tension",
            "板式输送机牵引力",
            "链板输送机功率",
            "裙板摩擦",
            "链条拉力",
            "输送链张力",
        ),
        inputs=(
            Param("length", "Level length of the conveyor.", unit="m", symbol="L_h", hard_min=0.0),
            Param(
                "lift",
                "Height raised, negative downhill.",
                unit="m",
                symbol="H",
                required=False,
                default=0.0,
                default_reason="level conveyor",
            ),
            Param("line_load", "Material per metre.", unit="kg/m", symbol="m_G", hard_min=0.0),
            Param(
                "apron_line_mass",
                "Mass of pans and chains per metre of one run.",
                unit="kg/m",
                symbol="m_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rolling_friction",
                "Friction factor of the rollers on their tracks, or of the chain if it slides.",
                symbol="μ_r",
                hard_min=0.0,
            ),
            Param("speed", "Speed.", unit="m/min", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "layer_depth",
                "Depth of the material along the fixed skirts.",
                unit="mm",
                symbol="h",
                required=False,
                default=0.0,
                default_reason="no fixed skirts",
                hard_min=0.0,
            ),
            Param(
                "skirt_length",
                "Length of the fixed skirts.",
                unit="m",
                symbol="L_s",
                required=False,
                default=0.0,
                default_reason="no fixed skirts",
                hard_min=0.0,
            ),
            Param(
                "bulk_density",
                "Bulk density, for the skirts.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_ratio",
                "Side pressure over vertical pressure in the material.",
                symbol="K",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
            Param(
                "skirt_friction",
                "Friction between material and skirts.",
                symbol="μ_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
            Param(
                "feed_force",
                "Other force, for example to shear the material out of a hopper.",
                unit="kN",
                symbol="F_x",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "low_tension",
                "Tension left in the slack chains.",
                unit="kN",
                symbol="F_0",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "strands",
                "Strands of chain.",
                symbol="z",
                required=False,
                default=2,
                default_reason="usual",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("chain_pull", "Largest pull of all strands together, on the tight side.", "kN", "F_c"),
            Output("drive_force", "Force of the drive.", "kN", "F_u"),
            Output("friction_force", "Rolling friction of both runs.", "kN", "F_r"),
            Output("lift_force", "Weight of the material along the slope.", "kN", "F_H"),
            Output("skirt_force", "Friction along both skirts.", "kN", "F_s"),
            Output("strand_pull", "Pull of one strand, evenly shared.", "kN", "F_1"),
            Output("motor_power", "Power of the motor, 0 if the conveyor drives itself.", "kW", "P"),
        ),
        formulas=(
            "F_r = μ_r·g·L_h·(m_G + 2·m_a), F_H = m_G·g·H",
            "F_s = 2·μ_s·K·ρ·g·h²/2·L_s",
            "F_u = F_r + F_H + F_s + F_x, P = F_u·v/(60·η)",
            "F_c = F_0 + F_u + max(0, m_a·g·(H − μ_r·L_h)), F_1 = F_c/z",
        ),
        assumptions=(
            "The drive is at the upper end.",
            "The friction factor is the same for both runs, and the slope is even.",
            "The side pressure grows evenly with the depth.",
        ),
        limitations=(
            "Friction factor, pressure ratio and skirt friction are inputs; no values are suggested here.",
            "For wide or uneven loads one strand can carry more than its share.",
            "Under a full hopper the force to shear the material out can be the largest part: add it as feed_force.",
            "Chain load from the polygon effect and from the start is not included.",
        ),
        sources=(
            SIDE_PRESSURE,
            POWER,
        ),
        related=(
            "mechanical/Z-6401",
            "mechanical/Z-6301",
            "mechanical/M-6313",
            "mechanical/M-6311",
        ),
        formula=_formula,
    )
)
