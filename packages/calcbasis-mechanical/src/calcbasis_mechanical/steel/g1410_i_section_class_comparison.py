"""mechanical/G-1410 — classification of a doubly symmetric I or H section, AISC 360, EN 1993-1-1 and GB 50017."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1401_aisc_compression_slenderness import limit as aisc_compression_limit
from .g1402_aisc_flexure_slenderness import limits as aisc_flexure_limits
from .g1403_en_section_classification import LIMITS as EN_LIMITS
from .g1405_gb_section_grade import LIMITS as GB_LIMITS
from .g1406_gb_compression_plate_slenderness import basic_limit as gb_compression_limit

CALC_ID = "mechanical/G-1410"

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, section B4.1, table B4.1a and table B4.1b",
    publisher="AISC",
    license_status="method_cited",
    section="B4.1 (1a)(a), (1b)(a) and (1b)(b); table B4.1a cases 1, 2 and 5; table B4.1b cases 10, 11 and 15",
    note="Flange width b = b_f/2 for I-shaped members; web h = clear distance between flanges less the "
    "fillet at each flange (rolled) or the clear distance between flanges (welded). Compression: λ_r = "
    "0.56√(E/F_y) rolled flange, 0.64√(k_c·E/F_y) built-up flange, 1.49√(E/F_y) web. Flexure: flange "
    "0.38 and 1.0√(E/F_y) rolled, 0.95√(k_c·E/F_L) built-up with F_L = 0.7·F_y, web 3.76 and "
    "5.70√(E/F_y). Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 "
    "(August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
EN = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings, table 5.2 "
    "sheets 1 and 2",
    publisher="CEN",
    license_status="method_cited",
    section="5.5.2 and table 5.2 (2005 edition)",
    note="Internal part in bending c/t ≤ 72ε, 83ε, 124ε; in compression 33ε, 38ε, 42ε; outstand flange in "
    "compression 9ε, 10ε, 14ε; ε = √(235/f_y). The flat widths c of rolled and welded sections are read from the "
    "sketches of the table. Method cited; text not reproduced. Checked against a public copy of "
    "EN 1993-1-1:2005 (PDF pages 42 and 43) on 2026-12-21.",
)
GB = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Table 3.5.1 and its notes 1 and 2, commentary to 3.5.1, clause 7.3.1",
    note="Beam (受弯构件) of I-section: flange b/t ≤ 9, 11, 13, 15 ε_k (S1 to S4) and 20 (S5); web h_0/t_w ≤ 65, 72, "
    "93, 124 ε_k and 250. Axial compression members: web h_0/t_w ≤ (25 + 0.5λ)ε_k, flange b/t ≤ (10 + 0.1λ)ε_k, "
    "with 30 ≤ λ ≤ 100. ε_k = √(235/f_y) with f_y the yield value in the steel grade name (note 1); the commentary "
    "defines the ratios on the flat part of the plate, and note 2 takes the web height of a rolled section without "
    "the fillets. Method cited; text not reproduced. Checked against a public online copy of the text and table "
    "images of GB 50017-2017 on 2026-12-21.",
)

ACTIONS = ("bending", "compression")
FABRICATION = ("rolled", "welded")


def _grade(ratio: float, limits: tuple[float, ...]) -> int:
    for n, bound in enumerate(limits, start=1):
        if ratio <= bound:
            return n
    return len(limits) + 1


def widths(fabrication: str, d: float, bf: float, tf: float, tw: float, fillet: float) -> dict[str, float]:
    """Flange and web widths each code measures (mm)."""
    clear = d - 2.0 * tf
    flat_web = clear - 2.0 * fillet
    flat_flange = (bf - tw) / 2.0 - fillet
    return {
        "aisc_flange": bf / 2.0,
        "aisc_web": flat_web if fabrication == "rolled" else clear,
        "en_flange": flat_flange,
        "en_web": flat_web,
        "gb_flange": flat_flange if fabrication == "rolled" else (bf - tw) / 2.0,
        "gb_web": flat_web if fabrication == "rolled" else clear,
    }


def _formula(v, ctx):
    d, bf, tf, tw = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    fab, action, fy, e = v["fabrication"], v["action"], v["yield_strength"], v["elastic_modulus"]
    fillet = v["fillet"]
    if fillet is None:
        if fab == "rolled":
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rolled section needs its root radius to find the flat widths.",
                hint="Enter fillet, the root radius r from the section table.",
            )
        fillet = 0.0
    w = widths(fab, d, bf, tf, tw, fillet)
    if min(w.values()) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the dimensions leave no flat flange or web width.",
            hint="Check the depth, flange width, thicknesses and fillet.",
        )
    r = {k: w[k] / (tf if k.endswith("flange") else tw) for k in w}
    out = {
        "aisc_flange_ratio": r["aisc_flange"],
        "aisc_web_ratio": r["aisc_web"],
        "en_flange_ratio": r["en_flange"],
        "en_web_ratio": r["en_web"],
        "gb_flange_ratio": r["gb_flange"],
        "gb_web_ratio": r["gb_web"],
    }
    flange_element = "rolled_flange" if fab == "rolled" else "built_up_flange"
    eps = math.sqrt(235.0 / fy)
    gb_fy = v["grade_yield_strength"] if v["grade_yield_strength"] is not None else fy
    eps_k = math.sqrt(235.0 / gb_fy)
    if action == "compression":
        lam = v["member_slenderness"]
        if lam is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the GB 50017 limits for an axial compression member depend on its slenderness λ.",
                hint="Enter member_slenderness, the larger slenderness of the member.",
            )
        af, kc = aisc_compression_limit(flange_element, e, fy, r["aisc_web"])
        aw, _ = aisc_compression_limit("i_web", e, fy, None)
        aisc = (_grade(r["aisc_flange"], (af,)), _grade(r["aisc_web"], (aw,)))
        out.update(aisc_flange_limit=af, aisc_web_limit=aw)
        en_f = tuple(k * eps for k in EN_LIMITS["outstand_compression"])
        en_w = tuple(k * eps for k in EN_LIMITS["internal_compression"])
        gf = gb_compression_limit("h_flange", lam, eps_k)
        gw = gb_compression_limit("h_web", lam, eps_k)
        out.update(gb_flange_limit=gf, gb_web_limit=gw)
        gb_ok = r["gb_flange"] <= gf and r["gb_web"] <= gw
        out["gb_compression_ok"] = 1.0 if gb_ok else 0.0
        if not gb_ok:
            ctx.warn(
                "gb_limit_exceeded",
                "A plate is above the GB 50017 clause 7.3.1 limit; the standard then asks for the effective section "
                "of clause 7.3.3 or a stiffener (the stress-ratio increase of 7.3.2 is not applied here).",
            )
    else:
        fp, fr, kc = aisc_flexure_limits(flange_element, e, fy, r["aisc_web"])
        wp, wr, _ = aisc_flexure_limits("i_web", e, fy, None)
        aisc = (_grade(r["aisc_flange"], (fp, fr)), _grade(r["aisc_web"], (wp, wr)))
        out.update(aisc_flange_limit=fr, aisc_web_limit=wr, aisc_flange_compact=fp, aisc_web_compact=wp)
        en_f = tuple(k * eps for k in EN_LIMITS["outstand_compression"])
        en_w = tuple(k * eps for k in EN_LIMITS["internal_bending"])
        (cf, sf), (cw, sw) = GB_LIMITS["h_flange"], GB_LIMITS["h_web_beam"]
        gb_f = tuple(k * eps_k for k in cf) + (sf,)
        gb_w = tuple(k * eps_k for k in cw) + (sw,)
        gb = (_grade(r["gb_flange"], gb_f), _grade(r["gb_web"], gb_w))
        out.update(gb_flange_grade=float(gb[0]), gb_web_grade=float(gb[1]), gb_grade=float(max(gb)))
        out.update(gb_flange_limit=gb_f[3], gb_web_limit=gb_w[3])
        if max(gb) > 5:
            ctx.warn(
                "gb_above_s5",
                "A plate is above the S5 limit of GB 50017 table 3.5.1 (20 for the flange, 250 for the web).",
            )
    if kc is not None:
        out["kc"] = kc
    en = (_grade(r["en_flange"], en_f), _grade(r["en_web"], en_w))
    out.update(
        aisc_flange_class=float(aisc[0]),
        aisc_web_class=float(aisc[1]),
        aisc_class=float(max(aisc)),
        en_flange_class=float(en[0]),
        en_web_class=float(en[1]),
        en_class=float(max(en)),
        en_flange_limit=en_f[2],
        en_web_limit=en_w[2],
        epsilon=eps,
        epsilon_k=eps_k,
    )
    if max(en) == 4:
        ctx.warn("en_class_4", "The section is class 4 in EN 1993-1-1: use effective widths from EN 1993-1-5.")
    if max(aisc) == (2 if action == "compression" else 3):
        ctx.warn("aisc_slender", "The section has a slender element under AISC 360 table B4.1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Classification of an I or H section: AISC 360, EN 1993-1-1 and GB 50017 compared",
        version="1.1.0",
        summary=(
            "Classifies the flanges and web of one doubly symmetric I or H section, rolled or welded, under major-axis "
            "bending or axial compression in three codes side by side. Each code measures the plates its own way "
            "(AISC b_f/2 and the web less fillets, EN and GB the flat widths), and the result gives each width "
            "ratio, the governing limits and the class: AISC compact, noncompact or slender (table B4.1), EN class "
            "1 to 4 (table 5.2), GB grade S1 to S5 for beams (table 3.5.1) or the clause 7.3.1 limits for columns."
        ),
        keywords=(
            "section classification",
            "I-section",
            "H-section",
            "compact section",
            "class 4",
            "width-to-thickness",
            "code comparison",
            "AISC 360",
            "EN 1993-1-1",
            "GB 50017",
            "工字钢",
            "H型钢",
            "宽厚比等级",
            "三国规范对比",
        ),
        inputs=(
            Param(
                "action",
                "What the section carries: major-axis bending (beam) or axial compression (column).",
                kind="choice",
                choices=ACTIONS,
            ),
            Param("fabrication", "Rolled section or welded plate girder.", kind="choice", choices=FABRICATION),
            Param(
                "depth", "Overall depth of the section.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("flange_width", "Flange width.", unit="mm", symbol="b_f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "fillet",
                "Root radius r of a rolled section, or the leg of the flange-to-web fillet weld of a welded one. "
                "It is taken off the flat widths that EN 1993-1-1 and GB 50017 use (and off the AISC web of a rolled "
                "section).",
                unit="mm",
                symbol="r",
                required=False,
                default=None,
                default_reason="no default for a rolled section; 0 for a welded one",
                hard_min=0.0,
            ),
            Param(
                "yield_strength",
                "Yield strength used for AISC and EN (F_y, f_y).",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels in the three codes have yield strengths of about 235 to 690 MPa.",
            ),
            Param(
                "grade_yield_strength",
                "Yield value in the steel grade name for GB 50017 ε_k, for example 355 for Q355 at any thickness.",
                unit="MPa",
                symbol="f_y,grade",
                required=False,
                default=None,
                default_reason="the yield strength entered above",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "member_slenderness",
                "Larger slenderness λ of the member, needed for the GB 50017 limits of a compression member.",
                unit="1",
                symbol="λ",
                required=False,
                default=None,
                default_reason="needed only for axial compression",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity for the AISC limits.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output(
                "aisc_class",
                "AISC section: compression 1 nonslender, 2 slender; bending 1 compact, 2 noncompact, 3 slender.",
                "1",
            ),
            Output("en_class", "EN 1993-1-1 section class 1 to 4.", "1"),
            Output("gb_grade", "GB 50017 grade of a beam: 1 to 5 for S1 to S5, 6 above S5.", "1"),
            Output("gb_compression_ok", "GB 50017 compression member: 1 if both plates meet clause 7.3.1.", "1"),
            Output("aisc_flange_ratio", "AISC flange b/t with b = b_f/2.", "1", "b/t"),
            Output("aisc_web_ratio", "AISC web h/t_w.", "1", "h/t_w"),
            Output("en_flange_ratio", "EN flange c/t on the flat outstand.", "1", "c/t_f"),
            Output("en_web_ratio", "EN web c/t on the flat height.", "1", "c/t_w"),
            Output("gb_flange_ratio", "GB flange b/t.", "1", "b/t"),
            Output("gb_web_ratio", "GB web h_0/t_w.", "1", "h_0/t_w"),
            Output("aisc_flange_class", "AISC flange, same scale as the section.", "1", intermediate=True),
            Output("aisc_web_class", "AISC web, same scale as the section.", "1", intermediate=True),
            Output("en_flange_class", "EN flange class.", "1", intermediate=True),
            Output("en_web_class", "EN web class.", "1", intermediate=True),
            Output("gb_flange_grade", "GB flange grade of a beam.", "1", intermediate=True),
            Output("gb_web_grade", "GB web grade of a beam.", "1", intermediate=True),
            Output("aisc_flange_limit", "AISC flange λ_r.", "1", intermediate=True),
            Output("aisc_web_limit", "AISC web λ_r.", "1", intermediate=True),
            Output("aisc_flange_compact", "AISC flange λ_p (bending).", "1", intermediate=True),
            Output("aisc_web_compact", "AISC web λ_p (bending).", "1", intermediate=True),
            Output("kc", "AISC factor k_c of a built-up flange.", "1", "k_c", intermediate=True),
            Output("en_flange_limit", "EN class 3 limit of the flange, 14ε.", "1", intermediate=True),
            Output("en_web_limit", "EN class 3 limit of the web, 124ε or 42ε.", "1", intermediate=True),
            Output(
                "gb_flange_limit", "GB flange limit: S4 for a beam, clause 7.3.1 for a column.", "1", intermediate=True
            ),
            Output("gb_web_limit", "GB web limit: S4 for a beam, clause 7.3.1 for a column.", "1", intermediate=True),
            Output("epsilon", "ε = √(235/f_y).", "1", "ε", intermediate=True),
            Output("epsilon_k", "ε_k = √(235/f_y,grade).", "1", "ε_k", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "AISC:  b = b_f/2;   h = d − 2t_f − 2r (rolled), d − 2t_f (welded)",
            "EN:  c_f = (b_f − t_w)/2 − r;   c_w = d − 2t_f − 2r;   ε = √(235/f_y)",
            "GB:  b = (b_f − t_w)/2 − r (rolled), (b_f − t_w)/2 (welded);   h_0 as AISC h",
            "AISC compression:  0.56√(E/F_y) or 0.64√(k_c·E/F_y);   web 1.49√(E/F_y)",
            "AISC bending:  flange 0.38 and 1.0√(E/F_y), or 0.95√(k_c·E/F_L);   web 3.76 and 5.70√(E/F_y)",
            "EN compression:  flange 9ε, 10ε, 14ε;   web 33ε, 38ε, 42ε",
            "EN bending:  flange 9ε, 10ε, 14ε;   web 72ε, 83ε, 124ε",
            "GB beam:  flange 9, 11, 13, 15 ε_k, 20;   web 65, 72, 93, 124 ε_k, 250",
            "GB column:  flange (10 + 0.1λ)ε_k;   web (25 + 0.5λ)ε_k;   30 ≤ λ ≤ 100",
        ),
        assumptions=(
            "Doubly symmetric section; bending about the major axis puts one flange in uniform compression and the "
            "web in pure bending (α = 1, ψ = −1).",
            "For a welded section the weld leg is taken off the EN flat widths as the sketches of table 5.2 show c to "
            "the weld toe; AISC and GB measure the welded plates to the web face and between the flanges.",
            "AISC built-up flanges use F_L = 0.7·F_y, which holds for a doubly symmetric section.",
        ),
        limitations=(
            "Classification only; the resistance of slender or class 4 sections needs the rules each code points to.",
            "Beam-columns (web partly in compression) are not covered: use G-1404 for EN and G-1405 for GB.",
            "GB compression limits do not include the increase of clause 7.3.2 for members below their capacity.",
            "Seismic width-to-thickness limits are not covered.",
        ),
        sources=(AISC, EN, GB),
        related=(
            "mechanical/G-1401",
            "mechanical/G-1402",
            "mechanical/G-1403",
            "mechanical/G-1405",
            "mechanical/G-1406",
            "mechanical/G-1409",
        ),
        formula=_formula,
    )
)
