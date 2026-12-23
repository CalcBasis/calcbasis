"""mechanical/G-7163 — shear stiffness of a perforated (acoustic) fluted deck diaphragm, AISI S310-20 D5.1.2 and appendix 1.6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import (
    SIDELAP,
    SUPPORT,
    SUPPORT_FACTOR,
    check_profile,
    connection_params,
    flexibility,
    mean_warping,
    panel_params,
    perforated_stiffness,
    positions,
    s310,
    slip_constant,
    warping,
)
from ._aisi_s100 import E_STEEL

CALC_ID = "mechanical/G-7163"


def _band(name, text, symbol):
    return Param(
        name,
        text,
        unit="mm",
        symbol=symbol,
        hard_min=0.0,
        default=0.0,
        default_reason="No holes in this part of the profile.",
    )


def _formula(v, ctx):
    t, length = v["thickness"], v["panel_length"]
    solid = check_profile(v, CALC_ID)
    parts = (("top_flat", "top_band"), ("bottom_flat", "bottom_band"), ("web_flat", "web_band"))
    for flat, band in parts:
        if v[band] > v[flat]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {band} is wider than {flat}. No result is returned.",
                hint="Enter the width of the band with holes, measured over the outer holes.",
            )
    if not any(v[band] for _, band in parts):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no band with holes is given. No result is returned.",
            hint="Enter top_band, bottom_band or web_band, or use mechanical/G-7132 for deck without holes.",
        )
    k = perforated_stiffness(v["open_ratio"])
    loss = 1.0 / k - 1.0
    developed = solid + (v["bottom_band"] + 2.0 * v["web_band"] + v["top_band"]) * loss
    widened = tuple(v[flat] * (1.0 + (v[band] / v[flat]) ** 3 * loss) ** (1.0 / 3.0) for flat, band in parts)

    xe = positions(v["end_fasteners"], v["cover_width"], CALC_ID, "end_fasteners")
    interior = v["interior_fasteners"]
    xp = positions(interior, v["cover_width"], CALC_ID, "interior_fasteners") if interior else xe
    s_f = flexibility(v, "support_connection", SUPPORT, "support_flexibility", t, CALC_ID)
    s_s = flexibility(v, "sidelap_connection", SIDELAP, "sidelap_flexibility", t, CALC_ID)
    wood = v["support_connection"] == "wood_screw_or_nail"
    lap = 0.5 if wood else (s_f / s_s if v["lap"] == "up" else 1.0)
    support = SUPPORT_FACTOR.get(int(v["spans"]), 0.58)
    slip = slip_constant(v, xe, xp, s_f, s_s)

    def stiffness(width, values):
        warp = mean_warping(xe, v["pitch"], values, CALC_ID)
        shear, end = 2.6 * width / v["pitch"], support * warp / length
        return E_STEEL / 1e3 * t / (shear + end + slip) * lap, shear, end, warp

    g, shear, end, warp = stiffness(developed, warping(v, widened))
    g_solid = stiffness(solid, warping(v))[0]
    if v["open_ratio"] < 0.2:
        ctx.warn(
            "low_open_ratio",
            "The open area is below 20 %. The stiffness ratio then follows the straight line of the commentary.",
        )
    return {
        "shear_stiffness": g,
        "solid_stiffness": g_solid,
        "stiffness_ratio": g / g_solid,
        "band_stiffness": k,
        "developed_width": developed,
        "warping_length": warp / 1e3,
        "shear_part": shear,
        "warping_part": end,
        "slip_part": slip,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Perforated acoustic steel deck: diaphragm shear stiffness G' (AISI S310)",
        version="1.0.0",
        summary=(
            "Shear stiffness G' of a diaphragm of fluted steel deck with bands of holes in the webs or flats, from a wider "
            "equivalent profile, compared with the same deck without holes."
        ),
        keywords=(
            "acoustic deck diaphragm stiffness",
            "perforated steel deck shear stiffness G prime",
            "perforated web roof deck diaphragm",
            "AISI S310 D5.1.2 perforated elements",
            "穿孔 压型钢板 横隔板 剪切刚度",
            "吸声 屋面板 穿孔 蒙皮刚度",
            "穿孔率 开孔率 压型板 刚度折减 AISI S310",
        ),
        inputs=(
            *panel_params(),
            *connection_params(),
            Param(
                "open_ratio",
                "Area of the holes over the area of the band. For round holes in a 60° pattern it is 0.9069·(hole/spacing)².",
                unit="1",
                symbol="p_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.58,
            ),
            _band("web_band", "Width of the band with holes in each web.", "W_p"),
            _band("top_band", "Width of the band with holes in the top flat.", "F_p"),
            _band("bottom_band", "Width of the band with holes in the whole bottom flat.", "E_p"),
        ),
        outputs=(
            Output("shear_stiffness", "Shear stiffness of the diaphragm.", "kN/mm", "G'"),
            Output("solid_stiffness", "Shear stiffness of the same deck without holes.", "kN/mm", "G'_0"),
            Output("stiffness_ratio", "Stiffness with holes over stiffness without.", "1", "r_G"),
            Output("band_stiffness", "Stiffness of a band with holes over solid sheet.", "1", "k", intermediate=True),
            Output("developed_width", "Equivalent developed width of one flute.", "mm", "s", intermediate=True),
            Output("warping_length", "Warping value D.", "m", "D", intermediate=True),
            Output("shear_part", "Part from shear in the sheet.", "1", "c_1", intermediate=True),
            Output("warping_part", "Part from warping at the panel ends.", "1", "c_2", intermediate=True),
            Output("slip_part", "Part from slip at the connections.", "1", "C", intermediate=True),
        ),
        formulas=(
            "k = 0.9 + p_o² − 1.875·p_o (0.2 ≤ p_o ≤ 0.58), 1 − 2.175·p_o (p_o < 0.2)",
            "s = b_f + 2·w_w + f + (E_p + 2·W_p + F_p)·(1/k − 1)",
            "Warping: each flat b becomes b·K^(1/3), K = 1 + A³·(1/k − 1)",
            "A = width of the band with holes over the width of the flat",
            "G' = E·t·K_l/(2.6·s/d + γ_c·D/L + C)",
        ),
        assumptions=(
            "E = 203 000 MPa. γ_c, C, D and the lap factor K_l are those of mechanical/G-7132.",
            "The wider flats count only in the frame deflections of one flute, not in its spring constants.",
            "One hole pattern for all bands.",
        ),
        limitations=(
            "The formulas for the fasteners hold outside the bands with holes. In a band, choose tested flexibilities.",
            "Without concrete, not cellular. The strength needs mechanical/G-7131.",
        ),
        sources=(s310("D5.1.1, D5.1.2, D5.2, appendix 1.4 and 1.6 with commentary"),),
        related=("mechanical/G-7132", "mechanical/G-7131", "mechanical/G-7164"),
        formula=_formula,
    )
)
