"""mechanical/Z-4008 — speed of idlers, critical speed of the roller and belt flap."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STRING, TUBE_WHIRL, scope_error

CALC_ID = "mechanical/Z-4008"


def _formula(v, ctx):
    speed, outer = v["belt_speed"], v["roller_diameter"] / 1000.0
    turns = speed / (math.pi * outer)
    margin = v["margin"] or 0.0
    out = {"roller_speed": 60.0 * turns, "roller_frequency": turns}
    if (v["wall"] is None) != (v["roller_span"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the critical speed needs wall and roller_span.", hint="Give both."
        )
    if v["wall"] is not None:
        wall = v["wall"] / 1000.0
        if wall > outer / 2.0 * (1.0 + 1e-12):
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the wall is thicker than the radius.", hint="Check the units."
            )
        inner = max(0.0, outer - 2.0 * wall)
        radius = math.sqrt(outer**2 + inner**2) / 4.0  # radius of gyration
        wave = math.sqrt(1e9 * v["tube_modulus"] / v["tube_density"])
        critical = math.pi / 2.0 / (v["roller_span"] / 1000.0) ** 2 * wave * radius
        out["critical_speed"] = 60.0 * critical
        out["speed_ratio"] = turns / critical
        if turns >= (1.0 - margin) * critical:
            ctx.warn("near_critical", "The roller turns near or above its critical speed.")
    belt = [v[n] for n in ("belt_tension", "line_mass", "idler_spacing")]
    if any(x is not None for x in belt):
        if None in belt:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the belt needs belt_tension, line_mass and idler_spacing.",
                hint="Give all three.",
            )
        tension, mass, spacing = belt
        wave = math.sqrt(1000.0 * tension / mass)
        if speed >= wave:
            raise scope_error(CALC_ID, "the belt runs faster than a wave on it.", "Check tension and mass per length.")
        swing = (wave - speed) * (wave + speed) / (2.0 * wave)
        out["belt_frequency"] = swing / spacing
        out["belt_ratio"] = swing / spacing / turns
        out["spacing_in_tune"] = swing / turns
        if abs(out["belt_ratio"] - 1.0) < margin:
            ctx.warn("belt_flaps", "Belt and rollers swing nearly in time: change the idler spacing or the roller.")
    if v["support_frequency"] is not None:
        out["support_ratio"] = v["support_frequency"] / turns
        if abs(out["support_ratio"] - 1.0) < margin:
            ctx.warn("support_swings", "The support has nearly the frequency of the rollers.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Speed of idlers, critical speed of the roller and belt flap",
        version="1.0.0",
        summary="Turning speed and frequency of idler rollers, the critical speed of the roller tube, and whether the free belt between two idlers or the stringer can swing in time with an unbalanced roller.",
        keywords=(
            "idler speed",
            "roller rpm",
            "critical speed",
            "belt flap",
            "belt vibration",
            "resonance idler spacing",
            "托辊转速",
            "临界转速",
            "输送带振动",
            "带面共振",
            "托辊间距",
        ),
        inputs=(
            Param("belt_speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "roller_diameter",
                "Outer diameter of the roller.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall",
                "Wall of the roller tube.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roller_span",
                "Distance between the bearings of the roller.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_modulus",
                "Elastic modulus of the tube.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_density",
                "Density of the tube.",
                unit="kg/m**3",
                symbol="ρ_t",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_tension",
                "Tension of the belt here.",
                unit="kN",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "line_mass",
                "Mass of belt and load per length.",
                unit="kg/m",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "idler_spacing",
                "Distance between the idler sets.",
                unit="m",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support_frequency",
                "Natural frequency of the stringer or frame.",
                unit="Hz",
                symbol="f_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "margin",
                "Wanted distance from resonance, as a share of the frequency; gives warnings.",
                symbol="r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("roller_speed", "Turning speed of the roller.", "rpm", "n"),
            Output("roller_frequency", "Frequency of an unbalanced roller.", "Hz", "f_r"),
            Output("critical_speed", "Critical speed of the tube.", "rpm", "n_c"),
            Output("speed_ratio", "Turning speed over critical speed.", "1", "n/n_c"),
            Output("belt_frequency", "Lowest frequency of the belt between the idlers.", "Hz", "f_b"),
            Output("belt_ratio", "Belt frequency over roller frequency.", "1", "f_b/f_r"),
            Output("spacing_in_tune", "Idler spacing at which belt and roller swing in time.", "m", "a_0"),
            Output("support_ratio", "Frequency of the support over roller frequency.", "1", "f_s/f_r"),
        ),
        formulas=(
            "n = 60·v/(π·D), f_r = n/60",
            "n_c = 60·(π/(2·l²))·√(E·I/(ρ_t·A))",
            "f_b = (c² − v²)/(2·a·c), c = √(T/m)",
        ),
        assumptions=(
            "The roller excites once per turn.",
            "The tube is uniform and held freely in its bearings; axle and end caps are left out.",
            "The belt behaves like a string: its bending stiffness is left out.",
        ),
        limitations=(
            "A troughed belt is stiffer than a flat one and swings faster: the relation suits the flat return strand best.",
            "Higher orders and the edge of a wide belt are not covered.",
            "The guide values for the greatest idler speed of your roller maker still apply.",
        ),
        sources=(
            STRING,
            TUBE_WHIRL,
        ),
        related=(
            "mechanical/Z-4001",
            "mechanical/Z-2104",
            "mechanical/Z-5303",
        ),
        formula=_formula,
    )
)
