"""mechanical/G-7144 — welds and button punches at the side laps of steel deck, AISI S310-20 D1.2 and D5.2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import s310

CALC_ID = "mechanical/G-7144"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _need(v, name, hint):
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {name} is needed. No result is returned.", hint=hint)
    return v[name]


def _refuse(text, hint):
    raise CalcError("out_of_scope", f"{CALC_ID}: {text}. No result is returned.", hint=hint)


def _formula(v, ctx):
    kind, t = v["connection"], v["thickness"]
    out = {}
    if kind == "button_punch":
        if v["deck_depth"] is None or v["deck_depth"] > 76.2 * (1 + 1e-6):
            ctx.warn("no_strength", "Counted as zero: the deck is deeper than 76 mm, or its depth is not given.")
            out["nominal_strength"] = 0.0
        else:
            out["nominal_strength"] = 0.45
        out["flexibility"] = 30.0 * 28.8 / (1000.0 * sqrt(t))
    else:
        fu = _need(v, "tensile_strength", "Tensile strength of the sheet with the lesser product t·F_u.")
        sheet = t * fu / 1e3  # kN/mm
        if kind == "arc_spot":
            d = _need(v, "weld_diameter", "Visible diameter of the arc spot weld.")
            if fu > 407.0 * 1.0001 or not 0.711 * 0.999 <= t <= 1.613 * 1.001:
                _refuse("the rule covers F_u up to 407 MPa and sheets from 0.71 to 1.61 mm", "Use screws or tests.")
            if d <= t:
                _refuse("the weld diameter must be greater than the sheet thickness", "Enter the visible diameter.")
            out["effective_size"] = d - t
            out["nominal_strength"] = 1.65 * (d - t) * sheet
            out["least_spacing"] = 2.75 * d
            out["flexibility"] = 1.25 * 28.8 / (1000.0 * sqrt(t))
        else:
            length = _need(v, "weld_length", "Length of the weld along the side lap.")
            out["effective_size"] = length
            if kind == "fillet":
                factor = max(1.0 - 0.01 * length / t, 0.75)
                out["least_spacing"] = 1.4 * length
            elif kind == "flare_groove":
                factor = 0.75
                out["least_spacing"] = 1.15 * length
            else:
                fy = _need(v, "yield_strength", "Yield stress of the thinner sheet.")
                if not 25.4 * 0.999 <= length <= 63.5 * 1.001 or not 0.711 * 0.999 <= t <= 1.63 * 1.001:
                    _refuse(
                        "the rule covers top arc seam welds of 25.4 to 63.5 mm on sheets from 0.71 to 1.63 mm",
                        "Change the weld length, or use tests.",
                    )
                if fu < fy:
                    raise CalcError(
                        "invalid_value",
                        f"{CALC_ID}: tensile_strength is below yield_strength. No result is returned.",
                        hint="Check the two strengths of the sheet.",
                    )
                shape = (t / length) ** 0.33
                factor = (4.0 * fu / fy - 1.52) * shape
                out["least_spacing"] = (6.67 * fu / fy - 2.53) * length * shape
                out["flexibility"] = 1.12 * 28.8 / (1000.0 * sqrt(t)) * (length / 38.0) ** 0.25
            out["strength_factor"] = factor
            out["nominal_strength"] = factor * length * sheet
    if v["spacing"] is not None:
        out["strength_per_length"] = out["nominal_strength"] / v["spacing"] * 1e3
        if out.get("least_spacing", 0.0) > v["spacing"] * (1 + 1e-6):
            ctx.warn("too_close", "The welds are closer than the least spacing of the rule.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Side lap welds and button punches of steel deck: nominal strength and flexibility (AISI S310)",
        version="1.0.0",
        summary=(
            "Nominal shear strength, least spacing and flexibility of one side lap connection between two deck sheets: arc "
            "spot, fillet, flare groove or top arc seam weld, or a button punch. For the diaphragm strength and stiffness."
        ),
        keywords=(
            "deck sidelap weld strength",
            "top arc seam sidelap weld",
            "button punch side lap strength",
            "sidelap connection flexibility",
            "arc spot weld sheet to sheet sidelap",
            "AISI S310 D1.2",
            "压型钢板 侧边搭接 焊缝 承载力",
            "屋面板 侧边 搭接焊 点焊 抗剪",
            "压型钢板 咬口 按扣 连接 柔度",
        ),
        inputs=(
            Param(
                "connection",
                "Kind of side lap connection.",
                kind="choice",
                choices=("arc_spot", "fillet", "flare_groove", "top_arc_seam", "button_punch"),
            ),
            Param(
                "thickness",
                "Base steel thickness of one sheet: the one with the lesser product t·F_u.",
                unit="mm",
                symbol="t",
                hard_min=0.35,
                hard_max=1.91,
            ),
            Param(
                "tensile_strength", "Tensile strength of that sheet.", unit="MPa", symbol="F_u", required=False, **_POS
            ),
            Param(
                "yield_strength",
                "Top arc seam: yield stress of that sheet.",
                unit="MPa",
                symbol="F_y",
                required=False,
                **_POS,
            ),
            Param("weld_diameter", "Arc spot weld: visible diameter.", unit="mm", symbol="d", required=False, **_POS),
            Param("weld_length", "Other welds: length of the weld.", unit="mm", symbol="L_w", required=False, **_POS),
            Param("deck_depth", "Button punch: depth of the deck.", unit="mm", symbol="D_d", required=False, **_POS),
            Param(
                "spacing",
                "Spacing of the connections along the side lap.",
                unit="mm",
                symbol="s",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("nominal_strength", "Nominal shear strength of one connection.", "kN", "P_ns"),
            Output("flexibility", "Flexibility of one connection, where the standard gives it.", "mm/kN", "S_s"),
            Output("least_spacing", "Least spacing, centre to centre.", "mm", "s_min"),
            Output("strength_per_length", "Nominal strength per metre of side lap.", "kN/m", "P_ns/s"),
            Output(
                "effective_size",
                "Average diameter of the spot, or length of the weld.",
                "mm",
                "d_a, L_w",
                intermediate=True,
            ),
            Output("strength_factor", "Share of L_w·t·F_u.", "1", "κ", intermediate=True),
        ),
        formulas=(
            "Arc spot: P_ns = 1.65·t·d_a·F_u, d_a = d − t, s_min = 2.75·d",
            "Other welds: P_ns = κ·L_w·t·F_u",
            "Fillet: κ = 1 − 0.01·L_w/t (L_w/t < 25), 0.75 above, s_min = 1.4·L_w",
            "Flare groove: κ = 0.75, s_min = 1.15·L_w",
            "Top arc seam: κ = (4·F_u/F_y − 1.52)·(t/L_w)^0.33",
            "Top arc seam: s_min = (6.67·F_u/F_y − 2.53)·L_w·(t/L_w)^0.33",
            "Button punch: P_ns = 0.45 kN for decks up to 76.2 mm deep, else 0",
            "S_s = 28.8·k/(1000·√t), k = 1.25 (arc spot), 30 (button punch) (t in mm)",
            "Top arc seam: k = 1.12·(L_w/38)^0.25",
        ),
        assumptions=(
            "The electrode is stronger than the sheet. For a top arc seam weld it has at least 415 MPa.",
            "Top arc seam weld: seam not higher than 31.8 mm, hem crimped onto the vertical leg over more than the weld length.",
            "Arc spot weld between two single sheets of the same thickness, without weld washers.",
        ),
        limitations=(
            "Nominal values. The diaphragm factors of AISI S310 are applied to the whole diaphragm, see mechanical/G-7131.",
            "The standard gives no flexibility for fillet and flare groove welds: use tests for the stiffness.",
            "Strength of steels with little elongation has to be reduced first (AISI S100 A3.1). For screws see mechanical/G-7120.",
        ),
        sources=(s310("D1.2.1 to D1.2.6, D5.2.1, D5.2.5"),),
        related=("mechanical/G-7131", "mechanical/G-7132", "mechanical/G-7120", "mechanical/G-7140"),
        formula=_formula,
    )
)
