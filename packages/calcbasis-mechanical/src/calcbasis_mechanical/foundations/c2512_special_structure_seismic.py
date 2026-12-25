"""mechanical/C-2512 — Seismic soil check for special structures (GB 50191)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50191, positive

CALC_ID = "mechanical/C-2512"
SCOPE = "Follows GB 50191-2012. GB 55002-2021 overrides it where the two differ."
_EXEMPT = {"7": 80.0, "8": 100.0, "9": 120.0}


def _formula(v, ctx):
    shape, height = v["shape"], v["structure_height"]
    result = {}
    skip = v["no_structure_check"] == "yes"
    if v["characteristic_capacity"] is not None:
        skip = skip or (height <= 24.0 and v["characteristic_capacity"] > _EXEMPT[v["intensity"]])
    result["check_needed"] = 0.0 if skip else 1.0
    if skip:
        ctx.warn("not_needed", "GB 50191, 4.2.1, lets you leave out the seismic check of soil and footing.")
    if v["support"] == "piles":
        own, load = v["pile_capacity"], v["pile_load"]
        if own is None or load is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: piles need pile_capacity and pile_load.",
                hint="Use the characteristic capacity without earthquake; it is raised by 25 % here.",
            )
        capacity = 1.25 * own
        use = 100.0 * load / capacity
        result.update(pile_seismic_capacity=capacity)
        if v["pile_shear"] is not None and v["pile_shear_capacity"] is not None:
            use = max(use, 100.0 * v["pile_shear"] / (1.25 * v["pile_shear_capacity"]))
        ctx.warn("liquefaction", "In soil that liquefies use C-6108, which also covers 4.5.3 of this code.")
    else:
        fa, mean, top = v["bearing_capacity"], v["mean_pressure"], v["max_pressure"]
        if fa is None or mean is None or top is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: soil needs bearing_capacity, mean_pressure and max_pressure.",
                hint="bearing_capacity is f_a after the correction for width and depth (C-2101).",
            )
        if top < mean:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the highest pressure cannot be below the mean pressure.",
                hint="For an even load both are the same.",
            )
        capacity = v["capacity_factor"] * fa
        use = 100.0 * max(mean / capacity, top / (1.2 * capacity))
        slender = height / v["structure_width"] > 4.0
        allowed = 0.0 if slender else 25.0 if shape == "regular" else 15.0
        if v["lift_off"] > allowed + 1e-9:
            ctx.warn("lift_off", f"{v['lift_off']:g} % of the base has no pressure; the code allows {allowed:g} %.")
        result.update(seismic_capacity=capacity, allowed_lift_off=allowed)
    if use > 100.0 + 1e-9:
        ctx.warn("overloaded", f"The soil or the pile is loaded to {use:.4g} % of its capacity in the earthquake.")
    return {"utilization": use, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Seismic soil check for special structures (GB 50191)",
        version="1.0.0",
        summary="Checks the soil or the piles below a tower, chimney, silo or other special structure in an earthquake after GB 50191, chapter 4, and tells whether the check may be left out.",
        keywords=(
            "筒仓地基抗震怎么验算",
            "筒仓地基抗震",
            "烟囱地基抗震",
            "special structures",
            "seismic bearing capacity",
            "tower foundation",
            "silo foundation",
            "zero stress area",
            "lift-off",
            "构筑物抗震",
            "天然地基抗震验算",
            "地基抗震承载力调整系数",
            "零应力区",
            "桩基抗震验算",
            "高耸构筑物",
            "GB 50191",
        ),
        inputs=(
            Param(
                "support",
                "soil for a footing on natural soil, piles for a low cap on piles.",
                kind="choice",
                choices=("soil", "piles"),
                default="soil",
                default_reason="most footings",
            ),
            Param("intensity", "Seismic intensity in degrees.", kind="choice", choices=("7", "8", "9")),
            Param(
                "shape",
                "Shape of the structure in the sense of the code.",
                kind="choice",
                choices=("regular", "irregular"),
                default="irregular",
                default_reason="the stricter limit for lift-off",
            ),
            positive("structure_height", "Height of the structure.", "m", "H"),
            positive("structure_width", "Width of the structure at its base.", "m", "B"),
            positive(
                "characteristic_capacity",
                "Characteristic capacity f_ak of the soil, to see whether the check may be left out.",
                "kPa",
                "f_ak",
                False,
            ),
            Param(
                "no_structure_check",
                "yes when the code asks for no seismic check of the structure itself.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the check is then needed",
            ),
            positive("bearing_capacity", "Capacity corrected for width and depth.", "kPa", "f_a", False),
            Param(
                "capacity_factor",
                "Seismic factor of Table 4.2.3: 1.5, 1.3, 1.1 or 1.0 by the soil.",
                unit="1",
                symbol="ζ_a",
                default=1.0,
                default_reason="no increase, on the safe side",
                hard_min=1.0,
                hard_max=1.5,
            ),
            positive(
                "mean_pressure",
                "Mean pressure at the base with the earthquake, characteristic values.",
                "kPa",
                "p",
                False,
            ),
            positive("max_pressure", "Highest pressure at the edge.", "kPa", "p_max", False),
            Param(
                "lift_off",
                "Part of the base without pressure.",
                unit="percent",
                symbol="z_0",
                default=0.0,
                default_reason="the whole base presses on the soil",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "pile_capacity", "Characteristic vertical capacity of a pile without earthquake.", "kN", "R_a", False
            ),
            positive("pile_load", "Vertical load of the pile with the earthquake.", "kN", "N_k", False),
            positive(
                "pile_shear_capacity",
                "Characteristic horizontal capacity of a pile without earthquake.",
                "kN",
                "R_ha",
                False,
            ),
            positive("pile_shear", "Horizontal load of the pile.", "kN", "H_k", False),
        ),
        outputs=(
            Output("utilization", "Highest use of the capacity.", "percent", "η"),
            Output("check_needed", "0 when the check may be left out, else 1.", "1", "C_n"),
            Output("seismic_capacity", "Seismic capacity of the soil.", "kPa", "f_aE"),
            Output("allowed_lift_off", "Largest part of the base without pressure.", "percent", "z_a"),
            Output("pile_seismic_capacity", "Seismic vertical capacity of the pile.", "kN", "R_aE"),
        ),
        formulas=(
            "f_aE = ζ_a·f_a",
            "p ≤ f_aE, p_max ≤ 1.2·f_aE",
            "piles: N_k ≤ 1.25·R_a, H_k ≤ 1.25·R_ha",
            "no check: H ≤ 24 and f_ak above 80, 100, 120 at 7, 8, 9 degrees",
            "z_a = 25 regular, 15 irregular, 0 for H/B > 4",
        ),
        assumptions=("The loads are characteristic values with the earthquake.",),
        limitations=(
            SCOPE,
            "The factor ζ_a must be read from Table 4.2.3; C-2501 gives it for the soils of GB 50011.",
            "Piles below 24 m or on weak soil have more conditions before the check may be left out (4.5.1).",
        ),
        sources=(
            gb50191("4.2.1 to 4.2.5 and 4.5.1 to 4.5.3", "Exemption, factors, pressure limits, lift-off and piles."),
        ),
        related=(
            "mechanical/C-2501",
            "mechanical/C-6108",
            "mechanical/C-6109",
            "mechanical/C-2508",
        ),
        formula=_formula,
    )
)
