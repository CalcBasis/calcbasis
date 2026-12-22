"""mechanical/V-6010 — longitudinal force on saddles from thermal expansion: friction, bolts, base moment."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6010"

THEORY = Source(
    title="Longitudinal saddle force from thermal expansion of a horizontal vessel (statics and Coulomb "
    "friction); the usual treatment, for example Moss, Pressure Vessel Design Manual, design of saddle "
    "supports",
    license_status="method_cited",
    note="One saddle is fixed and the other slides. When the shell expands by ΔL = α·L_s·ΔT the sliding saddle "
    "resists with the friction force F = μ·Q, where Q is the load on it; the same force, reversed, pulls on "
    "the fixed saddle and is carried by its anchor bolts in shear. On each saddle it acts at the sliding "
    "surface (the base) while the vessel pushes at the saddle top, so the saddle and its foundation take the "
    "moment F·h. Statics restated from memory; the book was not read. Friction coefficients are data to be "
    "chosen: about 0.3 to 0.45 for steel on steel, 0.4 to 0.6 for steel on concrete, 0.06 to 0.1 for PTFE "
    "slide plates (commonly quoted values, from memory; the help of a commercial vessel program, read on "
    "2026-12-22, quotes Moss with 0.40 for steel on steel and 0.45 for lubricated steel on concrete).",
)


def _formula(v, ctx):
    load, mu = v["sliding_saddle_load"], v["friction_coefficient"]
    force = mu * load
    out = {"friction_force": force}
    alpha, spacing, step = v["expansion_coefficient"], v["saddle_spacing"], v["temperature_change"]
    given = [x is not None for x in (alpha, spacing, step)]
    if all(given):
        out["thermal_movement"] = alpha * spacing * abs(step)
    elif any(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the movement needs expansion_coefficient, saddle_spacing and temperature_change together.",
            hint="Give all three, or none for the forces alone.",
        )
    height = v["saddle_height"]
    if height is not None:
        out["saddle_moment"] = force * height / 1e3
    count, area = v["bolt_count"], v["bolt_shear_area"]
    if count is not None:
        out["shear_per_bolt"] = force / count
        if area is not None:
            out["bolt_shear_stress"] = force * 1e3 / (count * area)
            allowable = v["allowable_shear_stress"]
            if allowable is not None:
                out["bolt_utilisation"] = out["bolt_shear_stress"] / allowable
                if out["bolt_utilisation"] > 1.0:
                    ctx.warn(
                        "bolts_overstressed",
                        f"Bolt shear stress {out['bolt_shear_stress']:.4g} MPa exceeds the allowable "
                        f"{allowable:.4g} MPa: use a low-friction slide plate, or more or larger bolts.",
                    )
    elif area is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: bolt_shear_area was given without bolt_count.",
            hint="Give the number of anchor bolts at the fixed saddle.",
        )
    if v["allowable_shear_stress"] is not None and area is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: allowable_shear_stress was given without bolt_count and bolt_shear_area.",
            hint="The bolt check needs the number and the shear area of the bolts.",
        )
    return out


def _optional(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Saddle longitudinal force from thermal expansion and friction",
        version="1.0.0",
        summary=(
            "Friction force at the sliding saddle of a horizontal vessel or exchanger when the shell expands, "
            "the movement the slotted holes must allow, the shear on the anchor bolts of the fixed saddle and "
            "the longitudinal moment on each saddle."
        ),
        keywords=(
            "sliding saddle",
            "fixed saddle",
            "saddle friction",
            "thermal expansion force",
            "slotted holes",
            "anchor bolt shear",
            "slide plate",
            "鞍座水平力",
            "滑动鞍座",
            "固定鞍座",
            "热膨胀摩擦力",
            "鞍座地脚螺栓剪力",
            "长圆孔",
        ),
        inputs=(
            Param(
                "sliding_saddle_load",
                "Vertical load on the sliding saddle in operation (mechanical/V-6001).",
                unit="kN",
                symbol="Q",
                hard_min=0.0,
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient at the sliding surface. No default: about 0.3 to 0.45 steel on steel, "
                "0.4 to 0.6 steel on concrete, 0.06 to 0.1 PTFE slide plates.",
                symbol="μ",
                hard_min=0.0,
                hard_max=1.5,
            ),
            _optional(
                "expansion_coefficient",
                "Mean coefficient of linear expansion of the shell between ambient and operating temperature "
                "(optional, with the next two; mechanical/P-111).",
                "1/K",
                "α",
                soft_min=5e-6,
                soft_max=3e-5,
                range_reason="Expansion coefficients of metals lie between about 8e-6 and 24e-6 per kelvin.",
            ),
            _optional("saddle_spacing", "Distance between the two saddles (optional).", "mm", "L_s"),
            Param(
                "temperature_change",
                "Shell temperature minus installation temperature (optional; negative for cold service).",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                hard_min=-500.0,
                hard_max=1500.0,
            ),
            _optional(
                "saddle_height",
                "Height from the sliding surface (underside of the base plate) to where the saddle meets the "
                "shell (optional; gives the moment on the saddle).",
                "mm",
                "h",
            ),
            Param(
                "bolt_count",
                "Number of anchor bolts at the fixed saddle (optional).",
                unit="1",
                symbol="n",
                whole=True,
                required=False,
                hard_min=1.0,
            ),
            _optional("bolt_shear_area", "Shear area of one anchor bolt (optional).", "mm**2", "A_b"),
            _optional("allowable_shear_stress", "Allowable shear stress of the bolts (optional).", "MPa", "τ_all"),
        ),
        outputs=(
            Output("friction_force", "Longitudinal force on each saddle.", "kN", "F"),
            Output("thermal_movement", "Movement at the sliding saddle.", "mm", "ΔL"),
            Output("saddle_moment", "Longitudinal moment on each saddle, F·h.", "kN*m", "M"),
            Output("shear_per_bolt", "Shear force per anchor bolt of the fixed saddle.", "kN", "V_b"),
            Output("bolt_shear_stress", "Shear stress in the anchor bolts.", "MPa", "τ"),
            Output("bolt_utilisation", "Bolt shear stress over allowable.", "", "τ/τ_all"),
        ),
        formulas=(
            "F = μ·Q",
            "ΔL = α·L_s·|ΔT|",
            "M = F·h",
            "V_b = F/n;  τ = V_b/A_b",
        ),
        assumptions=(
            "One saddle fixed, one free to slide; the friction force is fully developed before sliding.",
            "The anchor bolts of the fixed saddle share the force equally and carry it in shear.",
        ),
        limitations=(
            "If the sliding saddle is prevented from moving (bolts tight in round holes, slots too short), "
            "the force is limited only by the stiffness of saddles and foundations and can be far larger.",
            "Wind, earthquake and piping loads add to the bolt shear; the saddle web and ribs and the shell "
            "stresses from the moment are not checked.",
        ),
        sources=(THEORY,),
        related=("mechanical/V-6001", "mechanical/P-601", "mechanical/V-8008"),
        formula=_formula,
    )
)
