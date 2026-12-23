"""mechanical/G-7174 — floor or roof diaphragm of wood panels on cold-formed steel, AISI S240-20 B5.4.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, s240
from .g7134_cold_formed_shear_wall_deflection import WOOD

CALC_ID = "mechanical/G-7174"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
DURATION = {"short": 1.0, "normal": 0.75, "permanent": 0.67}


def _formula(v, ctx):
    span, b, blocked = v["span"] * 1e3, v["depth"] * 1e3, v["blocking"] == "blocked"
    limit = 4.0 if blocked else 3.0
    if span / b > limit * (1 + 1e-6):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: length over depth is {span / b:.2f}, the limit is {limit:g}. No result is returned.",
            hint="Use blocking, or divide the diaphragm with another line of walls.",
        )
    splices = v["chord_splices"] or []
    if any(row["distance"] * 1e3 > span / 2.0 * (1 + 1e-6) for row in splices):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a splice is more than half the span from the nearest support. No result is returned.",
            hint="Measure to the nearer support.",
        )
    unit = v["load"] * 1e3 / (2.0 * b)
    rho, beta = WOOD[v["sheathing"]]
    w1, w2 = v["fastener_spacing"] / 152.4, 0.838 / v["framing_thickness"]
    bending = 0.052 * unit * span**3 / (E_STEEL * v["chord_area"] * b)
    shear = w1 * w2 * unit * span / (rho * v["shear_modulus"] * v["sheathing_thickness"])
    slip = w1**1.25 * w2 * v["screw_pattern_ratio"] * (unit / (2.0 * beta)) ** 2
    chord = sum(row["slip"] * row["distance"] * 1e3 for row in splices) / (2.0 * b)
    base = bending + shear + slip + chord
    out = {
        "deflection": base if blocked else 2.5 * base,
        "unit_shear": unit,
        "chord_force": v["load"] * span / (8.0 * b),
        "blocked_deflection": base,
        "bending_part": bending,
        "shear_part": shear,
        "nonlinear_part": slip,
        "splice_part": chord,
    }
    if v["unit_strength"] is not None:
        nominal = v["unit_strength"] * DURATION[v["load_duration"]]
        strength = 0.65 * nominal if v["design_basis"] == "LRFD" else nominal / 2.0
        out["available_unit_strength"] = strength
        out["utilisation"] = unit / strength
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The unit shear is greater than the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Floor or roof diaphragm of wood panels on cold-formed steel joists: shear and deflection (AISI S240)",
        version="1.0.0",
        summary=(
            "Unit shear, chord force and mid-span deflection of a horizontal diaphragm of plywood or OSB on cold-formed steel "
            "framing, blocked or unblocked, and the check against the tabulated strength."
        ),
        keywords=(
            "wood structural panel diaphragm cold-formed steel joists",
            "blocked diaphragm deflection steel framing",
            "unblocked diaphragm deflection 2.5",
            "plywood OSB floor diaphragm chord force steel joists",
            "AISI S240 B5.4.2",
            "木板 横隔板 冷弯型钢 楼盖 挠度",
            "OSB 楼面 横隔 抗剪 轻钢",
            "AISI S240 横隔板 弦杆力",
        ),
        inputs=(
            Param("design_basis", "LRFD or ASD.", kind="choice", choices=("LRFD", "ASD")),
            Param("blocking", "Whether all panel edges are blocked.", kind="choice", choices=("blocked", "unblocked")),
            Param("sheathing", "Kind of panel.", kind="choice", choices=tuple(WOOD)),
            Param("load", "Total lateral load on the diaphragm, spread evenly.", unit="kN", symbol="V", hard_min=0.0),
            Param("span", "Length across the load, between the walls.", unit="m", symbol="L", **_POS),
            Param("depth", "Depth along the load.", unit="m", symbol="b", **_POS),
            Param("chord_area", "Gross area of one chord.", unit="mm^2", symbol="A_c", **_POS),
            Param("framing_thickness", "Thickness of the framing.", unit="mm", symbol="t_f", **_POS),
            Param("sheathing_thickness", "Nominal thickness of the panel.", unit="mm", symbol="t_s", **_POS),
            Param("shear_modulus", "Shear modulus of the panel.", unit="MPa", symbol="G", **_POS),
            Param("fastener_spacing", "Greatest screw spacing at the panel edges.", unit="mm", symbol="s", **_POS),
            Param(
                "screw_pattern_ratio",
                "Mean load per screw with an uneven screw pattern, over that with an even pattern.",
                symbol="α",
                default=1.0,
                default_reason="The same screw spacing over the whole diaphragm.",
                **_POS,
            ),
            Param(
                "chord_splices",
                "Splices of both chords that slip.",
                kind="table",
                min_rows=1,
                max_rows=40,
                required=False,
                fields=(
                    Param("slip", "Deformation of the splice.", unit="mm", symbol="Δ_c", hard_min=0.0),
                    Param("distance", "Distance to the nearest support.", unit="m", symbol="X", hard_min=0.0),
                ),
            ),
            Param(
                "unit_strength",
                "Nominal shear strength per length from the table of the standard, for short loads.",
                unit="kN/m",
                symbol="v_n",
                required=False,
                **_POS,
            ),
            Param(
                "load_duration",
                "Short (wind, earthquake), normal, or permanent load.",
                kind="choice",
                choices=tuple(DURATION),
                default="short",
                default_reason="Wind and earthquakes.",
            ),
        ),
        outputs=(
            Output("deflection", "Deflection at mid-span.", "mm", "δ"),
            Output("unit_shear", "Greatest shear per length, at the supports.", "kN/m", "v"),
            Output("chord_force", "Greatest force in the chords.", "kN", "C"),
            Output("available_unit_strength", "Available shear strength per length.", "kN/m", "v_a"),
            Output("utilisation", "Unit shear over available strength.", "1", "v/v_a"),
            Output("blocked_deflection", "Deflection with blocking.", "mm", "δ_b", intermediate=True),
            Output("bending_part", "Part from the chords.", "mm", "δ_1", intermediate=True),
            Output("shear_part", "Part from shear in the panels.", "mm", "δ_2", intermediate=True),
            Output("nonlinear_part", "Part from slip of the screws.", "mm", "δ_3", intermediate=True),
            Output("splice_part", "Part from slip of the chord splices.", "mm", "δ_4", intermediate=True),
        ),
        formulas=(
            "δ_b = δ_1 + δ_2 + δ_3 + δ_4, v = V/(2·b)",
            "δ = δ_b (blocked), 2.5·δ_b (unblocked)",
            "δ_1 = 0.052·v·L³/(E·A_c·b)",
            "δ_2 = ω_1·ω_2·v·L/(ρ·G·t_s)",
            "δ_3 = ω_1^1.25·ω_2·α·(v/(2·β))²",
            "δ_4 = Σ(Δ_c·X)/(2·b)",
            "ω_1 = s/152.4, ω_2 = 0.838/t_f",
            "Plywood: β = 2.35, ρ = 1.85; OSB and CSP: β = 1.91, ρ = 1.05",
            "v_a = 0.65·k_d·v_n (LRFD), k_d·v_n/2.00 (ASD); k_d = 1, 0.75 (normal), 0.67 (permanent)",
            "C = V·L/(8·b)",
        ),
        assumptions=(
            "E = 203 000 MPa. Lengths in mm, v in N/mm and β in N/mm^1.5 give δ in mm.",
            "The chord force is that of a simple beam under even load, from statics.",
        ),
        limitations=(
            "Length over depth up to 4 with blocking and 3 without.",
            "Simple span between two lines of walls. Movement of the walls below is not included.",
            "The unit strength is an input, as the table is not reproduced. The table is for the USA and Mexico.",
        ),
        sources=(s240("B5.4.2.1 to B5.4.2.4"),),
        related=("mechanical/G-7134", "mechanical/G-7173", "mechanical/G-7131"),
        formula=_formula,
    )
)
