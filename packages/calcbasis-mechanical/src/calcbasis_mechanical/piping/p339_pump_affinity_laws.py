"""mechanical/P-339 — pump affinity laws for a change of speed or impeller diameter."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-339"

AFFINITY = Source(
    title="Affinity laws of rotodynamic pumps",
    license_status="public_domain",
    note="For a given pump, Q ∝ N, H ∝ N², P ∝ N³; for a trimmed impeller in the same casing the same "
    "proportions are applied to the diameter as an approximation. Found in any pump text.",
)


def _ratio(first, second, name: str) -> float:
    if (first is None) != (second is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {name}_1 and {name}_2 must be given together.",
            hint=f"Leave both out if the {name} does not change.",
        )
    return 1.0 if first is None else second / first


def _formula(v, ctx):
    speed = _ratio(v["speed_1"], v["speed_2"], "speed")
    trim = _ratio(v["impeller_diameter_1"], v["impeller_diameter_2"], "impeller_diameter")
    if v["speed_1"] is None and v["impeller_diameter_1"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give the two speeds, the two impeller diameters, or both.",
            hint="The calculation scales a known duty point to a new speed or impeller diameter.",
        )
    ratio = speed * trim
    out = {
        "volumetric_flow_2": v["volumetric_flow_1"] * ratio,
        "head_2": v["head_1"] * ratio**2,
        "speed_ratio": speed,
        "diameter_ratio": trim,
    }
    if v["power_1"] is not None:
        out["power_2"] = v["power_1"] * ratio**3
    if v["npsh_required_1"] is not None:
        out["npsh_required_2"] = v["npsh_required_1"] * speed**2
        if trim != 1.0:
            ctx.warn(
                "npsh_not_scaled_for_trim",
                "NPSHr was scaled with the speed only. Trimming an impeller does not lower NPSHr and often "
                "raises it; use the maker's curve for the trimmed impeller.",
            )
    if trim < 0.8 or trim > 1.0:
        ctx.warn(
            "trim_outside_range",
            f"Diameter ratio {trim:.3f} is outside 0.8 to 1.0. The affinity laws hold for small trims of a "
            "radial impeller in the same casing; larger trims lose more head than predicted, and a larger "
            "impeller may not fit.",
        )
    if speed < 0.5 or speed > 1.2:
        ctx.warn(
            "speed_ratio_outside_range",
            f"Speed ratio {speed:.3f} is outside 0.5 to 1.2. Efficiency no longer stays constant over such a "
            "change, and overspeed is limited by the pump and driver.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump affinity laws (speed change and impeller trim)",
        version="1.0.0",
        summary=(
            "Scales a pump duty point to a new speed or a trimmed impeller by the affinity laws: flow in "
            "proportion to speed and diameter, head to the square, power to the cube. Each point of the pump "
            "curve moves along a parabola H ∝ Q² at constant efficiency."
        ),
        keywords=(
            "affinity laws",
            "pump speed change",
            "variable speed pump",
            "impeller trim",
            "pump similarity laws",
            "泵相似定律",
            "变频调速",
            "叶轮切割",
        ),
        inputs=(
            Param(
                "volumetric_flow_1",
                "Flow at the known point.",
                unit="m**3/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("head_1", "Head at the known point.", unit="m", symbol="H_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "speed_1",
                "Speed at the known point. Give with speed_2 for a speed change.",
                unit="rpm",
                symbol="N_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed_2",
                "New speed.",
                unit="rpm",
                symbol="N_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "impeller_diameter_1",
                "Impeller diameter at the known point. Give with impeller_diameter_2 for a trim.",
                unit="mm",
                symbol="D_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "impeller_diameter_2",
                "New impeller diameter.",
                unit="mm",
                symbol="D_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "power_1",
                "Shaft power at the known point. Optional.",
                unit="kW",
                symbol="P_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "npsh_required_1",
                "NPSH required at the known point. Optional; scaled with the square of the speed ratio.",
                unit="m",
                symbol="NPSHr_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("volumetric_flow_2", "Flow at the corresponding new point.", "m**3/h", "Q_2"),
            Output("head_2", "Head at the corresponding new point.", "m", "H_2"),
            Output("power_2", "Shaft power at the new point, when power_1 is given.", "kW", "P_2"),
            Output("npsh_required_2", "NPSH required at the new speed, when npsh_required_1 is given.", "m"),
            Output("speed_ratio", "N_2/N_1 (1 if the speed does not change).", "1", intermediate=True),
            Output("diameter_ratio", "D_2/D_1 (1 if the impeller does not change).", "1", intermediate=True),
        ),
        formulas=(
            "Q_2 = Q_1·(N_2/N_1)·(D_2/D_1)",
            "H_2 = H_1·(N_2/N_1)²·(D_2/D_1)²",
            "P_2 = P_1·(N_2/N_1)³·(D_2/D_1)³",
            "NPSHr_2 = NPSHr_1·(N_2/N_1)²",
        ),
        assumptions=(
            "The same pump and liquid; efficiency is unchanged between corresponding points.",
            "The new point is the corresponding point on the scaled curve, not the new operating point: "
            "that is where the scaled pump curve meets the system curve.",
        ),
        limitations=(
            "Against a system with static head the flow does not fall in proportion to speed; scale several "
            "points of the curve and intersect with the system curve.",
            "Impeller trim follows the laws only approximately, and best for small trims of radial impellers.",
            "The NPSHr scaling is approximate, least reliable at reduced speed.",
        ),
        sources=(AFFINITY,),
        related=("mechanical/P-338", "mechanical/P-337"),
        formula=_formula,
    )
)
