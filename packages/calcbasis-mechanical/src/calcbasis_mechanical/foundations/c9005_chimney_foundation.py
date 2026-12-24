"""mechanical/C-9005 — Chimney foundation: ground pressure and plain concrete sizes (GB 50051)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb50051, not_negative, positive

CALC_ID = "mechanical/C-9005"
SCOPE = "Follows GB 50051-2013. Self-supporting steel chimneys follow GB 50135 for the foundation."


def _formula(v, ctx):
    outer, inner = v["outer_radius"], v["inner_radius"]
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: inner_radius must be smaller than outer_radius.",
            hint="Leave inner_radius out for a full circle.",
        )
    area = math.pi * (outer**2 - inner**2)
    modulus = math.pi * (outer**4 - inner**4) / (4.0 * outer)
    load, weight, moment = v["load"], v["foundation_weight"], v["moment"]
    mean, change = (load + weight) / area, moment / modulus
    low = (load / area if v["kind"] == "shell" else mean) - change
    result = {
        "mean_pressure": mean,
        "largest_pressure": mean + change,
        "smallest_pressure": low,
        "area": area,
        "section_modulus": modulus,
    }
    if low < -1e-9 * abs(mean):
        ctx.warn(
            "base_lifts",
            "Part of the base would lift, which the standard does not allow for chimneys. The largest pressure is then higher than shown.",
        )
    if v["soil_capacity"] is not None:
        use = 100.0 * max(mean, (mean + change) / 1.2) / v["soil_capacity"]
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The ground is used to {use:.4g} %.")
    steps = (v["outer_step"], v["inner_step"], v["wall_diameter"])
    if any(s is not None for s in steps) or v["height"] is not None:
        slope = v["step_ratio"]
        if slope is None or v["outer_step"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the height needs step_ratio and outer_step.",
                hint="step_ratio is the allowed width over height of GB 50007, Table 8.1.1, such as 1.0 for concrete.",
            )
        needs = [v["outer_step"] / (0.8 * slope)]
        if inner > 0.0:
            if v["inner_step"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a ring needs inner_step.",
                    hint="Projection of the ring inside the wall.",
                )
            needs.append(v["inner_step"] / slope)
        else:
            if v["wall_diameter"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a full circle needs wall_diameter.",
                    hint="Inner diameter of the wall at the top of the foundation.",
                )
            needs.append(v["wall_diameter"] / (3.0 * slope))
        result["height_needed"] = max(needs)
        result["height_by_outer_step"], result["height_by_inside"] = needs
        if v["height"] is not None:
            result["height_utilization"] = 100.0 * max(needs) / v["height"]
            if v["height"] < max(needs) * (1.0 - 1e-9):
                ctx.warn("too_flat", f"The foundation must be at least {max(needs):.4g} m high, or have steel.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Chimney foundation: ground pressure and plain concrete sizes (GB 50051)",
        version="1.0.0",
        summary="Pressure below the round or ring foundation of a chimney and the least height of a plain concrete foundation from its steps, to GB 50051-2013, 12.2 and 12.3.",
        keywords=(
            "烟囱素混凝土基础",
            "烟囱基础要多高",
            "plain concrete chimney foundation height",
            "chimney foundation",
            "ring foundation",
            "round foundation",
            "soil pressure",
            "plain concrete foundation",
            "rigid foundation",
            "stack",
            "烟囱基础",
            "环形基础",
            "圆形基础",
            "地基压力",
            "刚性基础",
            "台阶宽高比",
            "GB 50051",
        ),
        inputs=(
            Param(
                "kind",
                "slab: plain or reinforced slab. shell: shell foundation, whose least pressure counts without the weight of foundation and soil.",
                kind="choice",
                choices=("slab", "shell"),
                default="slab",
                default_reason="the usual foundation",
            ),
            positive("outer_radius", "Outer radius of the base.", "m", "r_1"),
            not_negative(
                "inner_radius",
                "Inner radius of the base. 0 for a full circle.",
                "m",
                "r_4",
                default=0.0,
                default_reason="a full circle",
            ),
            not_negative("load", "Characteristic load at the top of the foundation.", "kN", "N_k"),
            not_negative(
                "foundation_weight", "Characteristic weight of the foundation and of the soil on it.", "kN", "G_k"
            ),
            not_negative("moment", "Characteristic moment at the base.", "kN*m", "M_k"),
            positive(
                "soil_capacity",
                "Capacity of the ground, corrected for depth and width (C-2002, C-2003).",
                "kPa",
                "f_a",
                False,
            ),
            positive("step_ratio", "Allowed width over height of the steps, GB 50007, Table 8.1.1.", "1", "t_a", False),
            positive("outer_step", "Projection of the foundation outside the wall.", "m", "b_1", False),
            positive("inner_step", "Projection inside the wall, for a ring.", "m", "b_2", False),
            positive(
                "wall_diameter",
                "Inner diameter of the wall at the top of the foundation, for a full circle.",
                "m",
                "D",
                False,
            ),
            positive("height", "Height of the plain concrete foundation.", "m", "h", False),
        ),
        outputs=(
            Output(
                "utilization", "Larger of mean pressure over f_a and largest pressure over 1.2·f_a.", "percent", "η"
            ),
            Output("mean_pressure", "Mean pressure.", "kPa", "p_k"),
            Output("largest_pressure", "Largest pressure.", "kPa", "p_kmax"),
            Output("smallest_pressure", "Smallest pressure.", "kPa", "p_kmin"),
            Output("area", "Area of the base.", "m**2", "A"),
            Output("section_modulus", "Section modulus of the base.", "m**3", "W"),
            Output("height_needed", "Least height of a plain concrete foundation.", "m", "h_min"),
            Output("height_by_outer_step", "Height from the projection outside.", "m", "h_1"),
            Output(
                "height_by_inside", "Height from the projection inside, or from the diameter of the wall.", "m", "h_2"
            ),
            Output("height_utilization", "Least height over the height.", "percent", "η_h"),
        ),
        formulas=(
            "A = π·(r_1² − r_4²), W = π·(r_1⁴ − r_4⁴)/(4·r_1)",
            "p_k = (N_k + G_k)/A, at most f_a",
            "p_kmax = p_k + M_k/W, at most 1.2·f_a",
            "p_kmin = p_k − M_k/W for a slab, N_k/A − M_k/W for a shell, at least 0",
            "h_1 = b_1/(0.8·t_a)",
            "h_2 = b_2/t_a for a ring, D/(3·t_a) for a full circle",
            "h_min = max(h_1, h_2)",
        ),
        assumptions=("The pressure is linear over the base, and the whole base stays pressed.",),
        limitations=(
            SCOPE,
            "Settlement and tilt need their own check (C-3010).",
            "Weak layers below, and foundations near slopes, need their own check.",
            "The inner step rule holds for foundations of plain concrete, masonry or similar. Slabs with steel follow 12.4 (C-4601, C-4602).",
            "With earthquake the capacity may be raised by the seismic code; enter the raised value.",
        ),
        sources=(
            gb50051("12.2.1 and 12.3.1", "Pressure limits and sizes of rigid foundations."),
            gb50007("8.1.1", "Allowed width over height of the steps."),
        ),
        related=(
            "mechanical/C-4601",
            "mechanical/C-4602",
            "mechanical/C-3010",
            "mechanical/C-7013",
        ),
        formula=_formula,
    )
)
