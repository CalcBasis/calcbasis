"""mechanical/G-1215 — shear area A_v, EN 1993-1-1 clause 6.2.6(3), with the AISC 360-22 web area for comparison."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1215"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SHAPES = (
    "rolled_i",
    "rolled_channel",
    "rolled_tee",
    "welded_tee",
    "welded_web",
    "welded_flanges",
    "rhs_depth",
    "rhs_width",
    "chs",
)
# inputs each shape needs besides the area
NEEDS = {
    "rolled_i": ("area", "width", "flange_thickness", "web_thickness", "root_radius"),
    "rolled_channel": ("area", "width", "flange_thickness", "web_thickness", "root_radius"),
    "rolled_tee": ("area", "width", "flange_thickness", "web_thickness", "root_radius"),
    "welded_tee": ("depth", "flange_thickness", "web_thickness"),
    "welded_web": ("web_depth", "web_thickness"),
    "welded_flanges": ("area", "web_depth", "web_thickness"),
    "rhs_depth": ("area", "depth", "width"),
    "rhs_width": ("area", "depth", "width"),
    "chs": ("area",),
}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.6(2), (3) (with AC2 for T-sections)",
    note="Shear area A_v: rolled I and H, load parallel to web, A − 2bt_f + (t_w + 2r)t_f but not less than "
    "ηh_wt_w; rolled channels A − 2bt_f + (t_w + r)t_f; rolled T-sections A − bt_f + (t_w + 2r)t_f/2; welded "
    "T-sections t_w(h − t_f/2); welded I, H and box, load parallel to web, ηΣ(h_wt_w); welded I, H, channel and "
    "box, load parallel to flanges, A − Σ(h_wt_w); rolled RHS Ah/(b + h) parallel to depth, Ab/(b + h) parallel to "
    "width; CHS 2A/π. η from EN 1993-1-5; the NOTE allows η = 1.0. V_pl,Rd = A_v(f_y/√3)/γ_M0. Method cited; text "
    "not reproduced. Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-19; "
    "clause numbers differ in the 2022 edition.",
)
AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="AISC",
    license_status="method_cited",
    section="G2.1, G3, G4, G5",
    note="Web area A_w = d·t_w for I-shapes and channels (G2.1) and other singly or doubly symmetric shapes "
    "(G4); tee stems use b·t with b the stem depth (G3); rectangular HSS A_w = 2ht with h the clear "
    "depth less the corner radii, or the outside dimension minus 3t when the radius is unknown (G4); "
    "round HSS use A_g/2 with F_cr (G5-1). Checked against the text of ANSI/AISC 360-22 (August 1, "
    "2022, as revised in January 2025) on 2026-12-25.",
)


def _need(v, shape):
    missing = [n for n in NEEDS[shape] if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {', '.join(missing)} needed for shape {shape}. No result is returned.",
            hint="Take the dimensions and the area from the section tables.",
        )


def _formula(v, ctx):
    shape = v["shape"]
    if shape not in SHAPES:
        raise CalcError("invalid_value", "shape is not recognised.", hint="Use " + ", ".join(SHAPES) + ".")
    _need(v, shape)
    a, b, h = v["area"], v["width"], v["depth"]
    tf, tw, r, eta = v["flange_thickness"], v["web_thickness"], v["root_radius"], v["eta"]
    n = v["webs"]
    out: dict[str, float] = {}
    if shape in ("rolled_i", "rolled_channel", "rolled_tee"):
        if shape == "rolled_i":
            av = a - 2.0 * b * tf + (tw + 2.0 * r) * tf
        elif shape == "rolled_channel":
            av = a - 2.0 * b * tf + (tw + r) * tf
        else:
            av = a - b * tf + (tw + 2.0 * r) * tf / 2.0
        if av <= 0.0 or av > a:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the shear area comes out as {av:.0f} mm², outside 0 to A. The dimensions do not fit "
                "the area. No result is returned.",
                hint="Check A, b, t_f, t_w and r against the section table.",
            )
        if shape == "rolled_i":
            hw = v["web_depth"] if v["web_depth"] is not None else (h - 2.0 * tf if h is not None else None)
            if hw is not None:
                floor = eta * hw * tw
                out["minimum_area"] = floor
                if floor > av:
                    av = floor
                    ctx.warn("minimum_governs", "η·h_w·t_w is larger than the formula value and is used.")
        if h is not None:
            out["aisc_web_area"] = h * tw
    elif shape == "welded_tee":
        if tf >= h:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: t_f must be less than h. No result is returned.",
                hint="h is the overall depth.",
            )
        av = tw * (h - tf / 2.0)
        out["aisc_web_area"] = h * tw
    elif shape == "welded_web":
        av = eta * n * v["web_depth"] * tw
        if h is not None:
            out["aisc_web_area"] = n * h * tw
    elif shape == "welded_flanges":
        av = a - n * v["web_depth"] * tw
        if av <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: A − Σh_w·t_w is not positive. No result is returned.",
                hint="A is the whole section area including the webs.",
            )
    elif shape in ("rhs_depth", "rhs_width"):
        resisting, other = (h, b) if shape == "rhs_depth" else (b, h)
        av = a * resisting / (b + h)
        t = v["web_thickness"]
        if t is not None:
            if resisting <= 3.0 * t:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the wall is too thick for the AISC h = H − 3t rule. No result is returned.",
                    hint="Check the wall thickness.",
                )
            out["aisc_web_area"] = 2.0 * (resisting - 3.0 * t) * t
    else:
        av = 2.0 * a / math.pi
        out["aisc_web_area"] = a / 2.0
    out["shear_area"] = av
    if a is not None:
        out["area_ratio"] = av / a
    if v["yield_strength"] is not None:
        out["shear_resistance"] = av * v["yield_strength"] / math.sqrt(3.0) / v["gamma_m0"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear area A_v of steel sections (EN 1993-1-1 6.2.6(3)), with the AISC web area",
        version="1.1.0",
        summary=(
            "Shear area A_v of rolled and welded I, H, channel and T-sections and of hollow sections by EN "
            "1993-1-1 clause 6.2.6(3), for the plastic shear resistance V_pl,Rd = A_v(f_y/√3)/γ_M0. It also "
            "gives the web area that AISC 360-22 chapter G uses for the same shape, for comparison."
        ),
        keywords=(
            "EN 1993-1-1 6.2.6(3)",
            "shear area Av",
            "rolled I section shear area",
            "hollow section shear area",
            "AISC web area Aw",
            "eta hw tw",
            "欧标",
            "受剪面积",
            "剪切面积",
            "抗剪面积",
            "腹板面积",
        ),
        inputs=(
            Param("shape", "Section and load direction: " + ", ".join(SHAPES) + ".", kind="choice", choices=SHAPES),
            Param(
                "area",
                "Cross-section area A (from the section table).",
                unit="mm**2",
                symbol="A",
                required=False,
                **_POS,
            ),
            Param("depth", "Overall depth h.", unit="mm", symbol="h", required=False, **_POS),
            Param("width", "Overall breadth b.", unit="mm", symbol="b", required=False, **_POS),
            Param("flange_thickness", "Flange thickness t_f.", unit="mm", symbol="t_f", required=False, **_POS),
            Param(
                "web_thickness",
                "Web thickness t_w (the smallest if it varies); for a hollow section the wall thickness, used only "
                "for the AISC comparison.",
                unit="mm",
                symbol="t_w",
                required=False,
                **_POS,
            ),
            Param(
                "root_radius", "Root radius r of a rolled section.", unit="mm", symbol="r", required=False, hard_min=0.0
            ),
            Param(
                "web_depth",
                "Depth of the web h_w between the flanges. For rolled I and H sections it defaults to h − 2t_f.",
                unit="mm",
                symbol="h_w",
                required=False,
                **_POS,
            ),
            Param(
                "webs",
                "Number of webs for welded sections (2 for a box).",
                unit="1",
                symbol="n_w",
                default=1.0,
                default_reason="one web, as in an I or H section",
                hard_min=1.0,
                hard_max=4.0,
                whole=True,
            ),
            Param(
                "eta",
                "Factor η of EN 1993-1-5 (1.2 is recommended there for steels up to S460).",
                symbol="η",
                default=1.0,
                default_reason="the NOTE to 6.2.6(3) allows η = 1.0 as a conservative value",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param(
                "yield_strength",
                "Yield strength f_y, to return V_pl,Rd. Optional.",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0.",
                symbol="γ_M0",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("shear_area", "Shear area A_v by EN 1993-1-1 6.2.6(3).", "mm**2", "A_v"),
            Output("area_ratio", "A_v/A.", "1"),
            Output("minimum_area", "η·h_w·t_w, the lower bound for rolled I and H sections.", "mm**2"),
            Output("shear_resistance", "V_pl,Rd = A_v(f_y/√3)/γ_M0, when f_y is given.", "kN", "V_pl,Rd"),
            Output(
                "aisc_web_area",
                "Area AISC 360-22 chapter G uses for the same shape (A_w, or A_g/2 for round HSS).",
                "mm**2",
                "A_w",
            ),
        ),
        formulas=(
            "rolled I, H: A_v = A − 2bt_f + (t_w + 2r)t_f ≥ ηh_wt_w",
            "rolled channel: A_v = A − 2bt_f + (t_w + r)t_f",
            "rolled T: A − bt_f + (t_w + 2r)t_f/2;   welded T: t_w(h − t_f/2)",
            "welded, load parallel to web: ηΣ(h_wt_w);   parallel to flanges: A − Σ(h_wt_w)",
            "RHS: Ah/(b + h) (depth), Ab/(b + h) (width);   CHS: 2A/π",
            "V_pl,Rd = A_v(f_y/√3)/γ_M0;   AISC: A_w = d·t_w, 2ht (HSS), A_g/2 (round HSS)",
        ),
        assumptions=(
            "Section dimensions and area are taken as given; the area is not derived from the dimensions.",
            "For the AISC comparison of rectangular HSS, h = outside dimension − 3t (corner radius not known).",
        ),
        limitations=(
            "Slender webs need the shear buckling check of EN 1993-1-5 (see G-5101).",
            "The AISC value is the area only; AISC uses 0.6F_y and C_v1 or C_v2, not f_y/√3.",
        ),
        sources=(EN_1993, AISC),
        related=("mechanical/G-3406", "mechanical/G-3401", "mechanical/G-5101"),
        formula=_formula,
    )
)
