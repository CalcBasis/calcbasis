"""mechanical/G-6007 — column web doubler plate for panel-zone shear, AISC 360 J10.6 and J10.9."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import BASIS
from .g6001_aisc_panel_zone_shear import AISC_J10_6, ALPHA, panel_zone

CALC_ID = "mechanical/G-6007"
SIDES = ("one_side", "both_sides")
PHI, OMEGA = 0.90, 1.67
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10_9 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, sections J10.9 and G2.1",
    publisher="AISC",
    license_status="method_cited",
    section="J10.9 (doubler plates); G2.1(b)(1) (C_v1 = 1 for h/t ≤ 1.10√(k_v·E/F_y)); G2.1(b)(2) (k_v = 5.34 "
    "without transverse stiffeners)",
    note="J10.9: doubler plates required for shear strength are designed to chapter G; their thickness and "
    "extent provide the additional material needed, and they are welded to develop the proportion of "
    "the total force they carry. Method cited; text not reproduced. Checked against the text of "
    "ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
OWN = Source(
    title="Doubler thickness and edge shear flow from the J10.6 strength deficit",
    publisher="CalcBasis",
    license_status="own_derivation",
    section="Derivation used here",
    note="Each doubler is taken to add 0.60·F_y,dp·d_c·t_dp to R_n, the same yield term as J10-9, without the "
    "axial-force factor and without the column flange term of J10-11, since the plate does not carry the column "
    "axial force and the flanges are already counted for the column. Required added strength ΔR_n = R_r/φ − "
    "R_n,col (LRFD) or Ω·R_r − R_n,col (ASD); total doubler thickness ΔR_n/(0.60·F_y,dp·d_c), split equally "
    "between the plates. The share of R_r carried by the doublers is R_n,dp/(R_n,col + R_n,dp); its shear flow "
    "along each vertical edge of one plate is that share divided by the number of plates and by d_c. Not taken "
    "from AISC Design Guide 13, which was not read.",
)


def _formula(v, ctx):
    fy, dc, tw = v["yield_strength"], v["column_depth"], v["web_thickness"]
    py = fy * v["gross_area"]
    basis = v["design_basis"]
    ratio = ALPHA[basis] * v["axial_force"] * 1000.0 / py
    if ratio > 1.0:
        raise CalcError(
            "out_of_scope",
            f"αP_r/P_y = {ratio:.2f} exceeds 1: the column cannot carry the axial force.",
            hint="Check the axial force, its basis (LRFD or ASD) and the gross area.",
        )
    if v["panel_deformation"] == "considered":
        missing = [n for n in ("flange_width", "flange_thickness", "beam_depth") if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                "With panel-zone deformation considered, the column flange and beam depth are needed.",
                hint="Enter " + ", ".join(missing) + ".",
            )
    rn_col, axial, _ = panel_zone(
        fy, dc, tw, ratio, v["panel_deformation"], v["flange_width"], v["flange_thickness"], v["beam_depth"]
    )
    rr = v["required_shear"] * 1000.0
    rn_needed = rr / PHI if basis == "LRFD" else rr * OMEGA
    fyp = v["doubler_yield_strength"]
    plates = 1 if v["doubler_sides"] == "one_side" else 2
    deficit = max(rn_needed - rn_col, 0.0)
    t_total = deficit / (0.60 * fyp * dc)
    out = {
        "column_strength": rn_col / 1000.0,
        "required_nominal": rn_needed / 1000.0,
        "required_thickness": t_total / plates,
        "axial_factor": axial,
    }
    if deficit == 0.0:
        ctx.warn("no_doubler_needed", "The column web alone has the required panel-zone strength.")
    t_dp = v["doubler_thickness"]
    if t_dp is not None:
        rn_dp = 0.60 * fyp * dc * t_dp * plates
        rn = rn_col + rn_dp
        rc = PHI * rn if basis == "LRFD" else rn / OMEGA
        share = rn_dp / rn
        out.update(
            {
                "doubler_strength": rn_dp / 1000.0,
                "available_strength": rc / 1000.0,
                "utilization": rr / rc,
                "doubler_share": share,
                "edge_shear_flow": rr * share / plates / dc,
            }
        )
        if rr > rc * (1.0 + 1e-12):
            ctx.warn("strength_exceeded", f"R_r is {rr / rc:.2f} times the available strength: thicken the doubler.")
        if v["doubler_depth"] is not None:
            limit = 1.10 * math.sqrt(5.34 * v["elastic_modulus"] / fyp)
            slender = v["doubler_depth"] / t_dp
            out.update({"doubler_slenderness": slender, "slenderness_limit": limit})
            if slender > limit:
                ctx.warn(
                    "doubler_slender",
                    f"h/t_dp = {slender:.1f} > 1.10√(5.34E/F_y) = {limit:.1f}: C_v1 < 1 by G2.1, so the full "
                    "yield term is not reached. Add plug welds or stiffeners, or use a thicker plate.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column web doubler plate for panel-zone shear (AISC 360 J10.6, J10.9)",
        version="1.1.0",
        summary=(
            "Thickness of the doubler plate(s) needed when the column web panel zone of a moment connection is "
            "too weak in shear by AISC 360 section J10.6, and the check of a chosen doubler: added strength, "
            "available panel-zone strength, the share of the shear the doubler takes and the shear flow its edge "
            "welds must develop (J10.9), and the web-slenderness limit of G2.1 for C_v1 = 1. φ = 0.90, Ω = 1.67."
        ),
        keywords=(
            "AISC 360 J10.9",
            "AISC 360 J10.6",
            "doubler plate",
            "web doubler",
            "panel zone",
            "column web reinforcement",
            "moment connection",
            "LRFD",
            "ASD",
            "美标",
            "节点域补强板",
            "柱腹板加厚板",
            "贴板",
            "节点域受剪",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress of the column web.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param("column_depth", "Depth of the column d_c.", unit="mm", symbol="d_c", **_POS),
            Param("web_thickness", "Thickness of the column web t_w.", unit="mm", symbol="t_w", **_POS),
            Param("gross_area", "Gross area of the column A_g.", unit="mm**2", symbol="A_g", **_POS),
            Param(
                "axial_force",
                "Required axial strength of the column on the same basis. Enter 0 for none.",
                unit="kN",
                symbol="P_r",
                hard_min=0.0,
            ),
            Param(
                "panel_deformation",
                "not_considered or considered: whether the frame analysis accounts for inelastic panel-zone "
                "deformation (J10.6(a) or (b)).",
                kind="choice",
                choices=("not_considered", "considered"),
            ),
            BASIS,
            Param(
                "required_shear",
                "Required panel-zone shear R_r on the same basis.",
                unit="kN",
                symbol="R_r",
                **_POS,
            ),
            Param(
                "doubler_yield_strength",
                "Yield stress of the doubler plate F_y,dp.",
                unit="MPa",
                symbol="F_y,dp",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural plate steels lie in this range.",
                **_POS,
            ),
            Param(
                "doubler_sides",
                "one_side: one doubler; both_sides: one on each side of the web, thickness split equally.",
                kind="choice",
                choices=SIDES,
                default="one_side",
                default_reason="a single doubler is the usual first choice",
            ),
            Param(
                "doubler_thickness",
                "Chosen thickness of each doubler t_dp, to check it (optional).",
                unit="mm",
                symbol="t_dp",
                required=False,
                **_POS,
            ),
            Param(
                "doubler_depth",
                "Clear depth of the doubler between the column flange fillets, for the G2.1 slenderness check "
                "(optional).",
                unit="mm",
                symbol="h_dp",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity E.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="AISC 360 value for steel",
                **_POS,
            ),
            Param(
                "flange_width",
                "Column flange width b_cf (deformation considered).",
                unit="mm",
                symbol="b_cf",
                required=False,
                **_POS,
            ),
            Param(
                "flange_thickness",
                "Column flange thickness t_cf (deformation considered).",
                unit="mm",
                symbol="t_cf",
                required=False,
                **_POS,
            ),
            Param(
                "beam_depth",
                "Beam depth d_b (deformation considered).",
                unit="mm",
                symbol="d_b",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("required_thickness", "Doubler thickness needed, per plate.", "mm", "t_dp,req"),
            Output("available_strength", "φ·R_n or R_n/Ω of column web and doubler(s).", "kN", "R_c"),
            Output("utilization", "R_r/R_c with the chosen doubler.", "1"),
            Output("edge_shear_flow", "Shear flow along each vertical edge weld of one doubler.", "N/mm", "q_w"),
            Output(
                "column_strength", "R_n of the column web alone, J10-9 to J10-12.", "kN", "R_n,col", intermediate=True
            ),
            Output("required_nominal", "R_r/φ (LRFD) or Ω·R_r (ASD).", "kN", intermediate=True),
            Output(
                "doubler_strength",
                "0.60·F_y,dp·d_c·t_dp times the number of plates.",
                "kN",
                "R_n,dp",
                intermediate=True,
            ),
            Output("doubler_share", "R_n,dp/(R_n,col + R_n,dp).", "1", intermediate=True),
            Output("axial_factor", "Axial reduction of the column web term.", "1", intermediate=True),
            Output("doubler_slenderness", "h_dp/t_dp.", "1", intermediate=True),
            Output("slenderness_limit", "1.10√(5.34E/F_y,dp).", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "R_n,col from J10-9 to J10-12 (see G-6001)",
            "ΔR_n = R_r/0.90 − R_n,col (LRFD) or 1.67·R_r − R_n,col (ASD)",
            "t_dp,req = ΔR_n/(0.60·F_y,dp·d_c·n_p), n_p = 1 or 2 plates",
            "R_n,dp = 0.60·F_y,dp·d_c·t_dp·n_p; R_c = φ(R_n,col + R_n,dp) or (R_n,col + R_n,dp)/Ω",
            "q_w = R_r·R_n,dp/(R_n,col + R_n,dp)/(n_p·d_c)",
            "C_v1 = 1 when h_dp/t_dp ≤ 1.10√(5.34E/F_y,dp)   (G2.1(b))",
        ),
        assumptions=(
            "The doubler extends the full panel depth d_c and is welded on all edges.",
            "The doubler does not carry the column axial force, so its yield term is not reduced.",
        ),
        limitations=(
            "Seismic doubler rules of AISC 341 (E3.6e, (d_z + w_z)/90) are not covered.",
            "Weld design from the shear flow, and doublers for flange forces (J10.9 compression and tension), "
            "are left to the user.",
        ),
        sources=(AISC_J10_6, AISC_J10_9, OWN),
        related=("mechanical/G-6001", "mechanical/G-6006", "mechanical/G-6009"),
        formula=_formula,
    )
)
