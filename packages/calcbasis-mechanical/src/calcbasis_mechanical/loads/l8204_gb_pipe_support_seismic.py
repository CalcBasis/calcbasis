"""mechanical/L-8204 — seismic action on pipe supports, GB 50191-2012 17.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb50191 import ALPHA_MAX, CURVE, curve_value, gb50191

CALC_ID = "mechanical/L-8204"

G = 9.81


def _formula(v, ctx):
    rows = v["pipe_levels"]
    heights = [r["height"] for r in rows]
    if any(b <= a for a, b in zip(heights[:-1], heights[1:], strict=True)):
        raise CalcError("invalid_value", f"{CALC_ID}: pipe levels must rise from the bottom upwards.", hint="List the lowest pipe level first.")  # fmt: skip
    top = heights[-1]
    weight = sum(r["weight"] * (r["height"] / top) ** 2 for r in rows)

    def action(k):
        period = 2.0 * math.pi * math.sqrt(weight / (G * k))
        if period > 7.0:
            raise CalcError("out_of_scope", f"{CALC_ID}: the period is above 7 s, where the response curve ends.", hint="Check the stiffness of the supports.")  # fmt: skip
        return period, curve_value(period, v["characteristic_period"], v["alpha_max"], v["damping_ratio"], ctx)

    stiffness, sharing = v["total_stiffness"], v["total_stiffness"]
    period, alpha = action(stiffness)
    out = {}
    if v["sliding_stiffness"] is not None:
        kd, gd = v["sliding_stiffness"], v["sliding_weight"]
        if v["direction"] != "longitudinal":
            raise CalcError("conflicting_inputs", f"{CALC_ID}: pipes slide in the longitudinal direction only.", hint="Leave sliding_stiffness out for the transverse direction.")  # fmt: skip
        if gd is None:
            raise CalcError("missing_input", f"{CALC_ID}: sliding_stiffness needs sliding_weight.", hint="Gravity load on the rigid movable supports.")  # fmt: skip
        if kd > stiffness:
            raise CalcError("invalid_value", f"{CALC_ID}: sliding_stiffness is part of total_stiffness.", hint="Give the stiffness of all supports of the unit in total_stiffness.")  # fmt: skip
        all_movable = v["movable_weight"] or gd
        ratio = alpha * weight * kd / (all_movable * stiffness * v["friction"])
        out["sliding_ratio"] = ratio
        if ratio >= 0.5:
            if v["friction"] != 0.3:
                raise CalcError("out_of_scope", f"{CALC_ID}: the equivalent stiffness after sliding holds for a friction coefficient of 0.3.", hint="Use 0.3, or a time history analysis with friction (17.2.9).")  # fmt: skip
            equivalent = min(28.41 * gd / top, kd)
            sharing = stiffness - kd
            stiffness = sharing + equivalent
            period, alpha = action(stiffness)
            out["equivalent_stiffness"] = equivalent
            ctx.warn(
                "pipes_slide",
                "The pipes slide on the rigid movable supports; the period uses the equivalent stiffness (17.2.8, 17.2.9).",
            )
    force = alpha * weight
    out |= {
        "total_force": force,
        "period": period,
        "seismic_coefficient": alpha,
        "representative_weight": weight,
        "unit_stiffness": stiffness,
    }
    if v["support_stiffness"] is not None:
        if v["support_stiffness"] > sharing * (1.0 + 1e-9):
            raise CalcError("invalid_value", f"{CALC_ID}: support_stiffness is above the stiffness of the supports that share the force.", hint="Supports on which the pipes slide do not share the force (17.2.11).")  # fmt: skip
        out["support_force"] = force * v["support_stiffness"] / sharing
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic action on pipe supports (GB 50191)",
        version="1.0.0",
        summary="Horizontal seismic force on the supports of overhead pipelines to GB 50191-2012 as a single mass: representative weight of several pipe levels, period, sliding of the pipes and share of one support.",
        keywords=(
            "GB 50191",
            "pipe support seismic",
            "pipe rack earthquake load",
            "pipe trestle",
            "sliding support",
            "representative gravity load of pipes",
            "管道支架抗震",
            "管架地震作用",
            "构筑物抗震",
            "活动支架滑动",
            "纵向计算单元",
        ),
        inputs=(
            Param(
                "pipe_levels",
                "Pipe levels from the bottom to the top.",
                kind="table",
                fields=(
                    Param(
                        "weight",
                        "Representative gravity load of the level in the calculation unit: pipes, contents and platforms in full, a quarter of the support, half of snow, dust and walkway loads.",
                        unit="kN",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height", "Height of the level above the base.", unit="m", hard_min=0.0, hard_min_exclusive=True
                    ),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "total_stiffness",
                "Lateral stiffness of all supports of the unit in the direction (the one support in the transverse direction).",
                unit="kN/m",
                symbol="K_D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ALPHA_MAX,
            Param(
                "characteristic_period",
                "Characteristic period of the site (mechanical/L-8004).",
                unit="s",
                symbol="T_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "direction",
                "Direction of the earthquake relative to the pipes.",
                kind="choice",
                choices=("longitudinal", "transverse"),
            ),
            Param(
                "damping_ratio",
                "Damping ratio of the supports.",
                symbol="ζ_d",
                default=0.05,
                default_reason="GB 50191 5.1.9 where no other value is given.",
                hard_min=0.01,
                hard_max=0.3,
            ),
            Param(
                "sliding_stiffness",
                "Total stiffness of the rigid movable supports on which the pipes can slide; for the longitudinal direction.",
                unit="kN/m",
                symbol="K_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sliding_weight",
                "Representative gravity load on the rigid movable supports.",
                unit="kN",
                symbol="G_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "movable_weight",
                "Representative gravity load on all movable supports, if it is more than on the rigid ones.",
                unit="kN",
                symbol="G_D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction",
                "Friction coefficient between pipe and support.",
                symbol="μ",
                default=0.3,
                default_reason="Steel on steel, as in 17.2.9.",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "support_stiffness",
                "Stiffness of the support whose share is wanted.",
                unit="kN/m",
                symbol="K_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_force", "Horizontal seismic force of the unit.", "kN", "F_Ek"),
            Output("support_force", "Seismic force on the chosen support.", "kN", "F_Eki"),
            Output("period", "Fundamental period.", "s", "T"),
            Output("seismic_coefficient", "Seismic influence coefficient.", "1", "α_E"),
            Output("representative_weight", "Representative weight reduced to the top level.", "kN", "G_E"),
            Output("unit_stiffness", "Stiffness used for the period.", "kN/m", "K"),
            Output("sliding_ratio", "Sliding coefficient; from 0.5 the pipes slide.", "1", "ζ_s"),
            Output(
                "equivalent_stiffness",
                "Equivalent stiffness of the rigid movable supports after sliding.",
                "kN/m",
                "K_e",
            ),
        ),
        formulas=(
            "G_E = G_n + Σ (H_i / H_n)² G_i",
            "T = 2π √(G_E / (g K)), F_Ek = α_E G_E",
            "ζ_s = α_E G_E K_d / (G_D K_D μ)",
            "ζ_s ≥ 0.5: K = K_D − K_d + K_e, K_e = 28.41 G_d / H_n ≤ K_d",
            "F_Eki = F_Ek K_i / K_s, K_s without the supports on which the pipes slide",
        ),
        assumptions=(
            "The unit is one mass at the top pipe level.",
            "α follows the response curve of GB 50191 5.1.6 and is not less than 0.12 α_max.",
            "The height in the equivalent stiffness is that of the top pipe level.",
        ),
        limitations=(
            "Supports of one column or two columns; other movable supports need their own stiffness after sliding.",
            "Vertical seismic action of long cantilevers and of trusses over 24 m at intensity 8 and 9 is not included.",
            "Section checks and the combination with the thermal thrust of the pipes are separate.",
        ),
        sources=(
            gb50191(
                "17.2.4 to 17.2.12, Eqs. 17.2.6-1 to 17.2.12",
                "Representative weight, period, sliding coefficient, equivalent stiffness and shares of the supports.",
            ),
            CURVE,
        ),
        related=(
            "mechanical/L-8003",
            "mechanical/L-8004",
            "mechanical/L-4402",
            "mechanical/L-5406",
        ),
        formula=_formula,
    )
)
