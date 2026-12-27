"""mechanical/L-8301 — static base shear and floor forces, Uniform Building Code 1997, section 1630."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._ubc1997 import CA, COMPARISON, warn_ubc

CALC_ID = "mechanical/L-8301"
FT = 0.3048


def _period(v, ctx, height):
    rough = None if v["ct"] is None else v["ct"] * (height / FT) ** 0.75
    period = v["period"]
    if period is None:
        if rough is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give the period, or ct for the approximate period.",
                hint="C_t is 0.035 for steel moment frames and 0.020 for the systems without a value of their own, with the height in feet.",
            )
        return rough, rough
    if rough is not None:
        limit = (1.3 if v["zone_factor"] == 0.4 else 1.4) * rough
        if period > limit:
            ctx.warn("period_limited", f"The analysed period is limited to {limit:.4g} s for the base shear.")
            period = limit
    else:
        ctx.warn("period_not_checked", "Without ct the limit of 1.3 T_A (zone 4) or 1.4 T_A is not checked.")
    return period, rough


def _formula(v, ctx):
    warn_ubc(ctx)
    rows = v["floors"]
    weights, heights = [r["weight"] for r in rows], [r["height"] for r in rows]
    if any(b <= a for a, b in zip(heights[:-1], heights[1:], strict=True)):
        raise CalcError("invalid_value", f"{CALC_ID}: the floor heights must rise from the base upwards.", hint="List the floors from the bottom.")  # fmt: skip
    zone4 = v["zone_factor"] == 0.4
    if zone4 and v["nv"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: zone 4 needs the near-source factor nv.", hint="N_v of Table 16-T; 1.0 far from a fault.")  # fmt: skip
    total, height = sum(weights), heights[-1]
    period, rough = _period(v, ctx, height)
    iw = v["importance"] * total
    upper = 2.5 * v["ca"] * iw / v["r"]
    lower = 0.11 * v["ca"] * iw
    by_period = v["cv"] * iw / (v["r"] * period)
    least = max(lower, 0.8 * v["zone_factor"] * v["nv"] * iw / v["r"]) if zone4 else lower
    shear = max(min(by_period, upper), least)
    top = min(0.07 * period * shear, 0.25 * shear) if period > 0.7 else 0.0
    moment = sum(w * h for w, h in zip(weights, heights, strict=True))
    forces = [(shear - top) * w * h / moment for w, h in zip(weights, heights, strict=True)]
    forces[-1] += top
    storeys = [sum(forces[k:]) for k in range(len(rows))]
    ctx.warn(
        "storey_values",
        "From the bottom, floor force and storey shear: "
        + "; ".join(f"{f:.4g}, {s:.4g} kN" for f, s in zip(forces, storeys, strict=True))
        + ".",
    )
    out = {
        "base_shear": shear,
        "period": period,
        "shear_by_period": by_period,
        "upper_limit": upper,
        "lower_limit": least,
        "top_force": top,
        "roof_force": forces[-1],
        "overturning_moment": sum(f * h for f, h in zip(forces, heights, strict=True)),
        "total_weight": total,
        "shear_ratio": shear / total,
        "drift_ratio_limit": 0.025 if period < 0.7 else 0.020,
    }
    if rough is not None:
        out["approximate_period"] = rough
    if (v["largest_shear_ratio"] is None) != (v["ground_floor_area"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: the redundancy factor needs largest_shear_ratio and ground_floor_area.", hint="Give both, or neither.")  # fmt: skip
    if v["largest_shear_ratio"] is not None:
        rho = 2.0 - 20.0 / (v["largest_shear_ratio"] * sqrt(v["ground_floor_area"] / FT**2))
        # 1630.1.1: the factor is 1 in zones 0, 1 and 2 (Z up to 0.2)
        out["redundancy_factor"] = min(max(rho, 1.0), 1.5) if v["zone_factor"] > 0.2 else 1.0
        out["design_shear"] = out["redundancy_factor"] * shear
        if v["system"] == "special_moment_frame" and out["redundancy_factor"] > 1.25:
            ctx.warn("redundancy_too_low", "Special moment frames must have a factor of 1.25 or less: add bays.")
    if v["elastic_drift"] is not None:
        inelastic = 0.7 * v["r"] * v["elastic_drift"]
        out["inelastic_drift"] = inelastic
        if inelastic > out["drift_ratio_limit"]:
            ctx.warn("drift_too_large", f"The inelastic storey drift ratio {inelastic:.4g} is above {out['drift_ratio_limit']:g}.")  # fmt: skip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic base shear and floor forces (UBC 1997)",
        version="1.0.1",
        summary="Static base shear with its limits, period, force at the top, floor forces, redundancy factor and drift limit of a building to section 1630 of the 1997 Uniform Building Code.",
        keywords=(
            "UBC 1997 base shear",
            "UBC-97 static lateral force procedure",
            "Cv I W / R T",
            "Ca Cv Na Nv",
            "seismic zone 4 near source",
            "redundancy factor rho UBC",
            "Uniform Building Code seismic",
            "UBC 1997 地震力",
            "UBC97 基底剪力",
            "美国旧规范 地震",
        ),
        inputs=(
            CA,
            Param(
                "cv",
                "Seismic coefficient C_v from Table 16-R for the zone and the soil profile; in zone 4 with N_v.",
                symbol="C_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "zone_factor",
                "Seismic zone factor Z: 0.075, 0.15, 0.2, 0.3 or, in zone 4, 0.4.",
                symbol="Z",
                hard_min=0.075,
                hard_max=0.4,
            ),
            Param(
                "nv",
                "Near-source factor N_v, only for zone 4.",
                symbol="N_v",
                required=False,
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "importance",
                "Importance factor I: 1.25 for essential and hazardous facilities, else 1.0.",
                symbol="I",
                default=1.0,
                default_reason="Standard occupancy.",
                hard_min=1.0,
                hard_max=1.25,
            ),
            Param(
                "r",
                "Coefficient R of the structural system from Table 16-N; 8.5 for special moment frames.",
                symbol="R",
                hard_min=1.0,
                hard_max=8.5,
            ),
            Param(
                "floors",
                "Floors from the bottom to the roof.",
                kind="table",
                fields=(
                    Param(
                        "weight",
                        "Seismic dead load of the floor.",
                        unit="kN",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height",
                        "Height of the floor above the base.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=80,
            ),
            Param(
                "ct",
                "Coefficient C_t of the approximate period with the height in feet, 0.020 to 0.035.",
                symbol="C_t",
                required=False,
                hard_min=0.01,
                hard_max=0.05,
            ),
            Param(
                "period",
                "Period from an analysis (method B). Without it the approximate period is used.",
                unit="s",
                symbol="T_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "largest_shear_ratio",
                "Largest element-storey shear ratio r_max in the lower two thirds of the height, for the redundancy factor.",
                symbol="r_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "ground_floor_area",
                "Ground floor area of the structure.",
                unit="m^2",
                symbol="A_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "system",
                "Special moment frame, or any other system; it sets the limit of the redundancy factor.",
                kind="choice",
                choices=("other", "special_moment_frame"),
                default="other",
                default_reason="No special limit.",
            ),
            Param(
                "elastic_drift",
                "Storey drift under the design forces divided by the storey height.",
                symbol="δ_S",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("base_shear", "Design base shear at strength level.", "kN", "V"),
            Output("period", "Period used.", "s", "T"),
            Output("approximate_period", "Approximate period of method A.", "s", "T_A"),
            Output("shear_by_period", "Base shear from the period, before the limits.", "kN", "V_T", True),
            Output("upper_limit", "Upper limit of the base shear.", "kN", "V_max", True),
            Output("lower_limit", "Lower limit of the base shear.", "kN", "V_min", True),
            Output("top_force", "Concentrated force at the top.", "kN", "F_t"),
            Output("roof_force", "Force at the top floor with the concentrated force.", "kN", "F_n"),
            Output("overturning_moment", "Overturning moment at the base.", "kN*m", "M_0"),
            Output("total_weight", "Total seismic dead load.", "kN", "W", True),
            Output("shear_ratio", "Base shear divided by the weight.", "1", "V/W"),
            Output("redundancy_factor", "Redundancy factor.", "1", "ρ"),
            Output("design_shear", "Base shear multiplied by the redundancy factor.", "kN", "V_ρ"),
            Output("drift_ratio_limit", "Limit of the inelastic storey drift ratio.", "1", "δ_lim"),
            Output("inelastic_drift", "Inelastic storey drift ratio.", "1", "δ_M"),
        ),
        formulas=(
            "V = C_v I W / (R T) ≤ 2.5 C_a I W / R",
            "V ≥ 0.11 C_a I W; zone 4: V ≥ 0.8 Z N_v I W / R",
            "T_A = C_t h_n^(3/4) with h_n in ft; T_B ≤ 1.3 T_A in zone 4, 1.4 T_A elsewhere",
            "F_t = 0.07 T V ≤ 0.25 V; F_t = 0 for T ≤ 0.7 s",
            "F_x = (V − F_t) w_x h_x / Σ w_i h_i",
            "ρ = 2 − 20 / (r_max √A_B) with A_B in ft², 1.0 ≤ ρ ≤ 1.5; ρ = 1 in zones 0 to 2 (Z ≤ 0.2)",
            "δ_M = 0.7 R δ_S; limit 0.025 for T < 0.7 s, 0.020 otherwise",
        ),
        assumptions=(
            "The static procedure is allowed for the building.",
            "One structural system over the full height.",
        ),
        limitations=(
            "The tables of C_a, C_v, N_v and R are not included; give the values yourself.",
            "The simplified static procedure, accidental torsion, P-delta effects and the vertical component are not included.",
            "For the drift check use the forces without the redundancy factor: it is 1 there.",
            "For the drift check the code lets you leave out 0.11 C_a I W and the limit of the period.",
        ),
        sources=(
            COMPARISON,
            Source(
                title="Uniform Building Code 1997, base shear, in a University of Michigan dissertation on steel moment frames",
                publisher="University of Michigan",
                license_status="method_cited",
                section="2.3, equations (2.3), (2.5), (2.6), (2.10) to (2.12)",
                note="The base shear with its three limits, the force at the top and the meaning of the factors.",
            ),
        ),
        related=("mechanical/L-8302", "mechanical/L-6102", "mechanical/L-8307"),
        formula=_formula,
    )
)
