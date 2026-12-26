"""mechanical/Z-6109 — critical speed and lifting speed of a vertical screw conveyor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import VERTICAL_SCREW, G, bisect, scope_error

CALC_ID = "mechanical/Z-6109"


def _formula(v, ctx):
    radius = v["screw_diameter"] / 2000.0
    if v["shaft_diameter"] >= v["screw_diameter"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the shaft is not thinner than the screw.", hint="Check both.")
    if (v["filling"] is None) != (v["bulk_density"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: the flow needs filling and bulk_density.", hint="Give both.")
    rise = math.atan(v["pitch"] / (math.pi * v["screw_diameter"]))
    push = rise + math.atan(v["flight_friction"])
    if push >= math.radians(89.9):
        raise scope_error(CALC_ID, "the flight is too steep and rough: the material jams.", "Take a shorter pitch.")
    critical = math.sqrt(G * math.tan(push) / (v["wall_friction"] * radius))
    omega = v["speed"] * math.pi / 30.0
    out = {
        "critical_speed": critical * 30.0 / math.pi,
        "speed_ratio": omega / critical,
        "helix_angle": math.degrees(rise),
    }
    if omega <= critical:
        ctx.warn("no_lift", "The screw is below its critical speed: the material turns with it and does not rise.")
        out |= {"material_speed": v["speed"], "lifting_speed": 0.0, "lift_share": 0.0, "path_angle": 0.0}
    else:

        def balance(turn):  # friction at the casing less what the lift needs, over the weight
            path = math.atan((omega - turn) * math.tan(rise) / turn)
            return v["wall_friction"] * turn**2 * radius / G * math.cos(path + push) - math.sin(push)

        # below this turning speed the path is too steep for any lift
        tan_most = math.tan(math.pi / 2.0 - push)
        least = omega * math.tan(rise) / (math.tan(rise) + tan_most)
        turn = bisect(balance, least, omega)
        out["material_speed"] = turn * 30.0 / math.pi
        out["lifting_speed"] = (omega - turn) * radius * math.tan(rise)
        out["lift_share"] = 1.0 - turn / omega
        out["path_angle"] = math.degrees(math.atan(out["lifting_speed"] / (turn * radius)))
    if v["filling"] is not None:
        area = math.pi * (radius**2 - (v["shaft_diameter"] / 2000.0) ** 2)
        out["mass_flow"] = 3.6 * v["filling"] * v["bulk_density"] * out["lifting_speed"] * area
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical speed and lifting speed of a vertical screw conveyor",
        version="1.0.0",
        summary="Speed below which a vertical screw only turns its material round, and the speed at which the material rises above it, from the balance of a particle at the casing, with the flow for a given filling.",
        keywords=(
            "vertical screw conveyor",
            "critical speed",
            "lifting speed",
            "screw elevator",
            "casing friction",
            "垂直螺旋",
            "临界转速",
            "提升速度",
            "立式螺旋",
            "螺旋提升机",
        ),
        inputs=(
            Param(
                "screw_diameter", "Diameter of the screw.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("pitch", "Pitch of the screw.", unit="mm", symbol="S", hard_min=0.0, hard_min_exclusive=True),
            Param("shaft_diameter", "Diameter of the shaft.", unit="mm", symbol="d", hard_min=0.0),
            Param(
                "wall_friction",
                "Friction of the material on the casing.",
                symbol="μ_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "flight_friction", "Friction of the material on the flight.", symbol="μ_s", hard_min=0.0, hard_max=2.0
            ),
            Param("speed", "Speed of the screw.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "filling",
                "Share of the free cross section that is filled.",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "bulk_density",
                "Bulk density of the material.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("critical_speed", "Speed below which nothing rises.", "rpm", "n_c"),
            Output("speed_ratio", "Speed over critical speed.", "1", "n_r"),
            Output("material_speed", "Speed at which the material turns with the screw.", "rpm", "n_m"),
            Output("lifting_speed", "Rising speed of the material.", "m/s", "v_z"),
            Output("lift_share", "Rising speed over that of a nut that cannot turn.", "1", "η_v"),
            Output("helix_angle", "Slope of the flight at its outer edge.", "deg", "α"),
            Output("path_angle", "Slope of the path of the material.", "deg", "θ"),
            Output("mass_flow", "Flow of material.", "t/h", "Q"),
        ),
        formulas=(
            "tan α = S/(π·D), tan ρ_s = μ_s",
            "n_c = (30/π)·√(2·g·tan(α + ρ_s)/(μ_w·D))",
            "μ_w·ω_m²·D/(2·g) = sin(α + ρ_s)/cos(θ + α + ρ_s)",
            "v_z = (ω − ω_m)·S/(2·π), tan θ = 2·v_z/(ω_m·D)",
            "Q = 3.6·φ·ρ·v_z·π·(D² − d²)/4",
        ),
        assumptions=(
            "All material moves like a particle at the outer edge of the flight, pressed to the casing by its rotation.",
            "The motion is steady, and the material is free flowing.",
        ),
        limitations=(
            "Material nearer to the shaft rises more slowly, and the material leans on itself: the real flow is lower at high filling.",
            "Feeding needs its own force: many vertical screws are limited by the inlet, not by this speed.",
        ),
        sources=(VERTICAL_SCREW,),
        related=(
            "mechanical/Z-6001",
            "mechanical/Z-6101",
        ),
        formula=_formula,
    )
)
