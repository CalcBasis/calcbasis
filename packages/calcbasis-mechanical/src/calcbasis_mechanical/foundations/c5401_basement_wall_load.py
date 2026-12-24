"""mechanical/C-5401 — Earth and water pressure on a basement wall with its moments."""

from __future__ import annotations

import itertools

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, not_negative, positive, zero

CALC_ID = "mechanical/C-5401"
SCOPE = "For a wall that does not move. The earth presses with its pressure at rest (GB 50007-2011, 9.3)."
GAUSS = (
    (-0.8611363115940526, 0.3478548451374538),
    (-0.3399810435848563, 0.6521451548625461),
    (0.3399810435848563, 0.6521451548625461),
    (0.8611363115940526, 0.3478548451374538),
)


def _formula(v, ctx):
    height, cover, k0 = v["height"], v["top_depth"], v["rest_coefficient"]
    water, gamma, wet = v["water_depth"], v["unit_weight"], v["buoyant_unit_weight"]
    if (water is None) != (wet is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give water_depth and buoyant_unit_weight together.",
            hint="Leave both out when there is no ground water above the base of the wall.",
        )
    earth_factor, water_factor, load_factor = v["earth_factor"], v["water_factor"], v["surcharge_factor"]

    def pressure(x: float) -> float:
        depth = cover + x
        below = max(depth - water, 0.0) if water is not None else 0.0
        soil = gamma * (depth - below) + (wet * below if below else 0.0)
        return k0 * (earth_factor * soil + load_factor * v["surcharge"]) + water_factor * 10.0 * below

    marks = [0.0, height]
    if water is not None and cover < water < cover + height:
        marks.insert(1, water - cover)

    def total(weight, end: float) -> float:
        """Integral of pressure times a cubic from the top of the wall down to end; exact."""
        found = 0.0
        for a, b in itertools.pairwise(marks):
            b = min(b, end)
            if b > a:
                found += (
                    (b - a)
                    / 2.0
                    * sum(
                        w * pressure((a + b) / 2.0 + t * (b - a) / 2.0) * weight((a + b) / 2.0 + t * (b - a) / 2.0)
                        for t, w in GAUSS
                    )
                )
        return found

    h, held = height, v["support"]
    force = total(lambda x: 1.0, h)
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: nothing presses on the wall.",
            hint="Check the unit weight and rest_coefficient.",
        )
    free_base = total(lambda x: h - x, h)  # moment of the load about the base
    top_moment = base_moment = 0.0
    if held == "cantilever":
        base_moment = free_base
    elif held == "propped":
        base_moment = total(lambda x: x * (h * h - x * x) / (2.0 * h * h), h)
    elif held == "clamped":
        base_moment = total(lambda x: x * x * (h - x) / (h * h), h)
        top_moment = total(lambda x: x * (h - x) ** 2 / (h * h), h)
    top_force = 0.0 if held == "cantilever" else (free_base - base_moment + top_moment) / h
    span_moment, place = 0.0, None
    if held != "cantilever":
        low, high = 0.0, h
        for _ in range(100):
            mid = (low + high) / 2.0
            low, high = (mid, high) if total(lambda x: 1.0, mid) < top_force else (low, mid)
        place = (low + high) / 2.0
        span_moment = top_force * place - top_moment - total(lambda x: place - x, place)
    result = {
        "top_pressure": pressure(0.0),
        "base_pressure": pressure(h),
        "total_force": force,
        "force_height": free_base / force,
        "base_moment": base_moment,
        "base_shear": force - top_force,
        "top_force": top_force,
        "span_moment": span_moment,
        "top_moment": top_moment,
    }
    if place is not None:
        result["span_moment_depth"] = place
    if water is not None:
        result["water_pressure"] = water_factor * 10.0 * max(cover + h - water, 0.0)
    if held == "cantilever":
        ctx.warn(
            "wall_moves",
            "A wall that is free at the top moves outwards, so the pressure falls below the one at rest. This result is on the safe side.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Earth and water pressure on a basement wall with its moments",
        version="1.0.0",
        summary="Pressure of earth at rest, ground water and a load on the surface on a basement wall, and the moments, shear and support forces of a one-metre strip that is held at the base and, if you like, at the top.",
        keywords=(
            "basement wall",
            "earth pressure at rest",
            "water pressure",
            "surcharge",
            "propped wall",
            "retaining wall moment",
            "地下室外墙",
            "静止土压力",
            "水压力",
            "地面超载",
            "挡土墙弯矩",
            "侧压力",
        ),
        inputs=(
            Param(
                "support",
                "propped: fixed at the base and held by the floor at the top. pinned: held at both ends but free to turn. clamped: fixed at both ends. cantilever: fixed at the base, free at the top.",
                kind="choice",
                choices=("propped", "pinned", "clamped", "cantilever"),
                default="propped",
                default_reason="a wall on a stiff raft with a thin floor at its top",
            ),
            positive("height", "Height of the wall between its supports.", "m", "H"),
            zero(
                "top_depth",
                "Depth of the top of the wall below the ground surface.",
                "m",
                "d_t",
                "the wall reaches up to the ground surface",
            ),
            positive("unit_weight", "Unit weight of the soil above the ground water.", "kN/m**3", "γ"),
            not_negative("water_depth", "Depth of the highest ground water below the surface.", "m", "d_w", False),
            positive(
                "buoyant_unit_weight",
                "Unit weight of the soil below the ground water, less buoyancy.",
                "kN/m**3",
                "γ'",
                False,
            ),
            Param(
                "rest_coefficient",
                "Coefficient of earth pressure at rest, best from a test. GB 50007 gives 0.2 to 0.4 for hard soil, 0.4 to 0.5 for stiff clay and sand, 0.5 to 0.6 for plastic, 0.6 to 0.75 for soft and 0.75 to 0.8 for fluid clay.",
                unit="1",
                symbol="K_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.2,
                soft_max=0.8,
                range_reason="range of GB 50007 for normal soils",
            ),
            zero("surcharge", "Load on the ground surface.", "kPa", "q", "no load on the ground"),
            Param(
                "earth_factor",
                "Partial factor of the earth pressure.",
                unit="1",
                symbol="γ_E",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="characteristic loads; give a factor for the strength check",
            ),
            Param(
                "water_factor",
                "Partial factor of the water pressure.",
                unit="1",
                symbol="γ_W",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="characteristic loads; give a factor for the strength check",
            ),
            Param(
                "surcharge_factor",
                "Partial factor of the load on the ground.",
                unit="1",
                symbol="γ_Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="characteristic loads; give a factor for the strength check",
            ),
        ),
        outputs=(
            Output("base_moment", "Moment at the base: tension on the side of the soil.", "kN*m/m", "M_B"),
            Output("span_moment", "Largest moment in the wall: tension on the inside.", "kN*m/m", "M_m"),
            Output("top_moment", "Moment at a clamped top: tension on the side of the soil.", "kN*m/m", "M_T"),
            Output("base_shear", "Force at the base support.", "kN/m", "V_B"),
            Output("top_force", "Force on the floor at the top.", "kN/m", "V_T"),
            Output("span_moment_depth", "Place of the largest moment below the top of the wall.", "m", "x_m"),
            Output("top_pressure", "Pressure at the top of the wall.", "kPa", "p_T"),
            Output("base_pressure", "Pressure at the base of the wall.", "kPa", "p_B"),
            Output("water_pressure", "Part of it from the water.", "kPa", "p_w"),
            Output("total_force", "All pressure on the wall.", "kN/m", "E"),
            Output("force_height", "Height of its resultant above the base.", "m", "z_E"),
        ),
        formulas=(
            "p(x) = K_0·(γ_E·(γ·z + γ'·z_w) + γ_Q·q) + γ_W·γ_w·z_w",
            "z above and z_w below the water at the depth d_t + x, γ_w = 10 kN/m³",
            "E = ∫ p dx, z_E = ∫ p·(H − x) dx/E",
            "propped: M_B = ∫ p·x·(H² − x²)/(2·H²) dx, M_T = 0",
            "clamped: M_B = ∫ p·x²·(H − x)/H² dx, M_T = ∫ p·x·(H − x)²/H² dx",
            "cantilever: M_B = ∫ p·(H − x) dx, V_T = 0",
            "V_T = (∫ p·(H − x) dx − M_B + M_T)/H, V_B = E − V_T",
            "M_m = V_T·x_m − M_T − ∫ p·(x_m − x) dx, ∫ p dx = V_T up to x_m",
        ),
        assumptions=(
            "The wall does not move, so the earth presses with its pressure at rest.",
            "The strip bends only up and down; its stiffness is the same everywhere.",
            "Earth and water press separately, which GB 50007 advises for sand.",
        ),
        limitations=(
            SCOPE,
            "For clay GB 50007 also allows earth and water in one pressure with the saturated unit weight. That is not done here.",
            "Pressure from compacting the fill, from traffic close to the wall and from an earthquake is not included.",
            "A wall between close cross walls also bends sideways, see mechanical/C-5402.",
        ),
        sources=(
            gb50007(
                "9.3.2, 9.3.3 with Table 21 of the commentary",
                "Earth pressure at rest, water pressure on its own, and coefficients.",
            ),
        ),
        related=(
            "mechanical/C-5402",
            "mechanical/C-5403",
            "mechanical/L-1301",
            "mechanical/L-1302",
        ),
        formula=_formula,
    )
)
