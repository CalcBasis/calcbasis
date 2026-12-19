"""mechanical/G-6205 — GB 50017 strength of gusset plates: tear-out lines and effective width."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6205"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.2.1, expressions (12.2.1-1) to (12.2.1-3); 12.2.2, expression (12.2.2)",
    note="Tear-out of a plate under tension and shear: N/Σ(η_i·A_i) ≤ f with A_i = t·l_i and "
    "η_i = 1/√(1 + 2·cos²α_i), where l_i is the length of segment i of the most dangerous failure line and "
    "α_i its angle to the line of the force; net lengths are used at bolt holes. Truss gusset plates may "
    "instead be checked by the effective width method, σ = N/(b_e·t) ≤ f, with the hole diameter taken "
    "4 mm above the nominal bolt size when b_e is reduced for holes. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)


def segment_factor(angle_deg: float) -> float:
    """η_i for a failure segment at `angle_deg` to the line of the force."""
    return 1.0 / math.sqrt(1.0 + 2.0 * math.cos(math.radians(angle_deg)) ** 2)


def _formula(v, ctx):
    t, f = v["thickness"], v["design_strength"]
    rows = v["segments"]
    width = v["effective_width"]
    if not rows and width is None:
        raise CalcError(
            "invalid_value",
            "Neither failure segments nor an effective width were entered.",
            hint="Enter the segments of the tear-out line, the effective width, or both.",
        )
    out = {}
    capacities = []
    if rows:
        effective_length = sum(segment_factor(r["angle"]) * r["length"] for r in rows)
        out["effective_length"] = effective_length
        out["tearout_capacity"] = effective_length * t * f * 1e-3
        capacities.append(out["tearout_capacity"])
    if width is not None:
        out["width_capacity"] = width * t * f * 1e-3
        capacities.append(out["width_capacity"])
    out["capacity"] = min(capacities)
    if v["force"] is not None:
        out["utilisation"] = v["force"] / out["capacity"]
        out["required_thickness"] = t * out["utilisation"]
        if out["utilisation"] > 1.0:
            ctx.warn("check_fails", "The force exceeds the strength of the plate.")
    if t < 6.0:
        ctx.warn("thin_gusset", "Gusset plates should not be thinner than 6 mm (clause 12.2.7).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gusset plate strength: tear-out and effective width (GB 50017)",
        version="1.0.0",
        summary=(
            "Strength of a connection plate under the force of a member per GB 50017 clauses 12.2.1 and "
            "12.2.2: tear-out along a failure line of several segments, each weighted by its angle to the "
            "force, and the effective width method for truss gusset plates."
        ),
        keywords=(
            "GB 50017 gusset plate strength",
            "plate tear-out tension and shear",
            "block shear failure line segments",
            "gusset effective width 30 degree",
            "节点板强度",
            "板件拉剪撕裂",
            "节点板 有效宽度法",
            "桁架节点板 厚度",
        ),
        inputs=(
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", **_POS),
            Param("design_strength", "Design strength of the plate steel.", unit="MPa", symbol="f", **_POS),
            Param(
                "segments",
                "Segments of the most dangerous failure line, each with its net length and its angle to the "
                "line of the force (90° for a segment in pure tension, 0° for one in pure shear).",
                kind="table",
                required=False,
                fields=(
                    Param("length", "Net length of the segment.", unit="mm", **_POS),
                    Param(
                        "angle",
                        "Angle between the segment and the line of the force.",
                        unit="deg",
                        hard_min=0.0,
                        hard_max=90.0,
                    ),
                ),
            ),
            Param(
                "effective_width",
                "Effective width of the plate at the end of the member, less holes, for the effective width method.",
                unit="mm",
                symbol="b_e",
                required=False,
                **_POS,
            ),
            Param("force", "Design force of the member.", unit="kN", symbol="N", required=False, **_POS),
        ),
        outputs=(
            Output("capacity", "Force the plate can carry, the smaller of the methods used.", "kN", "N_max"),
            Output("tearout_capacity", "Capacity by the tear-out method.", "kN", "N_t"),
            Output("width_capacity", "Capacity by the effective width method.", "kN", "N_e"),
            Output("utilisation", "N divided by the capacity.", "1", "N/N_max"),
            Output("required_thickness", "Plate thickness at which the utilisation is 1.0.", "mm", "t_req"),
            Output("effective_length", "Σ η_i·l_i.", "mm", "Σ(η_i·l_i)", intermediate=True),
        ),
        formulas=(
            "N ≤ Σ(η_i·A_i)·f, A_i = t·l_i",
            "η_i = 1/√(1 + 2·cos²α_i)",
            "σ = N/(b_e·t) ≤ f",
        ),
        assumptions=(
            "The failure line entered is the most dangerous one; try several lines and keep the lowest capacity.",
            "When both methods are entered the smaller capacity is reported, although the standard allows either.",
        ),
        limitations=(
            "The effective width b_e is entered, not derived: the standard spreads the force at 30° from the "
            "ends of the connection.",
            "Not for truss members of rolled or welded tee section.",
            "Stability of the gusset under a compression diagonal is a separate check (clause 12.2.3).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6004", "mechanical/G-2004", "mechanical/G-9001"),
        formula=_formula,
    )
)
