"""mechanical/Z-7202 — pull, power and slip of a belt feeder below a hopper."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FEEDER_LOADS, G, scope_error

CALC_ID = "mechanical/Z-7202"


def _formula(v, ctx):
    slope, release = math.radians(v["incline"]), math.radians(v["release_angle"])
    inner = math.sin(math.radians(v["internal_friction_angle"]))
    shear = (inner * math.cos(release) - math.sin(release)) / (
        math.cos(slope + release) + inner * math.sin(slope + release)
    )
    if shear <= 0.0:
        raise scope_error(
            CALC_ID, "with this release angle the material leaves without any pull.", "Check both angles."
        )
    width, depth, front = v["width"] / 1000.0, v["outlet_depth"] / 1000.0, v["extended_depth"] / 1000.0
    unit = v["bulk_density"] * G / 1000.0  # kN/m³
    below, ahead = unit * width * v["outlet_length"] * depth, unit * width * v["extended_length"] * front
    belt = G * v["belt_mass"] * v["belt_length"] / 1000.0
    lift = (below + ahead) * math.sin(slope)
    # the front part carries the whole flow at belt speed
    moving = front if front > 0.0 else depth
    push = v["bulk_density"] * width * moving * v["speed"] ** 2 / 1000.0

    def pull(load: float) -> tuple[float, float, float]:
        normal = load * math.cos(slope)
        skirt = (2.0 * normal + below) * depth / width + unit * v["extended_length"] * front**2
        rest = normal + (below + ahead + belt) * math.cos(slope)
        return shear * load, v["skirt_friction"] * v["pressure_ratio"] * skirt, v["idler_friction"] * rest

    force, skirt, support = pull(v["feeder_load"])
    total = force + skirt + support + lift + push
    needed = (force + skirt + lift + push) / (v["feeder_load"] * math.cos(slope) + (below + ahead) * math.cos(slope))
    out = {
        "belt_pull": total,
        "shear_force": force,
        "skirt_force": skirt,
        "slope_force": lift,
        "support_force": support,
        "acceleration_force": push,
        "power": total * v["speed"] / v["efficiency"],
        "shear_factor": shear,
        "needed_belt_friction": needed,
    }
    if v["start_load"] is not None:
        first = sum(pull(v["start_load"])) + lift + push
        out["start_pull"] = first
        out["start_power"] = first * v["speed"] / 2.0 / v["efficiency"]
    if v["speed"] > 0.5:
        ctx.warn("fast_feeder", "Belt and apron feeders should not run faster than about 0.5 m/s.")
    if depth > width or front > width:
        ctx.warn("deep_layer", "The layer is deeper than wide: skirt friction gets high and slip more likely.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pull, power and slip of a belt feeder below a hopper",
        version="1.0.0",
        summary="Force to shear the material out of a hopper with a belt or apron feeder, skirt friction, idler friction and lift, the drive power, and the friction between belt and material that prevents slip.",
        keywords=(
            "belt feeder power",
            "feeder pull",
            "shear force hopper",
            "skirt friction",
            "belt slip",
            "给料机功率",
            "给料机牵引力",
            "剪切力",
            "裙板摩擦",
            "打滑",
        ),
        inputs=(
            Param(
                "feeder_load",
                "Vertical load of the hopper on the feeder in flow.",
                unit="kN",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_load",
                "Vertical load after the first filling, for the start.",
                unit="kN",
                symbol="Q_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "internal_friction_angle",
                "Effective angle of internal friction.",
                unit="deg",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=80.0,
            ),
            Param(
                "release_angle",
                "Rise of the shear plane along the outlet, from the opening.",
                unit="deg",
                symbol="ψ",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "incline",
                "Slope of the feeder; positive where it climbs.",
                unit="deg",
                symbol="θ",
                required=False,
                default=0.0,
                default_reason="level feeder",
                hard_max=25.0,
                hard_min=-20.0,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width between the skirts.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "outlet_length",
                "Length of the hopper outlet along the feeder.",
                unit="m",
                symbol="L_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_depth",
                "Mean depth of material against the skirts below the hopper.",
                unit="mm",
                symbol="y_h",
                hard_min=0.0,
            ),
            Param(
                "extended_length",
                "Length of the skirts in front of the hopper.",
                unit="m",
                symbol="L_e",
                required=False,
                default=0.0,
                default_reason="no longer skirts",
                hard_min=0.0,
            ),
            Param(
                "extended_depth",
                "Depth of material in this part.",
                unit="mm",
                symbol="y_e",
                required=False,
                default=0.0,
                default_reason="no longer skirts",
                hard_min=0.0,
            ),
            Param(
                "skirt_friction",
                "Friction factor between material and skirts.",
                symbol="μ_s",
                hard_min=0.0,
                hard_max=1.5,
            ),
            Param(
                "pressure_ratio",
                "Side pressure over vertical pressure at the skirts; 0.4 at rest up to 1.0 in steady flow.",
                symbol="K_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "idler_friction",
                "Friction factor of the belt on its supports.",
                symbol="μ_b",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "belt_mass",
                "Mass of the belt or apron per metre.",
                unit="kg/m",
                symbol="m_G",
                required=False,
                default=0.0,
                default_reason="belt neglected",
                hard_min=0.0,
            ),
            Param(
                "belt_length",
                "Whole length of the belt, both runs.",
                unit="m",
                symbol="L_B",
                required=False,
                default=0.0,
                default_reason="belt neglected",
                hard_min=0.0,
            ),
            Param(
                "speed",
                "Speed of the belt.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="power at the drive pulley",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("belt_pull", "Whole pull in steady flow.", "kN", "F"),
            Output("shear_force", "Force to shear the material at the outlet.", "kN", "F_s"),
            Output("skirt_force", "Friction on the skirts.", "kN", "F_k"),
            Output("slope_force", "Lift of the material on the feeder.", "kN", "F_h"),
            Output("support_force", "Friction of belt and load on the supports.", "kN", "F_b"),
            Output("acceleration_force", "Force to bring the material up to speed.", "kN", "F_a"),
            Output("power", "Drive power in steady flow.", "kW", "P"),
            Output("start_pull", "Whole pull for the first start.", "kN", "F_i"),
            Output("start_power", "Drive power for the first start, at half the speed.", "kW", "P_i"),
            Output("shear_factor", "Shear force over feeder load.", "1", "μ_E"),
            Output(
                "needed_belt_friction", "Least friction factor between belt and material without slip.", "1", "μ_min"
            ),
        ),
        formulas=(
            "μ_E = (sin δ·cos ψ − sin ψ)/(cos(θ + ψ) + sin δ·sin(θ + ψ)), F_s = μ_E·Q",
            "F_k = μ_s·K_v·((2·N + W)·y_h/B + ρ·g·L_e·y_e²), N = Q·cos θ",
            "F_h = (W + W_e)·sin θ, F_b = μ_b·(N + (W + W_e + g·m_G·L_B)·cos θ)",
            "P = F·v/η, μ_min = (F_s + F_k + F_h + F_a)/(N + (W + W_e)·cos θ)",
        ),
        assumptions=(
            "The material shears in a plane that rises by the release angle; friction on the end wall is neglected, on the safe side.",
            "Pressure on the skirts grows evenly with depth.",
        ),
        limitations=(
            "Pressure ratio and friction factors must come from tests; the range of the pressure ratio is the one Roberts gives.",
            "Seals, cleaners and bearings of the pulleys are not counted.",
        ),
        sources=(FEEDER_LOADS,),
        related=(
            "mechanical/Z-7201",
            "mechanical/Z-7106",
            "mechanical/Z-2201",
        ),
        formula=_formula,
    )
)
