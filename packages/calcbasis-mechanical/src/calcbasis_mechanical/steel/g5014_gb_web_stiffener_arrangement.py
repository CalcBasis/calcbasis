"""mechanical/G-5014 — GB 50017 which web stiffeners a welded beam needs."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g6204_gb_gusset_slenderness_limits import epsilon_k

CALC_ID = "mechanical/G-5014"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.3.1, 6.3.2",
    note="Without post-buckling strength the web stability of a welded beam is checked when h_0/t_w > "
    "80·ε_k. Up to 80·ε_k transverse stiffeners are placed by detailing where there is local "
    "compression, and may be left out when it is small. Above 80·ε_k transverse stiffeners are needed "
    "(required for crane girders and similar members under direct dynamic load, advised otherwise). For "
    "members under direct dynamic load longitudinal stiffeners are added in the compression zone of the "
    "highly bent panels when h_0/t_w > 170·ε_k with the compression flange restrained against twist, or "
    "> 150·ε_k without, or when the calculation needs them; for a monosymmetric beam h_0 is taken as twice "
    "the depth of the web in compression for this test. h_0/t_w should not exceed 250. Bearing "
    "stiffeners are placed at supports and under large fixed point loads on the top flange. Method cited; "
    "text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

RESTRAINT = {"restrained": 170.0, "unrestrained": 150.0}
TRANSVERSE = 80.0
CEILING = 250.0


def thresholds(yield_strength: float, flange: str) -> tuple[float, float]:
    """(h0/tw above which transverse stiffeners are needed, above which longitudinal ones are)."""
    eps = epsilon_k(yield_strength)
    return TRANSVERSE * eps, RESTRAINT[flange] * eps


def _formula(v, ctx):
    h0, tw = v["web_depth"], v["web_thickness"]
    transverse_limit, longitudinal_limit = thresholds(v["yield_strength"], v["flange_restraint"])
    ratio = h0 / tw
    hc = v["compression_depth"]
    if hc is not None and hc > h0:
        raise CalcError(
            "invalid_value",
            "The depth of the web in compression is larger than the web depth.",
            hint="Enter the part of h_0 that is in compression under bending.",
        )
    longitudinal_ratio = ratio if hc is None else 2.0 * hc / tw
    transverse = ratio > transverse_limit * (1.0 + 1e-12)
    longitudinal = longitudinal_ratio > longitudinal_limit * (1.0 + 1e-12)
    out = {
        "web_slenderness": ratio,
        "transverse_limit": transverse_limit,
        "longitudinal_limit": longitudinal_limit,
        "longitudinal_slenderness": longitudinal_ratio,
        "transverse_needed": 1.0 if transverse else 0.0,
        "longitudinal_needed": 1.0 if longitudinal else 0.0,
    }
    if transverse:
        ctx.warn(
            "transverse_stiffeners_needed",
            "h_0/t_w exceeds 80·ε_k: provide transverse stiffeners and check web stability.",
        )
    if longitudinal:
        ctx.warn(
            "longitudinal_stiffeners_needed",
            "Add longitudinal stiffeners in the compression zone of the highly bent panels.",
        )
    if ratio > CEILING * (1.0 + 1e-12):
        ctx.warn("web_too_slender", "h_0/t_w should not exceed 250.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Web stiffener arrangement of a welded beam (GB 50017)",
        version="1.0.0",
        summary=(
            "Tells from the web depth-to-thickness ratio whether a welded beam designed without "
            "post-buckling strength needs transverse and longitudinal web stiffeners per GB 50017 clauses "
            "6.3.1 and 6.3.2, including the rule for monosymmetric beams and the upper bound of 250."
        ),
        keywords=(
            "GB 50017 web stiffener requirement",
            "web depth to thickness ratio 80 170 150 250",
            "transverse stiffener longitudinal stiffener when needed",
            "plate girder web slenderness crane girder",
            "腹板加劲肋配置",
            "腹板高厚比 80εk 170εk",
            "横向加劲肋 纵向加劲肋 何时配置",
            "焊接截面梁 腹板稳定",
        ),
        inputs=(
            Param(
                "web_depth",
                "Calculated depth of the web (web height of a welded beam).",
                unit="mm",
                symbol="h_0",
                **_POS,
            ),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("yield_strength", "Yield strength of the steel grade.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "flange_restraint",
                "Compression flange restrained against twist (by a slab, rail or deck fixed to it) or not.",
                kind="choice",
                choices=tuple(RESTRAINT),
            ),
            Param(
                "compression_depth",
                "Depth of the web in compression, for a monosymmetric beam.",
                unit="mm",
                symbol="h_c",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("web_slenderness", "Web depth-to-thickness ratio.", "1", "h_0/t_w"),
            Output("transverse_needed", "1 when transverse stiffeners are needed, otherwise 0.", "1", "n_t"),
            Output("longitudinal_needed", "1 when longitudinal stiffeners are needed, otherwise 0.", "1", "n_l"),
            Output("transverse_limit", "80·ε_k.", "1", "λ_t"),
            Output("longitudinal_limit", "170·ε_k or 150·ε_k.", "1", "λ_l"),
            Output(
                "longitudinal_slenderness",
                "Ratio used for the longitudinal stiffener test: h_0/t_w, or 2·h_c/t_w.",
                "1",
                "2h_c/t_w",
                intermediate=True,
            ),
        ),
        formulas=(
            "transverse stiffeners: h_0/t_w > 80·ε_k",
            "longitudinal stiffeners: h_0/t_w > 170·ε_k (flange restrained) or 150·ε_k (not restrained)",
            "monosymmetric beam: 2·h_c/t_w in place of h_0/t_w for the longitudinal test",
            "h_0/t_w ≤ 250",
        ),
        assumptions=(
            "Welded beam designed without the post-buckling strength of the web.",
            "The longitudinal stiffener thresholds are those given for crane girders and similar members "
            "under direct dynamic load; for other beams they serve as guidance.",
        ),
        limitations=(
            "Longitudinal or short stiffeners may also be needed by the panel stability calculation or under "
            "very large local compression; that is not judged here.",
            "Stiffener spacing and size follow clause 6.3.6 (G-5306, G-5307).",
            "Bearing stiffeners at supports and point loads are always to be considered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-5306", "mechanical/G-5307", "mechanical/G-5105"),
        formula=_formula,
    )
)
