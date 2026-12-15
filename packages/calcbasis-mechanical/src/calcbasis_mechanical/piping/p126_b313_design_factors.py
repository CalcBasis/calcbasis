"""mechanical/P-126 — ASME B31.3 design factors: quality factor E, weld strength reduction W, coefficient Y."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-126"

# Longitudinal weld joint quality factor E_j by how the pipe is made and examined.
QUALITY = {
    "seamless": 1.00,
    "electric_resistance_welded": 0.85,
    "electric_fusion_welded_double_butt": 0.85,
    "electric_fusion_welded_single_butt": 0.80,
    "electric_fusion_welded_spot_radiographed": 0.90,
    "electric_fusion_welded_fully_radiographed": 1.00,
    "furnace_butt_welded": 0.60,
}
# Coefficient Y for t < D/6: (temperature °C, Y) points; constant outside, linear between.
Y_POINTS = {
    "ferritic_steel": ((482.0, 0.4), (510.0, 0.5), (538.0, 0.7)),
    "austenitic_steel": ((566.0, 0.4), (593.0, 0.5), (621.0, 0.7)),
    "other_ductile_metal": ((0.0, 0.4),),
    "cast_iron": ((0.0, 0.0),),
}
W_START, W_END = 510.0, 815.0  # °C: general rule, W = 1 up to 510 °C, falling linearly to 0.5 at 815 °C
# Weld joint strength reduction factor by material group: (temperature °C, W) points; W = 1 below the first
# point, linear between points, no value above the last point.
W_POINTS = {
    "cr_mo": ((427.0, 1.00), (454.0, 0.95), (482.0, 0.91), (510.0, 0.86), (538.0, 0.82), (566.0, 0.77),
              (593.0, 0.73), (621.0, 0.68), (649.0, 0.64)),
    "csef_normalized_tempered": ((510.0, 1.00), (538.0, 0.95), (566.0, 0.91), (593.0, 0.86), (621.0, 0.82),
                                 (649.0, 0.77)),
    "csef_subcritical_pwht": ((482.0, 1.00), (510.0, 0.50), (649.0, 0.50)),
    "austenitic_stainless_or_nickel": ((510.0, 1.00), (538.0, 0.95), (566.0, 0.91), (593.0, 0.86),
                                       (621.0, 0.82), (649.0, 0.77), (677.0, 0.73), (704.0, 0.68),
                                       (732.0, 0.64), (760.0, 0.59), (788.0, 0.55), (816.0, 0.50)),
    "autogenous_austenitic_or_nickel": ((510.0, 1.00), (816.0, 1.00)),
}  # fmt: skip
W_GROUPS = ("carbon_steel", *W_POINTS, "other")

B313 = Source(
    title="ASME B31.3, Process Piping: para. 302.3.4 and Table A-1B (quality factor E), para. 302.3.5(e) and "
    "Table 302.3.5 (weld joint strength reduction factor W), Table 304.1.1 (coefficient Y)",
    license_status="method_cited",
    note="E and Y restated from general knowledge of the code, not read against the current edition: E for "
    "the common pipe-making routes; Y = 0.4 for ferritic steels up to 482 °C, 0.5 at 510 °C and 0.7 from 538 °C, and for austenitic steels 0.4 "
    "up to 566 °C, 0.5 at 593 °C and 0.7 from 621 °C. Nickel alloys and the casting quality factor are not "
    "included. Check the edition that governs the job.",
)
W_TABLE = Source(
    title="ASME B31.3 Table 302.3.5, weld joint strength reduction factor W, as reproduced by Engineers Edge, "
    "'Weld Joint Strength Reduction Factor Table', and the background note of littlepeng.com, 'ASME B31.3 Weld "
    "Joint Strength Reduction Factors' (2017)",
    license_status="method_cited",
    note="The material rows (Cr-Mo from 427 °C, CSEF normalized and tempered and CSEF with subcritical PWHT, "
    "austenitic stainless 3xx and N088xx nickel alloys, autogenous welds in those) were checked on 2026-12-15 "
    "against the Engineers Edge reproduction of the table, which names no edition. The background note states "
    "that factors are not required for carbon steel and that for other materials the earlier general rule "
    "applies, W falling linearly from 1.0 at 510 °C (950 °F) to 0.5 at 815 °C (1500 °F). Values between "
    "tabulated temperatures are interpolated linearly here. The code itself was not read.",
    url="https://www.engineersedge.com/pressure,045vessel/weld_joint_reduction_factor_13911.htm",
)


def interpolate(points, temp: float) -> float:
    if temp <= points[0][0]:
        return points[0][1]
    for (t0, y0), (t1, y1) in zip(points, points[1:], strict=False):
        if temp <= t1:
            return y0 + (y1 - y0) * (temp - t0) / (t1 - t0)
    return points[-1][1]


def coefficient_y(material: str, temp: float) -> float:
    return interpolate(Y_POINTS[material], temp)


def weld_reduction(temp: float, group: str = "other") -> float:
    """W at temp (°C) for a material group; raises CalcError above the last tabulated temperature."""
    if group == "carbon_steel":
        return 1.0
    if group == "other":
        if temp <= W_START:
            return 1.0
        if temp > W_END:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the design temperature of {temp:g} °C is above "
                f"{W_END:g} °C, where the code gives no weld strength reduction factor. No result is returned.",
                hint="Above 815 °C the factors are the designer's responsibility under the code.",
            )
        return 1.0 - 0.5 * (temp - W_START) / (W_END - W_START)
    points = W_POINTS[group]
    if temp > points[-1][0]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the table gives no weld strength reduction factor for "
            f"{group} above {points[-1][0]:g} °C (design temperature {temp:g} °C). No result is returned.",
            hint="Welded construction of this material above that temperature is outside the table; the "
            "factor is the designer's responsibility.",
        )
    return interpolate(points, temp)


def _formula(v, ctx):
    temp = v["design_temperature"]
    out = {
        "quality_factor": QUALITY[v["pipe_type"]],
        "coefficient_y": coefficient_y(v["material"], temp),
        "weld_strength_reduction": weld_reduction(temp, v["weld_material_group"]),
    }
    if v["pipe_type"] == "seamless" and out["weld_strength_reduction"] < 1.0:
        ctx.warn(
            "w_applies_to_welds",
            "W below 1 applies to longitudinal and spiral welds, and to circumferential welds under sustained "
            "load. For the wall thickness of seamless pipe itself use W = 1.",
        )
    if v["material"] == "cast_iron":
        ctx.warn("cast_iron", "Y = 0 for cast iron; the code restricts cast iron piping in other ways as well.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 factors E, W and Y",
        version="1.1.0",
        summary=(
            "The three factors of the ASME B31.3 straight-pipe wall thickness equation: the longitudinal weld "
            "joint quality factor E for the way the pipe is made, the weld joint strength reduction factor W "
            "at the design temperature, and the coefficient Y for the material and temperature. They feed "
            "mechanical/P-201, P-202 and P-211."
        ),
        keywords=(
            "quality factor E",
            "joint efficiency pipe",
            "weld joint strength reduction factor",
            "coefficient Y",
            "B31.3 Table 304.1.1",
            "B31.3 Table A-1B",
            "质量系数",
            "焊接接头系数",
            "焊接接头强度降低系数",
            "系数 Y",
        ),
        inputs=(
            Param("pipe_type", "How the pipe is made and examined.", kind="choice", choices=tuple(QUALITY)),
            Param(
                "material",
                "Material class for the coefficient Y.",
                kind="choice",
                choices=tuple(Y_POINTS),
            ),
            Param(
                "weld_material_group",
                "Material group for the weld strength reduction factor W: carbon_steel (no reduction), cr_mo, "
                "csef_normalized_tempered or csef_subcritical_pwht (creep strength enhanced ferritic steels such "
                "as grade 91), austenitic_stainless_or_nickel (3xx stainless, N088xx), "
                "autogenous_austenitic_or_nickel (autogenous welds in those), or other (the general rule). No "
                "default: Cr-Mo welds lose strength from 427 °C, the general rule only from 510 °C.",
                kind="choice",
                choices=W_GROUPS,
            ),
            Param(
                "design_temperature",
                "Design metal temperature.",
                unit="degC",
                symbol="T",
                hard_min=-273.15,
            ),
        ),
        outputs=(
            Output("quality_factor", "Longitudinal weld joint quality factor.", "1", "E"),
            Output("weld_strength_reduction", "Weld joint strength reduction factor.", "1", "W"),
            Output("coefficient_y", "Coefficient Y for t < D/6.", "1", "Y"),
        ),
        formulas=(
            "E: look-up by pipe type",
            "W: look-up by weld material group and temperature, linear between tabulated temperatures",
            "W = 1 (T ≤ 510 °C); W = 1 − 0.5·(T − 510)/(815 − 510) (510 °C < T ≤ 815 °C) (other materials)",
            "Y: look-up by material and temperature, linear between tabulated temperatures",
        ),
        assumptions=(
            "Wall thinner than one sixth of the outside diameter (for thicker pipe Y is computed from the "
            "diameters, see mechanical/P-201).",
            "W from the material rows of the code's table; carbon steel takes no reduction, other materials "
            "the general linear rule.",
        ),
        limitations=(
            "E and Y restated from memory of the code; W checked against a published reproduction of the "
            "table. Confirm against the governing edition.",
            "No nickel alloys, no casting quality factor, no structural-grade or API 5L special cases.",
            "W may be taken as 1 for some materials and services under the code's own conditions; not handled.",
        ),
        sources=(B313, W_TABLE),
        related=("mechanical/P-201", "mechanical/P-202", "mechanical/P-211"),
        formula=_formula,
    )
)
