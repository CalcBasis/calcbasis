"""mechanical/C-5304 — Ground slab below several wheels or rack legs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import positive
from ._round_plate import SPRING_THEORY, SpringPlate

CALC_ID = "mechanical/C-5304"
SCOPE = "Theory of thin plates on springs. It is not tied to one code. Regional codes may set other rules."


def _formula(v, ctx):
    h, nu = v["thickness"] / 1000.0, v["poisson_ratio"]
    springs = v["subgrade_modulus"] * 1000.0
    length = (v["elastic_modulus"] * 1e6 * h**3 / (12.0 * (1.0 - nu * nu)) / springs) ** 0.25
    loads = []
    for row in v["loads"]:
        radius = math.sqrt(row["force"] / (math.pi * row["contact_pressure"]))
        if radius > 3.0 * length:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a load covers a circle of {radius:.4g} m, more than 3 stiffness radii.",
                hint="Such a wide load presses the ground almost evenly.",
            )
        loads.append((row["x"], row["y"], row["contact_pressure"], radius, SpringPlate(12.0, radius / length, nu)))

    def at(x: float, y: float) -> tuple[float, float, float]:
        sink = mx = my = twist = 0.0
        for px, py, pressure, _, plate in loads:
            reach = math.hypot(x - px, y - py)
            if reach > 12.0 * length:
                continue
            w, radial, hoop = plate.state(reach / length)
            sink += w * pressure / springs
            size = pressure * length * length
            c, s = ((x - px) / reach, (y - py) / reach) if reach > 0.0 else (1.0, 0.0)
            mx += size * (radial * c * c + hoop * s * s)
            my += size * (radial * s * s + hoop * c * c)
            twist += size * (radial - hoop) * c * s
        return (
            sink,
            (mx + my) / 2.0 + math.hypot((mx - my) / 2.0, twist),
            (mx + my) / 2.0 - math.hypot((mx - my) / 2.0, twist),
        )

    values = [at(x, y) for x, y, *_ in loads]
    worst = max(range(len(loads)), key=lambda i: values[i][1])
    moment = values[worst][1]
    spots = (
        [((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0) for i, a in enumerate(loads) for b in loads[:i]]
        if len(loads) <= 12
        else []
    )
    lifted = min([value[2] for value in values] + [at(*spot)[2] for spot in spots])
    result = {
        "bottom_stress": 6.0 * moment / h**2 / 1000.0,
        "bottom_moment": moment,
        "worst_load": float(worst + 1),
        "top_moment": max(-lifted, 0.0),
        "settlement": 1000.0 * max(value[0] for value in values),
        "ground_pressure": springs * max(value[0] for value in values),
        "stiffness_radius": length,
        "contact_radius": 1000.0 * loads[worst][3],
    }
    strength = v["tension_strength"]
    if strength is not None:
        use = 100.0 * result["bottom_stress"] / strength
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "slab_cracks", f"The tension is {use:.4g} % of the strength: make the slab thicker or spread the loads."
            )
    if loads[worst][3] < h:
        ctx.warn(
            "small_contact",
            "The load stands on a circle smaller than the slab is thick. Thin plate theory then gives too much moment, and punching must be checked (mechanical/C-8606).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ground slab below several wheels or rack legs",
        version="1.0.0",
        summary="Tension in a concrete floor on the ground below a group of wheels or rack legs that stand away from joints and edges, from the theory of thin plates on springs.",
        keywords=(
            "warehouse floor strong enough for a forklift",
            "仓库地坪 承受叉车",
            "slab on grade",
            "industrial floor",
            "wheel load",
            "forklift",
            "rack leg",
            "post load",
            "radius of relative stiffness",
            "floor thickness",
            "Winkler",
            "地坪",
            "地坪板",
            "轮压",
            "叉车",
            "货架支腿",
            "工业地面",
            "文克勒地基",
        ),
        inputs=(
            Param(
                "loads",
                "Wheels or legs that act at the same time.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param("x", "Place along x.", unit="m", symbol="x_i"),
                    Param("y", "Place along y.", unit="m", symbol="y_i"),
                    positive("force", "Load of the wheel or leg.", "kN", "F_i"),
                    positive(
                        "contact_pressure", "Pressure below it: tyre pressure, or load over base plate.", "kPa", "p_i"
                    ),
                ),
            ),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("elastic_modulus", "Elastic modulus of the concrete.", "GPa", "E"),
            positive(
                "subgrade_modulus", "Modulus of subgrade reaction of the ground (C-5001 to C-5003).", "MN/m**3", "k"
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the slab.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="concrete (GB/T 50010, 4.1.8)",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive(
                "tension_strength",
                "Design bending tension strength of the plain concrete, by your code.",
                "MPa",
                "f_t",
                False,
            ),
        ),
        outputs=(
            Output("bottom_stress", "Largest bending tension at the bottom of the slab.", "MPa", "σ_b"),
            Output("utilization", "This tension over the strength.", "percent", "η"),
            Output("bottom_moment", "Largest moment with tension at the bottom, per metre.", "kN*m/m", "M_max"),
            Output("worst_load", "Row of the load below which it acts.", "1", "i_w"),
            Output(
                "top_moment",
                "Largest moment with tension at the top at the loads and half way between them, per metre.",
                "kN*m/m",
                "M_top",
            ),
            Output("settlement", "Largest settlement below a load.", "mm", "w_max"),
            Output("ground_pressure", "Largest ground pressure from the loads.", "kPa", "p_g"),
            Output("stiffness_radius", "Radius of relative stiffness.", "m", "l"),
            Output("contact_radius", "Radius of the circle below the worst load.", "mm", "c_w"),
        ),
        formulas=(
            "l = (E·h³/(12·(1 − ν²)·k))^(1/4), c_i = √(F_i/(π·p_i))",
            "D·∇⁴w + k·w = p_i inside c_i, 0 outside",
            "M_x = Σ (M_r·cos²θ + M_t·sin²θ), M_y = Σ (M_r·sin²θ + M_t·cos²θ)",
            "M_xy = Σ (M_r − M_t)·sinθ·cosθ",
            "M_max = (M_x + M_y)/2 + √(((M_x − M_y)/2)² + M_xy²)",
            "σ_b = 6·M_max/h²",
        ),
        assumptions=(
            "The slab is wide: joints and edges lie more than about 3 stiffness radii from every load.",
            "The loads stand on circles. Turn a square plate into the circle of the same area.",
            "The ground acts as separate springs.",
        ),
        limitations=(
            SCOPE,
            "Near a free edge or a corner the tension is much larger, up to about twice. This solution does not cover it.",
            "Shrinkage, temperature, dynamic factors and repeated loads are not included. Raise the loads or lower the strength for them.",
            "The top moment is only checked at the loads and half way between them.",
        ),
        sources=(SPRING_THEORY,),
        related=(
            "mechanical/C-8606",
            "mechanical/C-5006",
            "mechanical/C-5001",
            "mechanical/C-3301",
        ),
        formula=_formula,
    )
)
