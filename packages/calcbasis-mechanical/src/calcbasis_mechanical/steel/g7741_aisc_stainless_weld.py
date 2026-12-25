"""mechanical/G-7741 — stainless steel weld strength, AISC 370-25 section J2."""

from __future__ import annotations

from math import pi, sin, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7741"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    kind, metal = v["weld"], v["electrode_strength"]
    out, base = {}, 0.60 * metal
    phi, omega = 0.75, 2.0
    if kind in ("fillet", "fillet_group"):
        size = v["weld_size"]
        if size is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the leg size of the fillet weld is missing. No result is returned.",
                hint="Enter weld_size.",
            )
        long = v["segment_length"]
        if long < 4.0 * size:
            size = long / 4.0
            ctx.warn(
                "short_weld",
                "The weld is shorter than four times its size. The size counts only as a quarter of the length.",
            )
        effective = long
        if v["end_loaded"] == "yes":
            if long > 300.0 * size:
                effective = 180.0 * size
            elif long > 100.0 * size:
                effective = min(1.2 - 0.002 * long / size, 1.0) * long
            if effective < long:
                ctx.warn(
                    "long_weld",
                    "The end-loaded weld is longer than 100 times its size. Its effective length is reduced.",
                )
        throat = size / sqrt(2.0) if v["throat"] is None else v["throat"]
        area = throat * effective * v["segments"]
        out |= {"throat_used": throat, "effective_length": effective}
        if kind == "fillet":
            factor = 1.0
            if v["angle"] > 0.0 and v["directional_increase"] == "yes":
                factor = 1.0 + 0.50 * sin(v["angle"] * pi / 180.0) ** 1.5
            nominal = base * area * factor / 1e3
            out["direction_factor"] = factor
        else:
            if v["transverse_length"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the length of the transverse weld is missing. No result is returned.",
                    hint="Enter transverse_length, or choose fillet.",
                )
            across = throat * v["transverse_length"]
            nominal = max(base * (area + across), base * (0.85 * area + 1.5 * across)) / 1e3
            area += across
    else:
        if v["throat"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the effective throat is missing. No result is returned.",
                hint="Enter throat. For a complete-joint-penetration weld it is the thickness of the thinner part.",
            )
        area = v["throat"] * v["segment_length"] * v["segments"]
        stress = {"cjp_tension": metal, "groove_shear": base, "pjp_tension": base, "pjp_compression": 0.90 * metal}[
            kind
        ]
        if kind in ("pjp_tension", "pjp_compression"):
            phi, omega = 0.80, 1.88
        nominal = stress * area / 1e3
        out |= {"throat_used": v["throat"], "effective_length": v["segment_length"]}
    out |= {
        "design_strength": phi * nominal,
        "allowable_strength": nominal / omega,
        "nominal_strength": nominal,
        "weld_area": area,
    }
    if v["force"] is not None:
        out["use"] = v["force"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored force is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel weld strength: fillet and groove welds (AISC 370-25)",
        version="1.0.0",
        summary="Strength of the weld metal of stainless steel fillet welds, groups of longitudinal and transverse fillet welds, and groove welds in tension, compression or shear, ANSI/AISC 370-25 section J2.",
        keywords=(
            "AISC 370",
            "stainless steel connection",
            "不锈钢连接 美标",
            "stainless weld strength",
            "stainless fillet weld",
            "stainless groove weld",
            "E308 E316 weld strength",
            "directional strength increase stainless weld",
            "stainless PJP weld",
            "AISC 370 J2",
            "不锈钢 角焊缝 强度",
            "不锈钢焊缝 计算",
            "不锈钢 对接焊缝",
        ),
        inputs=(
            Param(
                "weld",
                "fillet: fillet welds in one direction. fillet_group: longitudinal and transverse fillet welds of the same size, loaded through their centre. cjp_tension: complete-joint-penetration groove weld across the force. groove_shear: groove weld in shear. pjp_tension, pjp_compression: partial-joint-penetration weld across the force, compression for joints that are not designed to bear.",
                kind="choice",
                choices=("fillet", "fillet_group", "cjp_tension", "groove_shear", "pjp_tension", "pjp_compression"),
            ),
            Param(
                "electrode_strength",
                "Nominal tensile strength of the filler metal from its AWS specification.",
                unit="MPa",
                symbol="F_EXX",
                **_POS,
            ),
            Param(
                "segment_length",
                "Length of one weld. For fillet_group: of one longitudinal weld.",
                unit="mm",
                symbol="l",
                **_POS,
            ),
            Param(
                "segments",
                "Number of equal welds. For fillet_group: of longitudinal welds.",
                unit="1",
                symbol="n",
                whole=True,
                default=1,
                default_reason="One weld.",
                **_POS,
            ),
            Param(
                "transverse_length",
                "fillet_group: total length of the transverse welds.",
                unit="mm",
                symbol="l_t",
                required=False,
                **_POS,
            ),
            Param("weld_size", "Leg size of the fillet weld.", unit="mm", symbol="w", required=False, **_POS),
            Param(
                "throat",
                "Effective throat. Leave out for an equal-leg fillet weld.",
                unit="mm",
                symbol="t_e",
                required=False,
                **_POS,
            ),
            Param(
                "angle",
                "fillet: angle between the force and the weld axis.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
                default=0.0,
                default_reason="Longitudinal weld, safe.",
            ),
            Param(
                "directional_increase",
                "yes: strain compatibility is met, as in one line or parallel welds loaded through their centre. no: all other cases, and welds to the ends of rectangular tubes in tension.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Safe.",
            ),
            Param(
                "end_loaded",
                "yes: longitudinal fillet welds at the end of an axially loaded part.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Uniform stress along the weld.",
            ),
            Param("force", "Factored force (LRFD).", unit="kN", symbol="P_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Design strength, LRFD.", "kN", "φ·R_n"),
            Output("allowable_strength", "Allowable strength, ASD.", "kN", "R_n/Ω"),
            Output("use", "Force over design strength.", "1", "U"),
            Output("nominal_strength", "Nominal strength of the weld metal.", "kN", "R_n"),
            Output("direction_factor", "Factor for the direction of the force.", "1", "k_ds"),
            Output("effective_length", "Effective length of one weld.", "mm", "l_eff"),
            Output("throat_used", "Effective throat.", "mm", "t_e", intermediate=True),
            Output("weld_area", "Effective area of all welds.", "mm^2", "A_we", intermediate=True),
        ),
        formulas=(
            "fillet: t_e = w/√2, A_we = n·t_e·l_eff",
            "R_n = 0.60·F_EXX·A_we·k_ds, k_ds = 1 + 0.50·sin^1.5 θ or 1.0",
            "end-loaded, l > 100·w: l_eff = (1.2 − 0.002·l/w)·l ≤ l; l > 300·w: l_eff = 180·w",
            "l < 4·w: w = l/4",
            "group: A_l = n·t_e·l_eff, A_t = t_e·l_t",
            "R_n = 0.60·F_EXX·max(A_l + A_t, 0.85·A_l + 1.5·A_t)",
            "groove welds: A_we = n·t_e·l; tension (CJP): R_n = F_EXX·A_we",
            "groove shear and PJP tension: R_n = 0.60·F_EXX·A_we",
            "PJP compression: R_n = 0.90·F_EXX·A_we",
            "φ = 0.75, Ω = 2.00; PJP tension and compression: φ = 0.80, Ω = 1.88",
        ),
        assumptions=(
            "Only the weld metal is checked.",
            "Fillet welds have equal legs unless a throat is given.",
        ),
        limitations=(
            "Groove welds also need the check of the base metal: for tension and shear with mechanical/G-7742. The base metal of fillet welds does not need its own check.",
            "For cold-worked austenitic steel the base metal counts with its annealed strength next to the weld.",
            "The least weld sizes of Tables J2.3 and J2.4 are not checked.",
            "The filler metal must resist corrosion at least as well as the base metal.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections J2.1, J2.2 and J2.4, equations J2-1 to J2-6, Table J2.5",
                note="Weld metal strength, effective length and direction of the force. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7742",
            "mechanical/G-7732",
            "mechanical/G-7739",
        ),
        formula=_formula,
    )
)
