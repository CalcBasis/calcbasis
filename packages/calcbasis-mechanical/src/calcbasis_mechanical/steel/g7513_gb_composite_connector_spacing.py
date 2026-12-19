"""mechanical/G-7513 — GB 50017 connector spacing that allows plastic design with a slender top flange."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g6204_gb_gusset_slenderness_limits import epsilon_k

CALC_ID = "mechanical/G-7513"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="14.1.6",
    note="When the compressed top flange of the steel beam does not meet the plate slenderness limits for "
    "plastic design, the plastic method may still be used if the connectors restrain it: largest "
    "connector spacing not above 22·t_f·ε_k where the slab is in contact with the beam over its whole "
    "length (solid slab), or 15·t_f·ε_k where the contact is partial (sheeting ribs across the beam); "
    "and the distance from the outer edge of the connector to the flange edge not above 9·t_f·ε_k. "
    "ε_k = √(235/f_y). Method cited; text not reproduced. Checked against a public online copy of the "
    "text of GB 50017-2017 on 2026-12-19.",
)

SPACING = {"full_contact": 22.0, "partial_contact": 15.0}
EDGE = 9.0


def limits(contact: str, flange_thickness: float, yield_strength: float) -> tuple[float, float]:
    eps = epsilon_k(yield_strength)
    return SPACING[contact] * flange_thickness * eps, EDGE * flange_thickness * eps


def _formula(v, ctx):
    spacing_limit, edge_limit = limits(v["contact"], v["flange_thickness"], v["yield_strength"])
    out = {
        "epsilon_k": epsilon_k(v["yield_strength"]),
        "spacing_limit": spacing_limit,
        "edge_limit": edge_limit,
    }
    worst = None
    if v["spacing"] is not None:
        out["spacing_ratio"] = v["spacing"] / spacing_limit
        worst = out["spacing_ratio"]
    if v["edge_distance"] is not None:
        out["edge_ratio"] = v["edge_distance"] / edge_limit
        worst = max(worst or 0.0, out["edge_ratio"])
    if worst is not None and worst > 1.0 + 1e-12:
        ctx.warn("limit_exceeded", "The connectors do not restrain the top flange enough for plastic design.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Connector spacing for plastic design of a composite beam with a slender top flange (GB 50017)",
        version="1.0.0",
        summary=(
            "Largest shear connector spacing and edge distance that let a composite beam be designed "
            "plastically although its compressed top flange misses the plastic slenderness limits, per "
            "GB 50017 clause 14.1.6."
        ),
        keywords=(
            "GB 50017 composite beam connector spacing plastic design",
            "top flange slenderness restrained by shear connectors",
            "stud spacing 22 tf epsilon",
            "connector edge distance 9 tf",
            "组合梁 连接件最大间距",
            "受压上翼缘 宽厚比 塑性设计",
            "22tfεk 15tfεk",
            "连接件外侧边缘 翼缘边缘 距离",
        ),
        inputs=(
            Param(
                "contact",
                "Slab in contact with the beam over its whole length (solid slab), or partly (sheeting ribs "
                "across the beam).",
                kind="choice",
                choices=tuple(SPACING),
            ),
            Param("flange_thickness", "Thickness of the compressed top flange.", unit="mm", symbol="t_f", **_POS),
            Param("yield_strength", "Yield strength of the steel grade.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "spacing", "Largest connector spacing along the beam.", unit="mm", symbol="s", required=False, **_POS
            ),
            Param(
                "edge_distance",
                "Distance from the outer edge of the connector to the flange edge.",
                unit="mm",
                symbol="e",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("spacing_limit", "Largest connector spacing allowed.", "mm", "s_max"),
            Output("edge_limit", "Largest distance from connector edge to flange edge allowed.", "mm", "e_max"),
            Output("spacing_ratio", "Spacing divided by its limit.", "1", "s/s_max"),
            Output("edge_ratio", "Edge distance divided by its limit.", "1", "e/e_max"),
            Output("epsilon_k", "Steel grade factor.", "1", "ε_k", intermediate=True),
        ),
        formulas=(
            "ε_k = √(235/f_y)",
            "whole-length contact: s ≤ 22·t_f·ε_k; partial contact: s ≤ 15·t_f·ε_k",
            "e ≤ 9·t_f·ε_k",
        ),
        assumptions=("The top flange is in compression and is held by the connectors against local buckling.",),
        limitations=(
            "The plate slenderness limits of chapter 10 for the web and for a flange without this restraint "
            "are not checked here.",
            "The spacing limits of clause 14.7 for the connectors themselves still apply.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-7506", "mechanical/G-7502"),
        formula=_formula,
    )
)
