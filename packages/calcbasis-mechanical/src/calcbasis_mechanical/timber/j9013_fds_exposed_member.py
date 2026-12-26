"""mechanical/J-9013 — exposed timber beam, tie or column in fire (AWC FDS)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_COLUMN_C, fds2024, missing, nds_stability, scope_error

CALC_ID = "mechanical/J-9013"


def _need(v, *names: str) -> None:
    lost = [name for name in names if v[name] is None]
    if lost:
        raise missing(
            CALC_ID, f"{' and '.join(lost)} is needed for these loads and lengths.", "Give the reference value."
        )


def _column(v, width: float, depth: float) -> float:
    if v["compression_strength"] is None or max(v["length_deep"], v["length_wide"]) == 0.0:
        return 1.0
    _need(v, "modulus_min")
    if 1000.0 * max(v["length_deep"] / v["depth"], v["length_wide"] / v["width"]) > 50.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "l_e/d of the column may not pass 50.", "Use a larger section, or brace the column.")
    slenderness = 1000.0 * max(v["length_deep"] / depth, v["length_wide"] / width)
    ratio = 2.03 * 0.822 * v["modulus_min"] / slenderness**2 / (2.58 * v["compression_strength"])
    return nds_stability(ratio, NDS_COLUMN_C[v["material"]])


def _beam(v, width: float, depth: float) -> float:
    if v["bending_strength"] is None or v["beam_length"] is None or depth <= width:
        return 1.0
    _need(v, "modulus_min")
    slenderness = 1000.0 * v["beam_length"] * depth / width**2
    if slenderness > 2500.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "R_B of the section that is left passes 50.", "Brace the beam or make it wider.")
    return nds_stability(2.03 * 1.2 * v["modulus_min"] / slenderness / (2.85 * v["bending_strength"]), 0.95)


def _formula(v, ctx):
    for load, name in (
        ("moment", "bending_strength"),
        ("shear", "shear_strength"),
        ("tension", "tension_strength"),
        ("compression", "compression_strength"),
    ):
        if v[load] > 0.0:
            _need(v, name)
    if v["compression"] > 0.0 and v["moment"] + v["tension"] > 0.0:
        raise scope_error(
            CALC_ID, "compression together with bending or tension is not covered.", "Run the loads one at a time."
        )
    char = 60.0 * v["char_rate"] * (v["time"] / 60.0) ** 0.813
    lost = 1.2 * char
    width, depth = v["width"] - v["side_faces"] * lost, v["depth"] - v["edge_faces"] * lost
    if min(width, depth) <= 0.0:
        raise scope_error(CALC_ID, "the fire leaves no section.", "Use a larger section or a protection.")
    area, modulus = width * depth, width * depth**2 / 6.0
    lateral, column = _beam(v, width, depth), _column(v, width, depth)
    volume = v["volume_factor"]
    bending = 2.85 * (v["bending_strength"] or 0.0)
    both = min(lateral, volume) if v["material"] == "glulam" else lateral * volume
    moment = bending * both * modulus / 1e6
    shear = 2.75 * (v["shear_strength"] or 0.0) * area / 1500.0
    tension = 2.85 * (v["tension_strength"] or 0.0) * area / 1e3
    compression = 2.58 * (v["compression_strength"] or 0.0) * column * area / 1e3
    uses = [
        v[load] / strength
        for load, strength in (("moment", moment), ("shear", shear), ("tension", tension), ("compression", compression))
        if v[load] > 0.0
    ]
    if v["moment"] > 0.0 and v["tension"] > 0.0:
        uses.append(v["tension"] / tension + v["moment"] * 1e6 / (bending * volume * modulus))
        uses.append((v["moment"] * 1e6 / modulus - v["tension"] * 1e3 / area) / (bending * lateral))
    use = max(uses, default=0.0)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The loads are larger than the strength in the fire.")
    return {
        "utilization": use,
        "char_depth": char,
        "effective_depth": lost,
        "width_left": width,
        "depth_left": depth,
        "moment_strength": moment,
        "shear_resistance": shear,
        "tension_resistance": tension,
        "compression_resistance": compression,
        "beam_factor": lateral,
        "column_factor": column,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Exposed timber beam, tie or column in fire (AWC FDS)",
        version="1.0.0",
        summary="Char depth and strength of an exposed wood beam, tie or column after up to two hours of standard fire: bending, shear, tension and compression with the section that is left.",
        keywords=(
            "FDS",
            "FDS 2024",
            "AWC",
            "fire resistance",
            "char depth",
            "effective char depth",
            "exposed wood",
            "heavy timber",
            "glulam",
            "beam",
            "column",
            "ASTM E119",
            "NDS chapter 16",
            "抗火",
            "炭化深度",
            "外露木构件",
            "胶合木",
            "美国木结构",
        ),
        inputs=(
            Param(
                "time",
                "Fire resistance time.",
                unit="min",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=120.0000001,
            ),
            Param(
                "char_rate",
                "Nominal char rate of the first hour.",
                unit="mm/min",
                symbol="β_n",
                required=False,
                default=0.635,
                default_reason="1.5 in per hour, softwood",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the section before the fire.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the section before the fire, in the plane of bending.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_faces",
                "Number of side faces in the fire. They take from the width.",
                symbol="n_b",
                required=False,
                default=2,
                default_reason="both sides",
                hard_min=0.0,
                hard_max=2.0,
                whole=True,
            ),
            Param(
                "edge_faces",
                "Number of top and bottom faces in the fire. They take from the depth.",
                symbol="n_d",
                required=False,
                default=1,
                default_reason="fire on three sides",
                hard_min=0.0,
                hard_max=2.0,
                whole=True,
            ),
            Param(
                "material",
                "For the stability of a column and the volume factor.",
                kind="choice",
                choices=("sawn", "glulam"),
                required=False,
                default="sawn",
                default_reason="sawn or composite lumber",
            ),
            Param(
                "bending_strength",
                "Reference bending value F_b with C_F and C_fu of the section before the fire, without C_D, C_M and C_t. Needed with moment.",
                unit="MPa",
                symbol="F_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_factor",
                "Volume factor of glulam for the section before the fire. Glulam takes the smaller of C_V and C_L, others take both.",
                symbol="C_V",
                required=False,
                default=1.0,
                default_reason="no reduction",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "beam_length",
                "Effective length of the beam for buckling, l_e of J-6701.",
                unit="m",
                symbol="l_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Reference shear value F_v. Needed with shear.",
                unit="MPa",
                symbol="F_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_strength",
                "Reference tension value F_t with C_F. Needed with tension.",
                unit="MPa",
                symbol="F_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compression_strength",
                "Reference compression value F_c with C_F. Needed with compression.",
                unit="MPa",
                symbol="F_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_min",
                "Reference modulus E_min. Needed with beam_length or a column length.",
                unit="MPa",
                symbol="E_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_deep",
                "Effective length of a column for buckling across the depth.",
                unit="m",
                symbol="l_ed",
                required=False,
                default=0.0,
                default_reason="held",
                hard_min=0.0,
            ),
            Param(
                "length_wide",
                "Effective length of a column for buckling across the width.",
                unit="m",
                symbol="l_eb",
                required=False,
                default=0.0,
                default_reason="held",
                hard_min=0.0,
            ),
            Param(
                "moment",
                "Bending moment in the fire.",
                unit="kN*m",
                symbol="M",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
            Param(
                "shear",
                "Shear force in the fire.",
                unit="kN",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
            Param(
                "tension",
                "Tension in the fire.",
                unit="kN",
                symbol="N_t",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
            Param(
                "compression",
                "Compression in the fire.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "utilization",
                "Largest utilization, for tension and bending together with their sum. Safe up to 1.",
                "1",
                "U",
            ),
            Output("char_depth", "Depth of the char.", "mm", "a_char"),
            Output("effective_depth", "Char depth with the heated wood behind it.", "mm", "a_eff"),
            Output("width_left", "Width that still carries.", "mm", "b_f"),
            Output("depth_left", "Depth that still carries.", "mm", "d_f"),
            Output("moment_strength", "Bending strength in the fire. 0 without F_b.", "kN*m", "M_f"),
            Output("shear_resistance", "Shear strength in the fire. 0 without F_v.", "kN", "V_f"),
            Output("tension_resistance", "Tension strength in the fire. 0 without F_t.", "kN", "N_f"),
            Output("compression_resistance", "Compression strength in the fire. 0 without F_c.", "kN", "P_f"),
            Output("beam_factor", "Stability factor of the beam in the fire.", "1", "C_L"),
            Output("column_factor", "Stability factor of the column in the fire.", "1", "C_P"),
        ),
        formulas=(
            "a_char = β_n·1 h·(t/1 h)^0.813, a_eff = 1.2·a_char",
            "b_f = b - n_b·a_eff, d_f = d - n_d·a_eff",
            "M_f = 2.85·F_b·min(C_L, C_V)·b_f·d_f²/6 for glulam, 2.85·F_b·C_L·C_V for others",
            "V_f = 2.75·F_v·2/3·b_f·d_f, N_f = 2.85·F_t·b_f·d_f, P_f = 2.58·F_c·C_P·b_f·d_f",
            "C_L from 2.03·1.2·E_min·b_f²/(l_e·d_f) over 2.85·F_b, C_P from 2.03·0.822·E_min/(l/d)² over 2.58·F_c, with the equations of the NDS",
            "C = (1 + α)/(2·c) - √(((1 + α)/(2·c))² - α/c), c = 0.95 for beams, 0.8 sawn and 0.9 glulam for columns",
            "tension with bending: N_t/N_f + M/(2.85·F_b·C_V·S_f) ≤ 1 and (M/S_f - N_t/A_f)/(2.85·F_b·C_L) ≤ 1",
        ),
        assumptions=(
            "Standard fire of ASTM E119 or UL 263, and the wood is not protected.",
            "The loads are those of allowable stress design, with their full value during the fire.",
        ),
        limitations=(
            "Follows FDS 2024, which NDS 2024 chapter 16 matches for solid members. Values of LRFD do not fit here.",
            "Sawn lumber and timbers, softwood glulam, LVL, PSL and LSL. Cross-laminated timber chars by layers and is not covered.",
            "Glulam beams need extra outer tension laminations for 1 h and more, see 3.3 of the standard.",
            "Compression across the grain at supports loses 1.5 times the char depth and is not checked. Connections need their own protection.",
            "Compression with bending is not covered.",
        ),
        sources=(
            fds2024(
                "3.2, 3.3, Tables 3.3.1.2 and 3.3.2",
                "Char depth, effective char depth, adjustment factors to average strength and design of exposed members.",
            ),
        ),
        related=(
            "mechanical/J-9006",
            "mechanical/J-6701",
            "mechanical/J-6703",
        ),
        formula=_formula,
    )
)
