"""mechanical/G-6002 — column web panel in shear, EN 1993-1-8 6.2.6.1 with the web panel shear force of 5.3(3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6002"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-8:2005, Eurocode 3: Design of steel structures, part 1-8: Design of joints",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.6.1 (6.7), (6.8), 6.2.6.1(1), (6), (11), (13); 5.3(3) (5.3), with AC2",
    note="Valid for d_c/t_w ≤ 69ε (AC2). Unstiffened web panel: V_wp,Rd = 0.9f_y,wc·A_vc/(√3·γ_M0). Transverse "
    "stiffeners in both the compression and the tension zone add V_wp,add,Rd = 4M_pl,fc,Rd/d_s ≤ (2M_pl,fc,Rd + "
    "2M_pl,st,Rd)/d_s. A supplementary web plate increases A_vc by b_s·t_wc; a second plate on the other side adds "
    "nothing more; t_s ≥ t_wc and b_s < 40εt_s. Web panel shear force V_wp,Ed = (M_b1,Ed − M_b2,Ed)/z − "
    "(V_c1,Ed − V_c2,Ed)/2. Method cited; text not reproduced. Checked against the text of EN 1993-1-8:2005 (BS EN "
    "copy with the corrigenda) on 2026-12-19; clause numbers differ in the 2024 edition.",
)


def _formula(v, ctx):
    fy = v["web_yield"]
    tw = v["web_thickness"]
    eps = math.sqrt(235.0 / fy)
    slender = v["web_depth"] / tw
    limit = 69.0 * eps
    if slender > limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: d_c/t_w = {slender:.1f} exceeds 69ε = {limit:.1f}, outside 6.2.6.1. No result is returned.",
            hint="6.2.6.1(1) limits the column web slenderness; check the web for shear buckling to EN 1993-1-5.",
        )
    avc = v["shear_area"]
    plates = int(v["supplementary_plates"])
    if plates > 0:
        bs, ts = v["plate_width"], v["plate_thickness"]
        if bs is None or ts is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a supplementary web plate needs plate_width and plate_thickness. No result is returned.",
                hint="b_s and t_s of figure 6.5.",
            )
        if ts < tw:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: t_s = {ts:g} mm is less than t_wc = {tw:g} mm, against 6.2.6.1(11). No result is returned.",
                hint="Use a plate at least as thick as the column web.",
            )
        if bs >= 40.0 * eps * ts:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: b_s = {bs:g} mm is not less than 40εt_s = {40.0 * eps * ts:.0f} mm, against "
                "6.2.6.1(13). No result is returned.",
                hint="Use a narrower or thicker plate.",
            )
        avc += bs * tw
    gm0 = v["gamma_m0"]
    base = 0.9 * fy * avc / (math.sqrt(3.0) * gm0) / 1000.0
    out = {
        "base_resistance": base,
        "effective_shear_area": avc,
        "slenderness": slender,
        "slenderness_limit": limit,
    }
    add = 0.0
    stiff = [v["stiffener_spacing"], v["flange_plastic_moment"], v["stiffener_plastic_moment"]]
    if any(x is not None for x in stiff):
        if any(x is None for x in stiff):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the stiffener addition needs stiffener_spacing, flange_plastic_moment and "
                "stiffener_plastic_moment. No result is returned.",
                hint="d_s, M_pl,fc,Rd and M_pl,st,Rd of 6.2.6.1(4).",
            )
        ds = v["stiffener_spacing"]
        mfc, mst = v["flange_plastic_moment"], v["stiffener_plastic_moment"]
        add = min(4.0 * mfc / ds, (2.0 * mfc + 2.0 * mst) / ds) * 1000.0
        out["stiffener_addition"] = add
    out["shear_resistance"] = base + add
    ved = v["design_shear"]
    if ved is None and v["beam_moment_1"] is not None:
        if v["lever_arm"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: V_wp,Ed from the beam moments needs lever_arm. No result is returned.",
                hint="z is the lever arm of 6.2.7.",
            )
        ved = (v["beam_moment_1"] - v["beam_moment_2"]) / v["lever_arm"] * 1000.0 - (
            v["column_shear_1"] - v["column_shear_2"]
        ) / 2.0
        out["design_shear"] = ved
    if ved is not None:
        out["utilization"] = abs(ved) / out["shear_resistance"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column web panel in shear V_wp,Rd with stiffeners and supplementary web plates (EN 1993-1-8 6.2.6.1)",
        version="1.0.0",
        summary=(
            "Design plastic shear resistance of a beam-to-column joint's column web panel to EN 1993-1-8 6.2.6.1: "
            "the unstiffened web, the increase from transverse stiffeners in both the compression and tension zones, "
            "and the larger shear area of a supplementary web plate. The web panel shear force can be entered or "
            "found from the beam moments and column shears by (5.3)."
        ),
        keywords=(
            "EN 1993-1-8 6.2.6.1",
            "column web panel in shear",
            "Vwp,Rd",
            "supplementary web plate",
            "transverse stiffener",
            "beam-to-column joint",
            "欧标",
            "欧标柱腹板受剪",
            "梁柱节点腹板区",
            "贴板",
            "横向加劲肋增强",
        ),
        inputs=(
            Param("web_depth", "Clear depth d_c of the column web.", unit="mm", symbol="d_c", **_POS),
            Param("web_thickness", "Column web thickness t_wc.", unit="mm", symbol="t_wc", **_POS),
            Param("web_yield", "Yield strength f_y,wc of the column web.", unit="MPa", symbol="f_y,wc", **_POS),
            Param(
                "shear_area",
                "Shear area A_vc of the column (EN 1993-1-1 6.2.6(3)).",
                unit="mm**2",
                symbol="A_vc",
                **_POS,
            ),
            Param(
                "supplementary_plates",
                "Number of supplementary web plates (0, 1 or 2); only one adds to A_vc.",
                kind="choice",
                choices=("0", "1", "2"),
                default="0",
                default_reason="unreinforced web unless plates are entered",
            ),
            Param(
                "plate_width",
                "Width b_s of the supplementary web plate.",
                unit="mm",
                symbol="b_s",
                required=False,
                **_POS,
            ),
            Param(
                "plate_thickness",
                "Thickness t_s of the supplementary web plate.",
                unit="mm",
                symbol="t_s",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_spacing",
                "Distance d_s between the centrelines of the transverse stiffeners.",
                unit="mm",
                symbol="d_s",
                required=False,
                **_POS,
            ),
            Param(
                "flange_plastic_moment",
                "Plastic moment resistance M_pl,fc,Rd of a column flange.",
                unit="kN*m",
                symbol="M_pl,fc,Rd",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_plastic_moment",
                "Plastic moment resistance M_pl,st,Rd of a stiffener.",
                unit="kN*m",
                symbol="M_pl,st,Rd",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "design_shear", "Web panel shear force V_wp,Ed, if known.", unit="kN", symbol="V_wp,Ed", required=False
            ),
            Param(
                "beam_moment_1",
                "Beam moment M_b1,Ed at the web panel periphery (figure 5.6), for (5.3).",
                unit="kN*m",
                symbol="M_b1,Ed",
                required=False,
            ),
            Param(
                "beam_moment_2",
                "Beam moment M_b2,Ed on the other side (0 for a single-sided joint).",
                unit="kN*m",
                symbol="M_b2,Ed",
                default=0.0,
                default_reason="single-sided joint",
            ),
            Param("lever_arm", "Lever arm z of 6.2.7, for (5.3).", unit="mm", symbol="z", required=False, **_POS),
            Param(
                "column_shear_1",
                "Column shear V_c1,Ed at the web panel periphery.",
                unit="kN",
                symbol="V_c1,Ed",
                default=0.0,
                default_reason="column shears neglected unless entered",
            ),
            Param(
                "column_shear_2",
                "Column shear V_c2,Ed at the other periphery.",
                unit="kN",
                symbol="V_c2,Ed",
                default=0.0,
                default_reason="column shears neglected unless entered",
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
            Output("shear_resistance", "V_wp,Rd including any stiffener addition.", "kN", "V_wp,Rd"),
            Output("base_resistance", "0.9f_y,wc·A_vc/(√3·γ_M0).", "kN", "V_wp,0"),
            Output("stiffener_addition", "V_wp,add,Rd from transverse stiffeners (6.8).", "kN", "V_wp,add,Rd"),
            Output("design_shear", "V_wp,Ed from (5.3).", "kN", "V_wp,Ed"),
            Output("utilization", "|V_wp,Ed|/V_wp,Rd.", "1"),
            Output(
                "effective_shear_area", "A_vc with the supplementary plate.", "mm**2", "A_vc,eff", intermediate=True
            ),
            Output("slenderness", "d_c/t_w.", "1", "d_c/t_w", intermediate=True),
            Output("slenderness_limit", "69ε.", "1", "69ε", intermediate=True),
        ),
        formulas=(
            "V_wp,Rd = 0.9f_y,wc·A_vc/(√3·γ_M0) + V_wp,add,Rd",
            "V_wp,add,Rd = 4M_pl,fc,Rd/d_s ≤ (2M_pl,fc,Rd + 2M_pl,st,Rd)/d_s",
            "A_vc,eff = A_vc + b_s·t_wc",
            "d_c/t_w ≤ 69ε,   ε = √(235/f_y,wc)",
            "V_wp,Ed = (M_b1,Ed − M_b2,Ed)/z − (V_c1,Ed − V_c2,Ed)/2",
        ),
        assumptions=(
            "Single-sided joint, or double-sided joint with beams of similar depth (6.2.6.1(2)).",
            "The stiffener addition needs transverse stiffeners in both the compression and the tension zone.",
            "Supplementary plates meet 6.2.6.1(8) to (12): same steel grade, width to the root radius or weld toe, length "
            "over the effective widths, and welds designed for the forces.",
        ),
        limitations=(
            "Diagonal stiffeners are designed to EN 1993-1-1 (6.2.6.1(5)) and are not covered.",
            "Beams of unequal depth on a double-sided unstiffened joint need the actual shear distribution (5.3(10)).",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-6003", "mechanical/G-1215", "mechanical/G-6001", "mechanical/G-6004"),
        formula=_formula,
    )
)
