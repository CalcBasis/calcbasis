"""mechanical/G-7626 — load rating of a gusset plate connection at one truss member, FHWA guidance of 2009."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7626"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361
_RIVET = {"before_1936": 18.0, "after_1936": 21.0, "a502_grade_1": 27.0, "a502_grade_2": 32.0}


def _formula(v, ctx):
    d, t, fy, fu = v["rivet_diameter"], v["plate_thickness"], v["yield_strength"], v["tensile_strength"]
    strength = v["rivet_strength"] or _RIVET[v["rivet_type"]] * _KSI
    if v["pattern_length"] > 50.0 * 25.4:
        strength *= 0.8
    rivet = strength * pi * d**2 / 4.0
    bearing = 0.8 * min(1.2 * v["clear_distance"], 2.4 * d) * t * fu if v["clear_distance"] is not None else None
    one = rivet if bearing is None else min(rivet, bearing)
    limits = {"fastener_resistance": v["rivets"] * one / 1000.0}
    width = v["whitmore_width"] or v["pattern_width"] + 2.0 * v["pattern_length"] / sqrt(3.0)
    gross = width * t
    out = {"rivet_resistance": rivet / 1000.0, "whitmore_width_used": width}
    if bearing is not None:
        out["bearing_resistance"] = bearing / 1000.0
    if v["member"] == "compression":
        lengths = v["length_1"], v["length_2"], v["length_3"]
        if any(x is None for x in lengths):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a compression member needs length_1, length_2 and length_3. No result is returned.",
                hint="Enter 0 for a side where the Whitmore section runs into the next member.",
            )
        length = sum(lengths) / 3.0
        slender = 12.0 * fy / v["elastic_modulus"] * (v["length_coefficient"] * length / (pi * t)) ** 2
        if slender > 2.25:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: λ is above 2.25, where the guidance has no worked formula. No result is returned.",
                hint="Use a more exact analysis for such a slender gusset plate.",
            )
        out["slenderness"] = slender
        limits["buckling_resistance"] = 0.9 * 0.66**slender * fy * gross / 1000.0
    else:
        net = gross - v["holes_in_row"] * (v["hole_diameter"] or 0.0) * t
        if net <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the holes take up the whole Whitmore width. No result is returned.",
                hint="Check holes_in_row and hole_diameter.",
            )
        limits["yield_resistance"] = 0.95 * fy * gross / 1000.0
        limits["fracture_resistance"] = 0.8 * fu * net / 1000.0
        areas = [v[f"block_{name}"] for name in ("shear_gross", "shear_net", "tension_gross", "tension_net")]
        if all(a is not None for a in areas):
            avg, avn, atg, atn = areas
            block = 0.58 * fy * avg + fu * atn if atn >= 0.58 * avn else 0.58 * fu * avn + fy * atg
            limits["block_shear_resistance"] = 0.8 * block / 1000.0
        else:
            ctx.warn("block_shear", "Block shear is not checked: enter the four areas of the failure path.")
    resistance = min(limits.values())
    capacity = v["condition_factor"] * v["system_factor"] * resistance
    rest = capacity - 1.25 * v["dead_load"] - 1.5 * v["wearing_load"]
    out |= limits | {
        "resistance": resistance,
        "inventory_rating": rest / (1.75 * v["live_load"]),
        "operating_rating": rest / (1.35 * v["live_load"]),
    }
    if rest < 1.75 * v["live_load"]:
        ctx.warn("inventory", "The inventory rating factor is below 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load rating of riveted gusset plates at a truss member (FHWA guidance, LRFR)",
        version="1.0.0",
        summary="Inventory and operating rating factors of a riveted gusset plate connection at one member of an existing truss bridge, from rivet shear, plate bearing, the Whitmore section, block shear and buckling.",
        keywords=(
            "gusset plate load rating FHWA-IF-09-014",
            "riveted gusset plate truss bridge rating factor",
            "old rivet shear strength 1936",
            "inventory operating rating gusset plate",
            "Whitmore gusset compression L1 L2 L3",
            "既有桁架桥 节点板 荷载评定",
            "铆接节点板 承载力 评定系数",
            "老铆钉 抗剪强度 桥梁",
        ),
        inputs=(
            Param("member", "Force in the member.", kind="choice", choices=("compression", "tension")),
            Param("plate_thickness", "Thickness of one gusset plate, less corrosion.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield strength of the gusset plate.", unit="MPa", symbol="F_y", **_POS),
            Param("tensile_strength", "Tensile strength of the gusset plate.", unit="MPa", symbol="F_u", **_POS),
            Param("rivet_diameter", "Rivet diameter before driving.", unit="mm", symbol="d", **_POS),
            Param(
                "rivets",
                "Rivets that connect the member to one gusset plate, times the shear planes in it.",
                unit="1",
                symbol="N",
                whole=True,
                hard_max=1000.0,
                **_POS,
            ),
            Param(
                "rivet_type",
                "Rivet steel, or the year of construction when it is unknown.",
                kind="choice",
                choices=("before_1936", "after_1936", "a502_grade_1", "a502_grade_2"),
                default="before_1936",
                default_reason="Lowest value, for unknown rivets.",
            ),
            Param(
                "rivet_strength",
                "Factored shear strength of the rivet from tests. Left out: by rivet_type.",
                unit="MPa",
                symbol="φF",
                required=False,
                **_POS,
            ),
            Param(
                "clear_distance",
                "Smallest clear distance between holes or to the plate edge, along the force. Left out: bearing is not checked.",
                unit="mm",
                symbol="L_ct",
                required=False,
                **_POS,
            ),
            Param(
                "pattern_width",
                "Distance between the outer fastener lines of the member.",
                unit="mm",
                symbol="g",
                **_POS,
            ),
            Param(
                "pattern_length",
                "Length of the fastener pattern along the member, first to last row.",
                unit="mm",
                symbol="L_c",
                **_POS,
            ),
            Param(
                "whitmore_width",
                "Whitmore width when a plate edge cuts it off. Left out: g + 2·L_c·tan 30°.",
                unit="mm",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param(
                "holes_in_row",
                "Holes across the Whitmore width at the last row.",
                unit="1",
                symbol="n_h",
                default=0.0,
                default_reason="No holes entered: compression member.",
                whole=True,
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param("hole_diameter", "Hole diameter to take off.", unit="mm", symbol="d_h", required=False, **_POS),
            Param(
                "block_shear_gross",
                "Tension: gross shear area of the block.",
                unit="mm^2",
                symbol="A_vg",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "block_shear_net", "Tension: net shear area.", unit="mm^2", symbol="A_vn", required=False, hard_min=0.0
            ),
            Param(
                "block_tension_gross",
                "Tension: gross tension area.",
                unit="mm^2",
                symbol="A_tg",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "block_tension_net",
                "Tension: net tension area.",
                unit="mm^2",
                symbol="A_tn",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "length_1",
                "Compression: free length at one end of the Whitmore section.",
                unit="mm",
                symbol="L_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "length_2",
                "Compression: free length on the member axis.",
                unit="mm",
                symbol="L_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "length_3",
                "Compression: free length at the other end.",
                unit="mm",
                symbol="L_3",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "length_coefficient",
                "Effective length factor: 1.2 with sidesway, 0.65 without, ends fixed.",
                unit="1",
                symbol="K",
                default=1.2,
                default_reason="Sidesway possible, as in the example.",
                hard_max=2.1,
                **_POS,
            ),
            Param("dead_load", "Force of the dead load DC on one gusset plate.", unit="kN", symbol="DC", hard_min=0.0),
            Param(
                "wearing_load",
                "Force of the wearing surface DW on one gusset plate.",
                unit="kN",
                symbol="DW",
                default=0.0,
                default_reason="No wearing surface.",
                hard_min=0.0,
            ),
            Param(
                "live_load", "Force of the live load with impact on one gusset plate.", unit="kN", symbol="LL", **_POS
            ),
            Param(
                "condition_factor",
                "Resistance factor for the condition of the bridge.",
                unit="1",
                symbol="φ_c",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "system_factor",
                "Resistance factor for the lack of other load paths.",
                unit="1",
                symbol="φ_s",
                default=0.9,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("inventory_rating", "Inventory rating factor.", "1", "RF_i"),
            Output("operating_rating", "Operating rating factor.", "1", "RF_o"),
            Output("resistance", "Resistance of the connection, one plate.", "kN", "R"),
            Output("fastener_resistance", "All rivets of the member.", "kN", "R_f", intermediate=True),
            Output("rivet_resistance", "Shear of one rivet.", "kN", "R_v", intermediate=True),
            Output("bearing_resistance", "Bearing of the plate at one rivet.", "kN", "R_b", intermediate=True),
            Output("whitmore_width_used", "Width of the Whitmore section.", "mm", "w", intermediate=True),
            Output("yield_resistance", "Yielding of the Whitmore section.", "kN", "R_y", intermediate=True),
            Output("fracture_resistance", "Fracture of the net section.", "kN", "R_u", intermediate=True),
            Output("block_shear_resistance", "Block shear.", "kN", "R_bs", intermediate=True),
            Output("buckling_resistance", "Buckling of the Whitmore section.", "kN", "R_c", intermediate=True),
            Output("slenderness", "Slenderness parameter.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "R_v = φF·π·d²/4, φF = 18, 21, 27 or 32 ksi, times 0.8 for L_c above 50 in",
            "R_b = 0.8·min(1.2·L_ct, 2.4·d)·t·F_u",
            "R_f = N·min(R_v, R_b)",
            "w = g + 2·L_c·tan 30°, A_g = w·t",
            "R_y = 0.95·F_y·A_g, R_u = 0.8·F_u·A_n",
            "R_bs = 0.8·(0.58·F_y·A_vg + F_u·A_tn) for A_tn ≥ 0.58·A_vn",
            "R_bs = 0.8·(0.58·F_u·A_vn + F_y·A_tg) otherwise",
            "λ = 12·(F_y/E)·[K·(L_1 + L_2 + L_3)/(3·π·t)]² ≤ 2.25, R_c = 0.9·0.66^λ·F_y·A_g",
            "RF_i = (φ_c·φ_s·R − 1.25·DC − 1.5·DW)/(1.75·LL)",
            "RF_o = (φ_c·φ_s·R − 1.25·DC − 1.5·DW)/(1.35·LL)",
        ),
        assumptions=(
            "The axial force spreads equally over all rivets.",
            "Loads and resistances are for one gusset plate.",
        ),
        limitations=(
            "Check every member of the joint, and the shear planes with mechanical/G-7627.",
            "The guidance is from 2009. Newer rules (mechanical/G-7624) check buckling and shear in another way.",
            "Take the measured plate thickness where there is corrosion.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "gusset_rating",
                "Part A (pages 1 to 9) and example (pages 17 to 31)",
                "The example gives 2,011, 1,621, 1,834 and 1,507 kip for member 1 and rating factors of 2.5 and 3.24.",
            ),
        ),
        related=(
            "mechanical/G-7627",
            "mechanical/G-7624",
            "mechanical/G-7190",
        ),
        formula=_formula,
    )
)
