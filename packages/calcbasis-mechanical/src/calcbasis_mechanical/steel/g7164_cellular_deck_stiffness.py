"""mechanical/G-7164 — shear stiffness of a cellular steel deck diaphragm, AISI S310-20 D1.5 and D5.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import (
    SIDELAP,
    SUPPORT,
    check_profile,
    connection_params,
    flexibility,
    panel_params,
    perforated_stiffness,
    positions,
    s310,
    slip_constant,
)
from ._aisi_s100 import E_STEEL

CALC_ID = "mechanical/G-7164"
_THIN, _THICK = 0.86, 1.63


def _formula(v, ctx):
    t, tb, pitch = v["thickness"], v["plate_thickness"], v["pitch"]
    solid = check_profile(v, CALC_ID)
    if not _THIN <= t <= _THICK * 1.001:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the top deck must be {_THIN} to {_THICK} mm thick. No result is returned.",
            hint="Other thicknesses of cellular deck need tests.",
        )
    edge = v["bottom_flat"] / 2.0 if v["fastener_to_web"] is None else v["fastener_to_web"]
    if 2.0 * edge > v["bottom_flat"] * 1.001:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: fastener_to_web is more than half of the bottom flat. No result is returned.",
            hint="Measure from the row of fasteners to the nearest web.",
        )
    outside = v["bottom_flat"] - 2.0 * edge
    spacing, developed = pitch - outside, solid - outside
    band, ratio = v["plate_band"], v["plate_open_ratio"]
    if (band > 0.0) != (ratio is not None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: plate_band and plate_open_ratio go together. No result is returned.",
            hint="Leave both out for a plate without holes.",
        )
    if band > spacing:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: plate_band is wider than the {spacing:.0f} mm between the rows of fasteners. No result is returned.",
            hint="Add up the bands with holes between two rows of fasteners.",
        )
    width = spacing + (band * (1.0 / perforated_stiffness(ratio) - 1.0) if band else 0.0)
    xe = positions(v["end_fasteners"], v["cover_width"], CALC_ID, "end_fasteners")
    interior = v["interior_fasteners"]
    xp = positions(interior, v["cover_width"], CALC_ID, "interior_fasteners") if interior else xe
    s_f = flexibility(v, "support_connection", SUPPORT, "support_flexibility", t + tb, CALC_ID)
    s_s = flexibility(v, "sidelap_connection", SIDELAP, "sidelap_flexibility", min(t, tb), CALC_ID)
    slip = slip_constant(v, xe, xp, s_f, s_s)
    top_only = 2.6 * developed / pitch
    share = 1.0 / (1.0 + developed * tb / (width * t))
    shear = top_only * share
    g = E_STEEL / 1e3 * t / (shear + slip)
    if slip > 3.0 * shear:
        ctx.warn("slip", "Slip at the fasteners gives most of the flexibility. More side lap connections help most.")
    return {
        "shear_stiffness": g,
        "flexibility": 1.0 / g,
        "top_deck_share": share,
        "shear_part": shear,
        "slip_part": slip,
        "row_spacing": spacing,
        "developed_width": developed,
        "plate_width": width,
        "support_flexibility_used": s_f,
        "sidelap_flexibility_used": s_s,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cellular steel deck diaphragm: shear stiffness G' (AISI S310)",
        version="1.0.0",
        summary=(
            "Shear stiffness G' of a diaphragm of cellular deck, a fluted sheet on a flat bottom plate, with or without holes "
            "in the plate, from shear shared by both sheets and slip at the fasteners."
        ),
        keywords=(
            "cellular deck diaphragm stiffness",
            "cellular acoustic deck shear stiffness G prime",
            "steel deck with bottom plate diaphragm",
            "AISI S310 D5.3 cellular deck",
            "闭口 蜂窝 压型钢板 底板 横隔板 刚度",
            "带底板 压型钢板 剪切刚度",
            "吸声 底板 穿孔 钢承板 蒙皮刚度 AISI S310",
        ),
        inputs=(
            *panel_params(),
            Param(
                "plate_thickness",
                "Base steel thickness of the bottom plate.",
                unit="mm",
                symbol="t_b",
                hard_min=_THIN,
                hard_max=_THICK,
            ),
            Param(
                "fastener_to_web",
                "Distance from a row of fasteners between deck and plate to the nearest web. Half of the bottom flat if left "
                "out: one row at the centre of each valley.",
                unit="mm",
                symbol="e",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "plate_band",
                "Total width of the bands with holes in the plate between two rows of fasteners.",
                unit="mm",
                symbol="w_dp",
                hard_min=0.0,
                default=0.0,
                default_reason="Plate without holes.",
            ),
            Param(
                "plate_open_ratio",
                "Area of the holes over the area of the band in the plate.",
                unit="1",
                symbol="p_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.58,
            ),
            *connection_params(cellular=True),
        ),
        outputs=(
            Output("shear_stiffness", "Shear stiffness of the diaphragm.", "kN/mm", "G'"),
            Output("flexibility", "Shear flexibility, 1/G'.", "mm/kN", "F"),
            Output("top_deck_share", "Part of the shear in the fluted sheet.", "1", "ρ"),
            Output("shear_part", "Part from shear in both sheets.", "1", "A_a", intermediate=True),
            Output("slip_part", "Part from slip at the connections.", "1", "C", intermediate=True),
            Output("row_spacing", "Distance between the rows over one flute.", "mm", "w_d", intermediate=True),
            Output("developed_width", "Developed width between these rows.", "mm", "s", intermediate=True),
            Output("plate_width", "Equivalent width of the plate.", "mm", "d_b", intermediate=True),
            Output("support_flexibility_used", "Flexibility of a support fastener.", "mm/kN", "S_f", intermediate=True),
            Output(
                "sidelap_flexibility_used", "Flexibility of a side lap connection.", "mm/kN", "S_s", intermediate=True
            ),
        ),
        formulas=(
            "G' = E·t/(A_a + C)",
            "A_a = 2.6·(s/d)·ρ, ρ = 1/(1 + s·t_b/(d_b·t))",
            "s = 2·e + 2·w_w + f, w_d = d − (b_f − 2·e)",
            "d_b = w_d + w_dp·(1/k − 1)",
            "k = 0.9 + p_o² − 1.875·p_o (0.2 ≤ p_o ≤ 0.58), 1 − 2.175·p_o (p_o < 0.2)",
            "C = E·t/w·2·L·S_f/(2·Σ|x_e|/w + n_p·Σ|x_p|/w + 2·n_s·S_f/S_s)",
            "S_f from t + t_b, S_s from the thinner sheet",
        ),
        assumptions=(
            "E = 203 000 MPa. The closed cells keep the panel ends from warping.",
            "The support fasteners go through the fluted sheet and the plate.",
            "The side lap fastener holds the thinner of the two sheets.",
        ),
        limitations=(
            "Fluted sheet without holes. No insulation under the deck and no concrete.",
            "For fasteners in a band with holes, choose tested flexibilities.",
            "The strength needs mechanical/G-7131 with the total thickness at the support fasteners.",
        ),
        sources=(s310("D1.5, D5.1.1, D5.2, D5.3 and appendix 1.6 with commentary"),),
        related=("mechanical/G-7132", "mechanical/G-7131", "mechanical/G-7163"),
        formula=_formula,
    )
)
