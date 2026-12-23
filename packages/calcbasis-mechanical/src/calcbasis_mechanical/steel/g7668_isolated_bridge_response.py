"""mechanical/G-7668 — displacement and base shear of a seismically isolated bridge, simplified method, after FHWA-NHI-15-004, 9.3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7668"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_G = 9806.65  # mm/s²
_REACH = 254.0  # mm, the printed 10 in
_MOST = 1.7


def _support(row, move, slack):
    """Effective stiffness, isolator displacement and dissipating part of one support."""
    strength, after, below = row["strength"], row["stiffness"], row["support_stiffness"]
    if below == 0.0:
        inner = move
    else:
        inner = max(0.0, (below * move - strength) / (below + after))
    if inner == 0.0:
        return below, 0.0, 0.0
    force = strength + after * inner
    return force / move, inner, strength * max(0.0, inner - slack)


def _formula(v, ctx):
    weight, rows, slack = v["weight"], v["supports"], v["yield_displacement"]
    if sum(row["strength"] for row in rows) == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the isolators have no characteristic strength. No result is returned.",
            hint="Enter the strength of at least one row. Without it the isolators give no damping.",
        )

    def respond(move):
        parts = [_support(row, move, slack) for row in rows]
        stiffness = sum(part[0] for part in parts)
        period = 2.0 * pi * sqrt(weight * 1000.0 / (_G * stiffness * 1000.0))
        if v["damping_method"] == "energy":
            damping = 2.0 * sum(part[2] for part in parts) / (pi * stiffness * move**2)
        else:
            whole = sum(row["strength"] for row in rows)
            damping = 2.0 * whole * max(0.0, 1.0 - slack / move) / (pi * stiffness * move)
        factor = min(_MOST, (damping / 0.05) ** 0.3)
        reach = _REACH * v["spectral_acceleration"] * period / factor if factor > 0.0 else 1e12
        return reach, parts, stiffness, period, damping, factor

    low, high = 1e-3, 1e5
    if respond(high)[0] > high:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the displacement does not settle. No result is returned.",
            hint="Check the units of the stiffness and the strength.",
        )
    for _ in range(200):
        middle = sqrt(low * high)
        if respond(middle)[0] > middle:
            low = middle
        else:
            high = middle
    move = sqrt(low * high)
    _, parts, stiffness, period, damping, factor = respond(move)
    shear = stiffness * move
    forces = [part[0] * move for part in parts]
    after = sum(row["stiffness"] for row in rows)
    out = {
        "displacement": move,
        "base_shear": shear,
        "shear_ratio": shear / weight,
        "effective_period": period,
        "damping_ratio": damping,
        "damping_factor": factor,
        "effective_stiffness": stiffness,
        "largest_support_shear": max(forces),
        "largest_isolator_displacement": max(part[1] for part in parts),
        "restoring_ratio": 0.025 * weight / move / after,
    }
    index = v["support_number"]
    if index is not None:
        number = int(index)
        if number > len(rows):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: support_number is larger than the number of supports. No result is returned.",
                hint="Count the rows of the table from 1.",
            )
        inner = parts[number - 1][1]
        out |= {
            "support_shear": forces[number - 1],
            "isolator_displacement": inner,
            "support_displacement": move - inner,
        }
    if min(part[1] for part in parts) <= slack:
        ctx.warn("isolator_not_yielding", "At least one support is so soft that its isolators do not yield.")
    if damping > 0.30:
        ctx.warn(
            "high_damping", "Damping above 30 %: the factor stops at 1.7. The manual asks for a time history analysis."
        )
    if v["corner_period"] is not None and period <= v["corner_period"]:
        ctx.warn(
            "short_period",
            "The effective period lies on the flat part of the spectrum, where this method does not hold.",
        )
    if out["restoring_ratio"] > 1.0:
        ctx.warn("weak_restoring_force", "The stiffness after yield is below the least value for the restoring force.")
    if 2.0 * pi * sqrt(weight / (_G * after)) > 6.0:
        ctx.warn("long_period", "The period from the stiffness after yield is above 6 s.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic isolated bridge: displacement and base shear (simplified method)",
        version="1.0.0",
        summary="Displacement, effective period, damping and base shear of a bridge on seismic isolators, with the share of each abutment and pier and the flexibility of the substructure.",
        keywords=(
            "seismic isolation bridge simplified method",
            "isolated bridge displacement base shear effective period",
            "isolators on flexible piers",
            "equivalent damping bilinear isolator",
            "隔震桥梁 位移 基底剪力",
            "桥梁 减隔震 简化计算",
            "隔震支座 等效刚度 等效阻尼",
        ),
        inputs=(
            Param("weight", "Weight of the superstructure.", unit="kN", symbol="W", **_POS),
            Param(
                "spectral_acceleration",
                "Design spectral acceleration at a period of 1 s, as a fraction of gravity.",
                unit="1",
                symbol="S_D1",
                hard_max=5.0,
                **_POS,
            ),
            Param(
                "supports",
                "One row for each abutment or pier, with the sum of its isolators.",
                kind="table",
                symbol="n_s",
                fields=(
                    Param(
                        "strength", "Characteristic strength of the isolators.", unit="kN", symbol="Q_d", hard_min=0.0
                    ),
                    Param("stiffness", "Stiffness of the isolators after yield.", unit="kN/mm", symbol="K_d", **_POS),
                    Param(
                        "support_stiffness",
                        "Lateral stiffness of the pier or abutment. Enter 0 for a rigid one.",
                        unit="kN/mm",
                        symbol="K_s",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
            Param(
                "yield_displacement",
                "Yield displacement of the isolators.",
                unit="mm",
                symbol="D_y",
                default=0.0,
                default_reason="Neglected, as in the examples.",
                hard_min=0.0,
            ),
            Param(
                "damping_method",
                "'energy' adds up the energy of each support. 'system' uses the total strength and the displacement of the superstructure, as in the examples, and overstates the damping on soft piers.",
                kind="choice",
                choices=("energy", "system"),
                default="energy",
                default_reason="Holds for soft piers as well.",
            ),
            Param(
                "corner_period",
                "Period where the flat part of the spectrum ends.",
                unit="s",
                symbol="T_S",
                required=False,
                **_POS,
            ),
            Param(
                "support_number",
                "Row of the support to report.",
                unit="1",
                symbol="j",
                whole=True,
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("displacement", "Displacement of the superstructure.", "mm", "D"),
            Output("base_shear", "Total base shear.", "kN", "F"),
            Output("shear_ratio", "Base shear over weight.", "1", "C_s"),
            Output("effective_period", "Effective period.", "s", "T_eff"),
            Output("largest_support_shear", "Largest shear of one support.", "kN", "F_max"),
            Output("largest_isolator_displacement", "Largest displacement across an isolator.", "mm", "D_i,max"),
            Output("support_shear", "Shear of the chosen support.", "kN", "F_j"),
            Output("isolator_displacement", "Displacement across the isolators of the chosen support.", "mm", "D_i"),
            Output("support_displacement", "Displacement of the chosen pier or abutment.", "mm", "D_s"),
            Output("restoring_ratio", "Least stiffness after yield over the present one. At most 1.", "1", "η_r"),
            Output("damping_ratio", "Equivalent damping ratio.", "1", "h", intermediate=True),
            Output("damping_factor", "Damping factor of the spectrum.", "1", "B_L", intermediate=True),
            Output("effective_stiffness", "Effective stiffness of the bridge.", "kN/mm", "K_eff", intermediate=True),
        ),
        formulas=(
            "D_i = (K_s·D − Q_d)/(K_s + K_d); D_i = D for a rigid support",
            "K_j = (Q_d + K_d·D_i)/D; K_eff = Σ K_j",
            "T_eff = 2·π·√(W/(g·K_eff))",
            "h = 2·Σ Q_d·(D_i − D_y)/(π·K_eff·D²) (energy)",
            "h = 2·Σ Q_d·(D − D_y)/(π·K_eff·D²) (system)",
            "B_L = (h/0.05)^0.3 ≤ 1.7",
            "D = 254 mm·S_D1·T_eff/B_L, solved for D",
            "F = K_eff·D; F_j = K_j·D",
            "η_r = 0.025·W/(D·Σ K_d)",
        ),
        assumptions=(
            "The superstructure moves as a rigid body and the bridge has one degree of freedom.",
            "The isolators follow a bilinear loop and the piers stay elastic without damping of their own.",
            "The spectral acceleration falls with 1/T in the range of the isolated bridge.",
        ),
        limitations=(
            "Not for long, strongly curved or skewed bridges, where the supports do not move together.",
            "The mass of the piers and vertical ground motion are left out.",
            "The examples of the manual take the damping factor from an older table. Its values are 1 to 2 % lower than the printed equation, so their displacements are slightly larger.",
            "Isolators must be proven by prototype and production tests, and the design repeated with the lowest and highest probable properties.",
            "The manual follows the 2010 AASHTO guide specification for seismic isolation. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("bridge_seismic", "9.3.1 and 9.4.3", "Equations 9-2 to 9-24, Figure 9-11 and Examples 9-1 and 9-2."),
        ),
        related=(
            "mechanical/G-7669",
            "mechanical/G-7670",
            "mechanical/G-7628",
        ),
        formula=_formula,
    )
)
