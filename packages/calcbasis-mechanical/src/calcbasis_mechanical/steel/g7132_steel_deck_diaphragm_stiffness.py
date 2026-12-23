"""mechanical/G-7132 — shear stiffness and deflection of a steel deck diaphragm, AISI S310-20 D5 and appendix 1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import SUPPORT_FACTOR, check_profile, distribution, panel_params, positions, s310, warping
from ._aisi_s100 import E_STEEL

CALC_ID = "mechanical/G-7132"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SUPPORT = {"weld": 1.15, "screw": 1.3, "wood_screw_or_nail": 1.5}
SIDELAP = {"weld": 1.25, "screw": 3.0, "button_punch": 30.0}


def _flexibility(v, kind, table, entered):
    if v[kind] == "tested":
        if v[entered] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {entered} is needed for a tested connection. No result is returned.",
                hint=f"Enter {entered} from the report of the manufacturer.",
            )
        return v[entered]
    return 28.8 * table[v[kind]] / (1000.0 * math.sqrt(v["thickness"]))


def mean_warping(x, v):
    """Weighted mean of D over the flutes: each gap between two end fasteners counts with its number of flutes."""
    values, pitch, total, flutes = warping(v), v["pitch"], 0.0, 0
    places = sorted({round(p, 3) for p in x})
    for a, b in zip(places, places[1:], strict=False):
        n = round((b - a) / pitch)
        if n == 0 and b - a < 0.5 * pitch:
            continue
        if n > 4 or abs((b - a) / pitch - n) > 0.1:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a gap of {b - a:.0f} mm at the panel end is not one to four flutes. No result is returned.",
                hint="Place the end fasteners in the valleys of the deck.",
            )
        total, flutes = total + n * values[n - 1], flutes + n
    return total / flutes


def _formula(v, ctx):
    width, length, t = v["cover_width"], v["panel_length"], v["thickness"]
    developed = check_profile(v, CALC_ID)
    xe = positions(v["end_fasteners"], width, CALC_ID, "end_fasteners")
    xp = positions(v["interior_fasteners"], width, CALC_ID, "interior_fasteners") if v["interior_fasteners"] else xe
    s_f = _flexibility(v, "support_connection", SUPPORT, "support_flexibility")
    s_s = _flexibility(v, "sidelap_connection", SIDELAP, "sidelap_flexibility")
    wood = v["support_connection"] == "wood_screw_or_nail"
    k = 0.5 if wood else (s_f / s_s if v["lap"] == "up" else 1.0)
    warp = mean_warping(xe, v)
    support = SUPPORT_FACTOR.get(int(v["spans"]), 0.58)
    slip = 2.0 * distribution(xe, width) + (v["spans"] - 1.0) * distribution(xp, width)
    slip += 2.0 * v["sidelap_connections"] * s_f / s_s
    slip = E_STEEL / 1e3 * t / width * 2.0 * length / slip * s_f
    parts = 2.6 * developed / v["pitch"], support * warp / length, slip
    stiffness = E_STEEL / 1e3 * t / sum(parts) * k
    out = {
        "shear_stiffness": stiffness,
        "flexibility": 1.0 / stiffness,
        "shear_part": parts[0],
        "warping_part": parts[1],
        "slip_part": parts[2],
        "warping_length": warp / 1e3,
        "support_flexibility_used": s_f,
        "sidelap_flexibility_used": s_s,
    }
    given = (v["diaphragm_span"], v["diaphragm_depth"], v["line_load"])
    if any(x is not None for x in given):
        if any(x is None for x in given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: diaphragm_span, diaphragm_depth and line_load go together. No result is returned.",
                hint="Leave all three out for the stiffness alone.",
            )
        span, depth, load = given
        out["shear_deflection"] = load * span**2 / (8.0 * depth * stiffness)
        out["end_shear"] = load * span / (2.0 * depth)
        if v["chord_area"] is not None:
            inertia = v["chord_area"] * (depth * 1e3) ** 2 / 2.0
            out["bending_deflection"] = 5.0 * load * (span * 1e3) ** 4 / (384.0 * E_STEEL * inertia)
            out["total_deflection"] = out["shear_deflection"] + out["bending_deflection"]
    if parts[1] > 0.5 * sum(parts):
        ctx.warn(
            "warping", "Warping at the panel ends gives most of the flexibility. Fasteners in more valleys help most."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel deck diaphragm: shear stiffness G' and deflection (AISI S310)",
        version="1.0.0",
        summary=(
            "Shear stiffness G' of a diaphragm of bare fluted steel deck from shear in the sheet, warping at the panel ends "
            "and slip at the fasteners, with the deflection of a simple diaphragm span."
        ),
        keywords=(
            "steel deck diaphragm stiffness G prime",
            "warping factor Dn deck",
            "diaphragm deflection roof deck",
            "flexible or rigid diaphragm steel deck",
            "SDI diaphragm stiffness slip constant C",
            "压型钢板 横隔板 剪切刚度",
            "屋面 隔板 水平变形 刚性 柔性",
            "蒙皮 剪切刚度 G' AISI S310",
        ),
        inputs=(
            *panel_params(),
            Param(
                "support_connection",
                "Support fastener: arc spot weld, screw no. 12 or 14 into steel, wood screw or nail, or tested.",
                kind="choice",
                choices=(*SUPPORT, "tested"),
            ),
            Param(
                "sidelap_connection",
                "Side lap connection: arc spot weld, screw, button punch or tested.",
                kind="choice",
                choices=(*SIDELAP, "tested"),
            ),
            Param(
                "support_flexibility",
                "Tested flexibility of a support fastener.",
                unit="mm/kN",
                symbol="S_ft",
                required=False,
                **_POS,
            ),
            Param(
                "sidelap_flexibility",
                "Tested flexibility of a side lap connection.",
                unit="mm/kN",
                symbol="S_st",
                required=False,
                **_POS,
            ),
            Param(
                "lap",
                "Lap down: the support fastener at the side lap goes through both sheets in the valley. Lap up: it does not.",
                kind="choice",
                choices=("down", "up"),
                default="down",
                default_reason="The usual roof and floor deck.",
            ),
            Param(
                "diaphragm_span",
                "Span of the diaphragm between walls or frames.",
                unit="m",
                symbol="L_d",
                required=False,
                **_POS,
            ),
            Param(
                "diaphragm_depth",
                "Depth of the diaphragm along the load.",
                unit="m",
                symbol="B",
                required=False,
                **_POS,
            ),
            Param(
                "line_load", "Uniform horizontal load along the span.", unit="kN/m", symbol="q", required=False, **_POS
            ),
            Param(
                "chord_area",
                "Area of one chord, to add the bending deflection.",
                unit="mm^2",
                symbol="A_c",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("shear_stiffness", "Shear stiffness of the diaphragm.", "kN/mm", "G'"),
            Output("flexibility", "Shear flexibility, 1/G'.", "mm/kN", "F"),
            Output("shear_deflection", "Shear deflection at midspan.", "mm", "δ_v"),
            Output("bending_deflection", "Bending deflection from the chords.", "mm", "δ_b"),
            Output("total_deflection", "Sum of both.", "mm", "δ"),
            Output("end_shear", "Shear per length at the ends of the diaphragm.", "kN/m", "v"),
            Output("shear_part", "Part from shear in the sheet.", "1", "c_1", intermediate=True),
            Output("warping_part", "Part from warping at the panel ends.", "1", "c_2", intermediate=True),
            Output("slip_part", "Part from slip at the connections.", "1", "C", intermediate=True),
            Output("warping_length", "Warping value D.", "m", "D", intermediate=True),
            Output("support_flexibility_used", "Flexibility of a support fastener.", "mm/kN", "S_f", intermediate=True),
            Output(
                "sidelap_flexibility_used", "Flexibility of a side lap connection.", "mm/kN", "S_s", intermediate=True
            ),
        ),
        formulas=(
            "G' = E·t·K/(c_1 + c_2 + C)",
            "c_1 = 2·(1 + μ)·s/d, c_2 = γ_c·D/L",
            "C = E·t/w·2·L·S_f/(2·Σ|x_e|/w + n_p·Σ|x_p|/w + 2·n_s·S_f/S_s)",
            "D = Σ(U_i·D_i)/ΣU_i, D_i = γ_i·f/(i·d·t^1.5)",
            "S_f = 28.8·c/(1000·√t), c = 1.15 (weld), 1.3 (screw), 1.5 (wood)",
            "S_s = 28.8·c/(1000·√t), c = 1.25 (weld), 3.0 (screw), 30 (button punch)",
            "K = 1 (lap down), S_f/S_s (lap up), 0.5 (wood)",
            "δ_v = q·L_d²/(8·B·G'), δ_b = 5·q·L_d⁴/(384·E·A_c·B²/2)",
        ),
        assumptions=(
            "E = 203 000 MPa, μ = 0.3. t in mm gives S_f and S_s in mm/kN.",
            "γ_c = 1.00, 1.00, 0.90, 0.80, 0.71, 0.64 and 0.58 for 1 to 7 and more spans.",
            "D_i holds for a fastener in every i-th valley, and U_i is the number of flutes with that spacing. γ_i follows "
            "from the frame model of the flute in appendix 1.4.",
            "The deflection is that of a simple span with one uniform diaphragm, from statics.",
        ),
        limitations=(
            "Bare deck without holes and without concrete, not cellular.",
            "Slip in the chord splices and the drift of the walls are not in the deflection.",
        ),
        sources=(s310("D5.1.1, D5.2, appendix 1, tables 1.3-1 and C-1.2"),),
        related=("mechanical/G-7131", "mechanical/G-7120", "mechanical/G-7121", "mechanical/G-7305"),
        formula=_formula,
    )
)
