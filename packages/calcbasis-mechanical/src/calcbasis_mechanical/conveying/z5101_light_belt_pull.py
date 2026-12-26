"""mechanical/Z-5101 — effective pull, belt check and power of a light conveyor belt."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LIGHT_BELT_PULL, G, scope_error

CALC_ID = "mechanical/Z-5101"


def _formula(v, ctx):
    kind, bed, roll = v["support"], v["bed_friction"], v["roller_friction"]
    needed = {
        "rollers": ("roller_friction",),
        "slider_bed": ("bed_friction", "roller_friction"),
        "two_beds": ("bed_friction",),
    }
    for name in needed[kind]:
        if v[name] is None:
            raise CalcError("missing_input", f"{CALC_ID}: this support needs {name}.", hint="See the belt data sheet.")
    goods, belt, turning = v["goods_mass"], v["belt_mass"], v["roller_mass"]
    if kind == "rollers":
        drag = roll * (goods + belt + turning)
    elif kind == "slider_bed":
        drag = bed * (goods + belt / 2.0) + roll * (belt / 2.0 + turning)
    else:
        if v["slope"] != 0.0:
            raise scope_error(CALC_ID, "the guide gives two beds only for level conveyors.", "Set the slope to zero.")
        drag = bed * (goods + belt)
    pull = G * (drag + v["goods_friction"] * goods + goods * math.sin(math.radians(v["slope"])))
    strength = v["allowed_elongation"] * v["relaxed_modulus"]
    out = {"effective_pull": pull, "strength": strength, "drum_power": pull * v["speed"] / 1000.0}
    if pull <= 0.0:
        ctx.warn("goods_drive", "The goods drive the belt: the drive must brake, and this belt check does not apply.")
        return out
    first = v["pull_factor"] * pull
    if v["pull_factor"] < 1.0:
        raise scope_error(
            CALC_ID, "C1 below 1 leaves no pull on the slack side.", "Take C1 from the table of the maker."
        )
    out["greatest_pull"] = first
    out["least_pull"] = first - pull
    out["pull_per_width"] = first / v["belt_width"]
    out["utilization"] = first / v["belt_width"] / strength
    if v["drum_factor"] is not None:
        out["drum_diameter"] = 180.0 * pull * v["drum_factor"] / (v["belt_width"] * v["wrap"])
    if v["efficiency"] is not None:
        out["motor_power"] = out["drum_power"] / v["efficiency"]
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("belt_too_weak", "The pull per width is above the strength: take a stronger or wider belt.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective pull, belt check and power of a light conveyor belt",
        version="1.0.0",
        summary="Effective pull of a thin fabric belt that slides on a bed or runs on rollers, level, sloping or with stopped goods, with the greatest belt pull against the strength of the belt, the least drive drum and the motor power.",
        keywords=(
            "light conveyor belt",
            "slider bed",
            "effective pull",
            "fabric belt",
            "k1% value",
            "drive drum diameter",
            "accumulated goods",
            "轻型输送带",
            "滑板",
            "有效拉力",
            "带型选择",
            "工业皮带",
            "传动滚筒直径",
        ),
        inputs=(
            Param(
                "support",
                "What carries the belt: rollers, a slider bed under the upper strand, or beds under both strands that both carry goods.",
                kind="choice",
                choices=("rollers", "slider_bed", "two_beds"),
            ),
            Param(
                "goods_mass",
                "Mass of the goods on the belt; for two beds on both strands together.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_mass", "Mass of the whole belt.", unit="kg", symbol="m_B", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "roller_mass",
                "Mass of all rotating rollers and drums without the drive drum.",
                unit="kg",
                symbol="m_R",
                hard_min=0.0,
            ),
            Param(
                "slope",
                "Slope, positive uphill.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "bed_friction",
                "Friction factor between belt and bed.",
                symbol="μ_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "roller_friction",
                "Friction factor of the belt on rollers.",
                symbol="μ_R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "goods_friction",
                "Friction factor between belt and stopped goods.",
                symbol="μ_ST",
                required=False,
                default=0.0,
                default_reason="goods are not stopped",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="b_0", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pull_factor",
                "Factor C1 of the maker for coating, drum surface and wrap.",
                symbol="C_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "relaxed_modulus",
                "Relaxed belt pull per width at 1 % elongation, from the data sheet.",
                unit="N/mm",
                symbol="k_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_elongation",
                "Greatest elongation in service from the data sheet, in percent.",
                symbol="ε_max",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "drum_factor",
                "Factor C3 of the maker for the drive drum, in mm·mm/N.",
                symbol="C_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wrap",
                "Wrap at the drive drum.",
                unit="deg",
                symbol="β",
                required=False,
                default=180.0,
                default_reason="half turn",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("effective_pull", "Effective pull; negative if the goods drive the belt.", "N", "F_U"),
            Output("greatest_pull", "Greatest belt pull at the drive drum.", "N", "F_1"),
            Output("least_pull", "Least belt pull at the drive drum.", "N", "F_2"),
            Output("pull_per_width", "Greatest pull per width.", "N/mm", "p_1"),
            Output("strength", "Pull per width that the belt may take.", "N/mm", "C_2"),
            Output("utilization", "Pull per width over this value.", "1", "u"),
            Output("drum_diameter", "Least diameter of the drive drum.", "mm", "d_A"),
            Output("drum_power", "Power at the drive drum.", "kW", "P_A"),
            Output("motor_power", "Power that the motor must give.", "kW", "P_M"),
        ),
        formulas=(
            "F_U = μ_R·g·(m + m_B + m_R) + g·m·sin α on rollers",
            "F_U = μ_T·g·(m + m_B/2) + μ_R·g·(m_B/2 + m_R) + μ_ST·g·m + g·m·sin α on a bed",
            "F_U = μ_T·g·(m + m_B) on two beds",
            "F_1 = C_1·F_U, F_1/b_0 ≤ C_2 = ε_max·k_1",
            "d_A = 180·F_U·C_3/(b_0·β), P_A = F_U·v/1000, P_M = P_A/η",
        ),
        assumptions=(
            "The goods lie evenly on the belt.",
            "Friction holds for used, slightly dirty surfaces if the values of the guide are taken.",
        ),
        limitations=(
            "Friction, C1, C3 and strength belong to one belt type: take them from the maker of your belt.",
            "Knife edges, turns with many rollers and carrying rollers under a sliding belt are not covered by the guide.",
            "A perforated belt has less width that carries: reduce it.",
        ),
        sources=(LIGHT_BELT_PULL,),
        related=(
            "mechanical/Z-5105",
            "mechanical/Z-5106",
            "mechanical/Z-5108",
            "mechanical/Z-5201",
            "mechanical/Z-5303",
        ),
        formula=_formula,
    )
)
