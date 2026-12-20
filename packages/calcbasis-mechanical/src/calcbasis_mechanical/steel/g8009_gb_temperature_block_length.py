"""mechanical/G-8009 — GB 50017 temperature block lengths of single-storey and open-air structures (3.3.5)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8009"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.3.5 and table 3.3.5; table 4.4.8",
    note="Single-storey buildings and open-air structures whose temperature blocks do not exceed table 3.3.5 need "
    "not, in general, be checked for temperature stress and deformation. Table 3.3.5 (m), longitudinal / "
    "transverse with rigid column tops / transverse with pinned column tops: heated buildings and buildings in "
    "non-heating regions 220/120/150; hot shops and unheated buildings in heating regions 180/100/125; open-air "
    "structures 120/–/–; buildings clad in metal profiled sheet 250/150/150. Column bracing should sit mid-block; "
    "when it does not, its midpoint should be no more than 60 % of the longitudinal length from the block end. "
    "The values may be raised or lowered on sound evidence, and the transverse length may rise for multi-span "
    "roofs of different heights. Linear expansion coefficient 12×10⁻⁶ per °C (table 4.4.8). Method cited; "
    "table values reproduced as short rules. Checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-20.",
)

OWN = Source(
    title="CalcBasis note: free thermal movement",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Free change of length of the block ΔL = α·ΔT·L, and the movement of each end about the block centre "
    "ΔL/2, for orientation only; GB 50017 leaves the temperature range to the designer (3.3.5).",
)

# structure: (longitudinal, transverse rigid, transverse pinned); None where the table has no value
LIMITS = {
    "heated_building": (220.0, 120.0, 150.0),
    "hot_shop_or_unheated": (180.0, 100.0, 125.0),
    "open_air": (120.0, None, None),
    "metal_sheet_clad": (250.0, 150.0, 150.0),
}
ALPHA = 12.0e-6


def block_limit(structure, direction, column_top):
    longi, rigid, pinned = LIMITS[structure]
    if direction == "longitudinal":
        return longi
    return rigid if column_top == "rigid" else pinned


def _formula(v, ctx):
    structure, direction = v["structure"], v["direction"]
    limit = block_limit(structure, direction, v["column_top"])
    if limit is None:
        raise CalcError(
            "out_of_scope",
            "Table 3.3.5 gives no transverse block length for open-air structures.",
            hint="Use direction = longitudinal, or check the temperature effects by analysis.",
        )
    length = v["block_length"]
    out = {"limit_length": limit, "length_ratio": length / limit}
    if length > limit:
        ctx.warn(
            "temperature_effects_required",
            f"The block is {length:.0f} m, longer than {limit:.0f} m: provide a joint or check temperature effects.",
        )
    dist = v.get("bracing_distance")
    if dist is not None:
        if direction != "longitudinal":
            raise CalcError(
                "invalid_value",
                "The 60 % bracing rule refers to the longitudinal block length.",
                hint="Use direction = longitudinal for the bracing check.",
            )
        if dist > length:
            raise CalcError(
                "invalid_value",
                "The bracing midpoint lies outside the block.",
                hint="Give the distance from the nearer block end, no more than the block length.",
            )
        lim_b = 0.6 * limit
        out["bracing_distance_limit"] = lim_b
        if dist > lim_b:
            ctx.warn("bracing_too_far", f"Bracing midpoint {dist:.1f} m from the end exceeds {lim_b:.1f} m.")
    dt = v.get("temperature_change")
    if dt is not None:
        dl = ALPHA * dt * length * 1000.0
        out.update({"free_expansion": dl, "end_movement": dl / 2.0})
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature block length and expansion joint spacing of steel buildings (GB 50017 3.3.5)",
        version="1.0.0",
        summary=(
            "Compares the length of a temperature block of a single-storey steel building or open-air structure "
            "with table 3.3.5 of GB 50017-2017, below which temperature effects need not in general be checked, "
            "checks the 60 % rule for off-centre column bracing, and gives the free thermal movement α·ΔT·L."
        ),
        keywords=(
            "expansion joint spacing steel building",
            "temperature block length",
            "GB 50017 table 3.3.5",
            "温度区段长度",
            "伸缩缝间距",
            "温度伸缩缝",
            "钢结构伸缩缝最大间距",
        ),
        inputs=(
            Param(
                "structure",
                "heated_building (heated, or in a non-heating region); hot_shop_or_unheated (hot shop, or unheated "
                "in a heating region); open_air; metal_sheet_clad (cladding of metal profiled sheet).",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param(
                "direction",
                "longitudinal (normal to the roof trusses or frames) or transverse (along their span).",
                kind="choice",
                choices=("longitudinal", "transverse"),
            ),
            Param(
                "column_top",
                "Column-top connection, for the transverse direction: rigid or pinned.",
                kind="choice",
                choices=("rigid", "pinned"),
                default="pinned",
                default_reason="Ignored in the longitudinal direction; pinned tops are the common truss case.",
            ),
            Param("block_length", "Length of the temperature block in that direction.", unit="m", symbol="L", **_POS),
            Param(
                "bracing_distance",
                "Distance from the nearer block end to the midpoint of the column bracing. Optional.",
                unit="m",
                symbol="d_b",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "temperature_change",
                "Temperature range ΔT for the free movement. Optional.",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("limit_length", "Table 3.3.5 block length.", "m", "L_lim"),
            Output("length_ratio", "L/L_lim.", "1", "L/L_lim"),
            Output("bracing_distance_limit", "0.6·L_lim (longitudinal).", "m", "d_b,lim"),
            Output("free_expansion", "α·ΔT·L.", "mm", "ΔL"),
            Output("end_movement", "ΔL/2, each end about the centre.", "mm", "ΔL/2"),
        ),
        formulas=(
            "L ≤ L_lim (table 3.3.5)",
            "d_b ≤ 0.6·L_lim,longitudinal",
            "ΔL = α·ΔT·L, α = 12×10⁻⁶ /°C",
        ),
        assumptions=(
            "Single-storey buildings and open-air structures, as in 3.3.5.",
            "The free movement is a CalcBasis note for orientation; the standard leaves the temperature range to the "
            "designer.",
        ),
        limitations=(
            "Table values may be raised or lowered on sound evidence, and the transverse length may rise for "
            "multi-span roofs of different heights; such changes are not applied.",
            "Multi-storey frames and the AISC or FCC report 65 joint spacing are not covered.",
        ),
        sources=(GB_50017, OWN),
        related=("mechanical/G-8001",),
        formula=_formula,
    )
)
