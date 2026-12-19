"""mechanical/G-3307 — members restrained along the tension flange: N_crT, C_m, C_n and taper factor, EN 1993-1-1 BB.3.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3307"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="Annex BB.3.3.1 (BB.13), BB.3.3.2 (BB.14), (BB.15), BB.3.3.3 (BB.16), (BB.17), with AC2",
    note="For I-sections with lateral restraint to the tension flange between torsional restraints at spacing L_t: "
    "N_crT = (1/i_s²)(π²EI_za²/L_t² + π²EI_w/L_t² + GI_T), i_s² = i_y² + i_z² + a²; N_crE = π²EI_z/L_t²; η = N_crE/N_crT; "
    "C_m = 1/(B_0 + B_1β_t + B_2β_t²), B_0 = (1 + 10η)/(1 + 20η), B_1 = 5√η/(π + 10√η), B_2 = 0.5/(1 + π√η) − "
    "0.5/(1 + 20η); β_t = smaller/larger end moment, positive when compressing the unrestrained flange, not below −1. "
    "C_n = 12/[R_1 + 3R_2 + 4R_3 + 3R_4 + R_5 + 2(R_S − R_E)], R = (M_y,Ed + aN_Ed)/(f_yW_pl,y), only positive R and "
    "(R_S − R_E). Taper factor for h ≥ 1.2b and h/t_f ≥ 20: c = 1 + 3/(h/t_f − 9)·(h_max/h_min − 1)^(2/3) (tapered), "
    "1 + 3/(h/t_f − 9)·(h_h/h_s)^(2/3)·√(L_h/L_y) (haunched). Method cited; text not reproduced. Checked against the "
    "text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-19.",
)


def _formula(v, ctx):
    e, g = v["elastic_modulus"], v["shear_modulus"]
    lt = v["torsional_spacing"] * 1000.0
    a = v["restraint_offset"]
    iz = v["inertia_z"]
    area = v["area"]
    is2 = (v["inertia_y"] + iz) / area + a * a
    ncrt = (
        (
            math.pi**2 * e * iz * a * a / lt**2
            + math.pi**2 * e * v["warping_constant"] / lt**2
            + g * v["torsion_constant"]
        )
        / is2
        / 1000.0
    )
    ncre = math.pi**2 * e * iz / lt**2 / 1000.0
    eta = ncre / ncrt
    out = {"torsional_critical_force": ncrt, "euler_force": ncre, "eta": eta, "polar_radius": math.sqrt(is2)}
    if v["end_moment_ratio"] is not None:
        bt = v["end_moment_ratio"]
        if bt < -1.0:
            bt = -1.0
            ctx.warn("beta_limited", "β_t is below −1.0 and is taken as −1.0.")
        b0 = (1.0 + 10.0 * eta) / (1.0 + 20.0 * eta)
        b1 = 5.0 * math.sqrt(eta) / (math.pi + 10.0 * math.sqrt(eta))
        b2 = 0.5 / (1.0 + math.pi * math.sqrt(eta)) - 0.5 / (1.0 + 20.0 * eta)
        out["linear_factor"] = 1.0 / (b0 + b1 * bt + b2 * bt * bt)
    r_values = [v[f"r{i}"] for i in range(1, 6)]
    if any(r is not None for r in r_values):
        if any(r is None for r in r_values):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: C_n needs all of R_1 to R_5. No result is returned.",
                hint="R = (M_y,Ed + aN_Ed)/(f_y·W_pl,y) at the ends, quarter points and mid-length.",
            )
        pos = [max(r, 0.0) for r in r_values]
        r_e = max(pos[0], pos[4])
        r_s = max(v["r_max"] if v["r_max"] is not None else max(pos), max(pos))
        den = pos[0] + 3.0 * pos[1] + 4.0 * pos[2] + 3.0 * pos[3] + pos[4] + 2.0 * max(r_s - r_e, 0.0)
        if den <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no positive R: the unrestrained flange is not in compression. No result is returned.",
                hint="Only positive R values enter (BB.14).",
            )
        out["nonlinear_factor"] = 12.0 / den
    if v["taper"] is not None:
        if v["depth"] is None or v["flange_thickness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the taper factor needs depth and flange_thickness. No result is returned.",
                hint="Use the shallowest section.",
            )
        ratio = v["depth"] / v["flange_thickness"]
        if ratio < 20.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: h/t_f = {ratio:.1f} < 20, outside BB.3.3.3. No result is returned.",
                hint="The taper factor needs h/t_f ≥ 20.",
            )
        base = 3.0 / (ratio - 9.0)
        if v["taper"] == "tapered":
            if v["depth_max"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: tapered needs depth_max (h_min is depth). No result is returned.",
                    hint="h_max within L_y.",
                )
            out["taper_factor"] = 1.0 + base * (v["depth_max"] / v["depth"] - 1.0) ** (2.0 / 3.0)
        else:
            need = [v[k] for k in ("haunch_depth", "haunch_length", "restrained_length")]
            if any(x is None for x in need):
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: haunched needs haunch_depth, haunch_length and restrained_length. No result is returned.",
                    hint="h_h, L_h and L_y of figure BB.6.",
                )
            out["taper_factor"] = 1.0 + base * (v["haunch_depth"] / v["depth"]) ** (2.0 / 3.0) * math.sqrt(
                v["haunch_length"] / (v["restrained_length"] * 1000.0)
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Members restrained along the tension flange: N_crT, C_m, C_n and taper factor (EN 1993-1-1 BB.3.3)",
        version="1.0.0",
        summary=(
            "For I-section members whose tension flange is laterally restrained (for example rafters by purlins) "
            "between torsional restraints: the elastic critical torsional buckling force N_crT, and the modification "
            "factors C_m (linear moment gradient, BB.13) and C_n (non-linear gradient, BB.14) and the taper factor c "
            "(BB.16, BB.17) that enter the stable lengths L_s of annex BB.3."
        ),
        keywords=(
            "EN 1993-1-1 annex BB.3.3",
            "tension flange restraint",
            "constrained axis torsional buckling",
            "NcrT",
            "Cm Cn modification factor",
            "taper factor haunch",
            "欧标",
            "受拉翼缘约束",
            "约束轴扭转屈曲",
            "加腋",
            "檩条约束屋面梁",
        ),
        inputs=(
            Param("torsional_spacing", "Distance L_t between torsional restraints.", unit="m", symbol="L_t", **_POS),
            Param("area", "Cross-section area A.", unit="mm**2", symbol="A", **_POS),
            Param("inertia_y", "Major-axis second moment of area I_y.", unit="mm**4", symbol="I_y", **_POS),
            Param("inertia_z", "Minor-axis second moment of area I_z.", unit="mm**4", symbol="I_z", **_POS),
            Param("warping_constant", "Warping constant I_w.", unit="mm**6", symbol="I_w", **_POS),
            Param("torsion_constant", "Torsion constant I_T.", unit="mm**4", symbol="I_T", **_POS),
            Param(
                "restraint_offset",
                "Distance a between the member centroid and the centroid of the restraining members (purlins).",
                unit="mm",
                symbol="a",
                hard_min=0.0,
            ),
            Param(
                "end_moment_ratio",
                "β_t: smaller over larger end moment, positive when both compress the unrestrained flange. Optional.",
                symbol="β_t",
                required=False,
                hard_max=1.0,
            ),
            Param("r1", "R_1 at one end, for C_n.", symbol="R_1", required=False),
            Param("r2", "R_2 at the quarter point.", symbol="R_2", required=False),
            Param("r3", "R_3 at mid-length.", symbol="R_3", required=False),
            Param("r4", "R_4 at the other quarter point.", symbol="R_4", required=False),
            Param("r5", "R_5 at the other end.", symbol="R_5", required=False),
            Param(
                "r_max",
                "R_S, the largest R anywhere in the length, if above R_1 to R_5. Optional.",
                symbol="R_S",
                required=False,
            ),
            Param(
                "taper",
                "tapered or haunched, for the taper factor c. Optional.",
                kind="choice",
                choices=("tapered", "haunched"),
                required=False,
            ),
            Param(
                "depth",
                "Depth of the shallowest section (h_min or h_s).",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param(
                "flange_thickness",
                "Flange thickness t_f of the shallowest section.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
            Param("depth_max", "h_max of a tapered segment.", unit="mm", symbol="h_max", required=False, **_POS),
            Param(
                "haunch_depth", "Additional depth h_h of the haunch.", unit="mm", symbol="h_h", required=False, **_POS
            ),
            Param(
                "haunch_length", "Length L_h of the haunch within L_y.", unit="mm", symbol="L_h", required=False, **_POS
            ),
            Param(
                "restrained_length",
                "Length L_y between lateral restraints of the compression flange.",
                unit="m",
                symbol="L_y",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "E.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="E = 210000 MPa in EN 1993-1-1 3.2.6",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "G.",
                unit="MPa",
                symbol="G",
                default=81000.0,
                default_reason="G ≈ 81000 MPa in EN 1993-1-1 3.2.6",
                **_POS,
            ),
        ),
        outputs=(
            Output("torsional_critical_force", "N_crT with the tension flange restrained.", "kN", "N_crT"),
            Output("euler_force", "N_crE = π²EI_z/L_t².", "kN", "N_crE"),
            Output("eta", "η = N_crE/N_crT.", "1", "η"),
            Output("linear_factor", "C_m (BB.13).", "1", "C_m"),
            Output("nonlinear_factor", "C_n (BB.14).", "1", "C_n"),
            Output("taper_factor", "Taper factor c (BB.16 or BB.17).", "1", "c"),
            Output("polar_radius", "i_s = √(i_y² + i_z² + a²).", "mm", "i_s", intermediate=True),
        ),
        formulas=(
            "N_crT = [π²E(I_za² + I_w)/L_t² + GI_T]/i_s²",
            "i_s² = i_y² + i_z² + a²",
            "η = N_crE/N_crT,   N_crE = π²EI_z/L_t²",
            "C_m = 1/(B_0 + B_1β_t + B_2β_t²)",
            "B_0 = (1 + 10η)/(1 + 20η),   B_1 = 5√η/(π + 10√η),   B_2 = 0.5/(1 + π√η) − 0.5/(1 + 20η)",
            "C_n = 12/[R_1 + 3R_2 + 4R_3 + 3R_4 + R_5 + 2(R_S − R_E)]",
            "tapered: c = 1 + 3/(h/t_f − 9)·(h_max/h_min − 1)^(2/3)",
            "haunched: c = 1 + 3/(h/t_f − 9)·(h_h/h_s)^(2/3)·√(L_h/L_y)",
        ),
        assumptions=(
            "Doubly symmetric I-section; the restraint centroid is at distance a from the member centroid.",
            "Only positive R values and a positive (R_S − R_E) enter C_n; R_E is the larger of R_1 and R_5.",
        ),
        limitations=(
            "The critical moment with tension flange restraint (SCI P164 type) is not given; annex BB uses N_crT and the "
            "factors above in the stable lengths (see G-4506).",
            "The taper factor applies for h ≥ 1.2b and h/t_f ≥ 20 (h/t_f checked, h/b not).",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4506", "mechanical/G-4409", "mechanical/G-3301"),
        formula=_formula,
    )
)
