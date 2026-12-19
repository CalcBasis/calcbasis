"""mechanical/G-5211 — effective width of an unstiffened flange under a welded transverse plate, EN 1993-1-8 4.10."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5211"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-8:2005, Eurocode 3: Design of steel structures, part 1-8: Design of joints",
    publisher="CEN",
    license_status="method_cited",
    section="4.10(2) to (5) (4.6a) to (4.8); 6.2.6.4.3 (6.20), with AC2",
    note="Unstiffened I or H section: b_eff = t_w + 2s + 7kt_f, k = (t_f/t_p)(f_y,f/f_y,p) ≤ 1, s = r (rolled) or √2a "
    "(welded); criterion b_eff ≥ (f_y,p/f_u,p)b_p, otherwise the joint should be stiffened. Box or channel sections "
    "with the plate about as wide as the flange: b_eff = 2t_w + 5t_f but ≤ 2t_w + 5kt_f. The flange resistance in "
    "bending is F_fc,Rd = b_eff·t_p·f_y,p/γ_M0 (6.20, beam flange as the plate); the welds carry b_p·t_p·f_y,p/γ_M0 "
    "even if b_eff ≤ b_p. Method cited; text not reproduced. Checked against the text of EN 1993-1-8:2005 (BS EN "
    "copy with the corrigenda) on 2026-12-19; clause numbers differ in the 2024 edition.",
)


def _formula(v, ctx):
    tw, tf, tp, bp = v["web_thickness"], v["flange_thickness"], v["plate_thickness"], v["plate_width"]
    fyf, fyp, fup = v["flange_yield"], v["plate_yield"], v["plate_ultimate"]
    if fup <= fyp:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: f_u,p = {fup:g} MPa is not above f_y,p = {fyp:g} MPa. No result is returned.",
            hint="Enter the plate's ultimate and yield strengths.",
        )
    k = min((tf / tp) * (fyf / fyp), 1.0)
    section = v["section"]
    out = {"strength_ratio": k}
    if section == "box_channel":
        beff = min(2.0 * tw + 5.0 * tf, 2.0 * tw + 5.0 * k * tf)
    else:
        if section == "rolled_i":
            if v["root_radius"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a rolled section needs root_radius. No result is returned.",
                    hint="s = r for rolled I or H sections (4.6c).",
                )
            s = v["root_radius"]
        else:
            if v["flange_weld"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a welded section needs flange_weld. No result is returned.",
                    hint="s = √2a for welded I or H sections (4.6d).",
                )
            s = math.sqrt(2.0) * v["flange_weld"]
        beff = tw + 2.0 * s + 7.0 * k * tf
        need = fyp / fup * bp
        out["required_width"] = need
        if beff < need:
            ctx.warn(
                "stiffen_flange",
                f"b_eff = {beff:.1f} mm < (f_y,p/f_u,p)b_p = {need:.1f} mm: 4.10(3) asks for a stiffened joint.",
            )
    out["effective_width"] = beff
    width = min(beff, bp)
    if beff > bp:
        ctx.warn("width_capped", f"b_eff = {beff:.1f} mm exceeds b_p = {bp:g} mm; F_fc,Rd uses b_p.")
    gm0 = v["gamma_m0"]
    out["flange_resistance"] = width * tp * fyp / gm0 / 1000.0
    out["weld_force"] = bp * tp * fyp / gm0 / 1000.0
    if v["design_force"] is not None:
        out["utilization"] = v["design_force"] / out["flange_resistance"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of an unstiffened flange loaded by a welded transverse plate (EN 1993-1-8 4.10)",
        version="1.0.0",
        summary=(
            "Effective width b_eff of an unstiffened I, H, box or channel flange to which a transverse plate or beam "
            "flange is welded, to EN 1993-1-8 4.10, with the stiffening criterion b_eff ≥ (f_y,p/f_u,p)b_p, the "
            "flange resistance F_fc,Rd of 6.2.6.4.3 and the force the plate welds must carry."
        ),
        keywords=(
            "EN 1993-1-8 4.10",
            "unstiffened flange effective width",
            "transverse plate welded to flange",
            "beff",
            "column flange welded beam",
            "6.2.6.4.3",
            "欧标",
            "无加劲翼缘有效宽度",
            "横向板焊于翼缘",
            "柱翼缘受弯",
        ),
        inputs=(
            Param(
                "section",
                "rolled_i, welded_i or box_channel (plate about as wide as the flange).",
                kind="choice",
                choices=("rolled_i", "welded_i", "box_channel"),
            ),
            Param("web_thickness", "Web thickness t_w of the supporting section.", unit="mm", symbol="t_w", **_POS),
            Param(
                "flange_thickness", "Flange thickness t_f of the supporting section.", unit="mm", symbol="t_f", **_POS
            ),
            Param("flange_yield", "Yield strength f_y,f of the flange.", unit="MPa", symbol="f_y,f", **_POS),
            Param(
                "plate_thickness", "Thickness t_p of the welded plate or beam flange.", unit="mm", symbol="t_p", **_POS
            ),
            Param("plate_width", "Width b_p of the welded plate.", unit="mm", symbol="b_p", **_POS),
            Param("plate_yield", "Yield strength f_y,p of the plate.", unit="MPa", symbol="f_y,p", **_POS),
            Param("plate_ultimate", "Ultimate strength f_u,p of the plate.", unit="MPa", symbol="f_u,p", **_POS),
            Param(
                "root_radius", "Root radius r of a rolled section.", unit="mm", symbol="r", required=False, hard_min=0.0
            ),
            Param(
                "flange_weld",
                "Throat a of the web-to-flange weld of a welded section.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "design_force",
                "Force perpendicular to the flange, if known.",
                unit="kN",
                symbol="F_Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0.",
                symbol="γ_M0",
                default=1.0,
                default_reason="recommended value in EN 1993-1-1 6.1 NOTE 2B",
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_width", "b_eff (4.6a or 4.8).", "mm", "b_eff"),
            Output("required_width", "(f_y,p/f_u,p)b_p of (4.7), I and H sections.", "mm", "b_eff,min"),
            Output("flange_resistance", "F_fc,Rd = b_eff·t_p·f_y,p/γ_M0 (6.20).", "kN", "F_fc,Rd"),
            Output("weld_force", "b_p·t_p·f_y,p/γ_M0, the force for the plate welds (4.10(5)).", "kN", "F_w"),
            Output("utilization", "F_Ed/F_fc,Rd.", "1"),
            Output("strength_ratio", "k = (t_f/t_p)(f_y,f/f_y,p) ≤ 1.", "1", "k", intermediate=True),
        ),
        formulas=(
            "I or H: b_eff = t_w + 2s + 7kt_f,   s = r or √2a",
            "k = (t_f/t_p)(f_y,f/f_y,p) ≤ 1",
            "b_eff ≥ (f_y,p/f_u,p)b_p",
            "box or channel: b_eff = 2t_w + 5t_f ≤ 2t_w + 5kt_f",
            "F_fc,Rd = b_eff·t_p·f_y,p/γ_M0,   F_w = b_p·t_p·f_y,p/γ_M0",
        ),
        assumptions=(
            "b_eff larger than b_p is taken as b_p in F_fc,Rd (own assumption: the plate cannot carry more than its width).",
        ),
        limitations=(
            "4.10(1) also asks for the web resistance (6.2.6.2 or 6.2.6.3, see G-6003); for RHS members use table 7.13.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-6003", "mechanical/G-6002", "mechanical/G-5206", "mechanical/G-5201"),
        formula=_formula,
    )
)
