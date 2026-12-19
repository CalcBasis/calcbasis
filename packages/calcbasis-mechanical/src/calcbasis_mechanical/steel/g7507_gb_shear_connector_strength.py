"""mechanical/G-7507 — GB 50017 design shear strength of headed studs and channel connectors."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7507"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="14.3.1, expressions (14.3.1-1) and (14.3.1-2); 14.3.2, expressions (14.3.2-1) and (14.3.2-2); 14.3.3",
    note="Headed stud: N_v = 0.43·A_s·√(E_c·f_c) ≤ 0.7·A_s·f_u. Channel: N_v = 0.26·(t + 0.5·t_w)·l_c·√(E_c·f_c), "
    "t being the mean flange thickness, t_w the web thickness and l_c the length of the channel. Studs in "
    "a slab on profiled sheeting: ribs parallel to the beam with b_w/h_e < 1.5, "
    "β_v = 0.6·(b_w/h_e)·((h_d − h_e)/h_e) ≤ 1; ribs across the beam, "
    "β_v = 0.85/√n_0·(b_w/h_e)·((h_d − h_e)/h_e) ≤ 1 with n_0 the studs in one rib at a section, not more "
    "than 3. b_w is the mean rib width (the top width when the rib is narrower at the top), h_e the rib "
    "height, h_d the stud height. Connectors in a hogging region: times 0.9. Method cited; text not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

TYPES = ("stud", "channel")
DECKS = ("solid_slab", "ribs_parallel", "ribs_perpendicular")
REGIONS = {"sagging": 1.0, "hogging": 0.9}
_STUD = ("stud_diameter", "stud_tensile_strength")
_CHANNEL = ("flange_thickness", "web_thickness", "channel_length")
_DECK = ("rib_width", "rib_height", "stud_height")


def stud_strength(area: float, concrete_modulus: float, concrete_strength: float, tensile_strength: float):
    """(concrete-governed value, steel cap) of (14.3.1-1) in N."""
    return 0.43 * area * math.sqrt(concrete_modulus * concrete_strength), 0.7 * area * tensile_strength


def channel_strength(flange: float, web: float, length: float, concrete_modulus: float, concrete_strength: float):
    return 0.26 * (flange + 0.5 * web) * length * math.sqrt(concrete_modulus * concrete_strength)


def deck_factor(deck: str, rib_width: float, rib_height: float, stud_height: float, studs_per_rib: int) -> float:
    shape = rib_width / rib_height * (stud_height - rib_height) / rib_height
    if deck == "ribs_parallel":
        return 1.0 if rib_width / rib_height >= 1.5 else min(1.0, 0.6 * shape)
    return min(1.0, 0.85 / math.sqrt(min(studs_per_rib, 3)) * shape)


def _need(v, names, what):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError("invalid_value", f"{missing[0]} is missing.", hint=f"Enter {', '.join(names)} for {what}.")


def _refuse(v, names, what):
    extra = [n for n in names if v[n] is not None]
    if extra:
        raise CalcError("invalid_value", f"{extra[0]} does not apply to {what}.", hint=f"Leave {extra[0]} out.")


def _formula(v, ctx):
    kind, deck = v["connector_type"], v["deck"]
    ec, fc = v["concrete_modulus"], v["concrete_strength"]
    out = {"region_factor": REGIONS[v["region"]]}
    if kind == "stud":
        _need(v, _STUD, "a stud")
        _refuse(v, _CHANNEL, "a stud")
        area = math.pi * v["stud_diameter"] ** 2 / 4.0
        concrete, steel = stud_strength(area, ec, fc, v["stud_tensile_strength"])
        out["stud_area"] = area
        out["concrete_value"] = concrete * 1e-3
        out["steel_limit"] = steel * 1e-3
        basic = min(concrete, steel)
        factor = 1.0
        if deck == "solid_slab":
            _refuse(v, _DECK, "a solid slab")
        else:
            _need(v, _DECK, "a slab on profiled sheeting")
            if v["stud_height"] <= v["rib_height"]:
                raise CalcError(
                    "out_of_scope",
                    "The stud does not project above the rib.",
                    hint="The stud height must exceed the rib height.",
                )
            factor = deck_factor(deck, v["rib_width"], v["rib_height"], v["stud_height"], int(v["studs_per_rib"]))
        out["deck_factor"] = factor
    else:
        _need(v, _CHANNEL, "a channel")
        _refuse(v, _STUD + _DECK, "a channel")
        if deck != "solid_slab":
            raise CalcError(
                "out_of_scope",
                "The sheeting reductions of clause 14.3.2 are given for studs only.",
                hint="Use deck solid_slab for a channel connector.",
            )
        basic = channel_strength(v["flange_thickness"], v["web_thickness"], v["channel_length"], ec, fc)
        factor = 1.0
    out["basic_strength"] = basic * 1e-3
    out["strength"] = basic * factor * out["region_factor"] * 1e-3
    return out


def _opt(name, description, unit, symbol):
    return Param(name, description, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of headed studs and channel connectors (GB 50017)",
        version="1.0.0",
        summary=(
            "Design shear strength of one shear connector of a composite beam per GB 50017 clauses 14.3.1 to "
            "14.3.3: headed studs with the steel limit, channel connectors, the reductions for slabs on "
            "profiled sheeting and the 0.9 factor in hogging regions."
        ),
        keywords=(
            "GB 50017 headed stud shear strength",
            "channel shear connector capacity",
            "stud in profiled sheeting reduction factor",
            "composite beam shear connector design strength",
            "栓钉抗剪承载力",
            "圆柱头焊钉 受剪承载力设计值",
            "槽钢连接件",
            "压型钢板 焊钉 折减系数",
        ),
        inputs=(
            Param("connector_type", "Headed stud or channel.", kind="choice", choices=TYPES),
            Param("concrete_modulus", "Modulus of elasticity of the concrete.", unit="MPa", symbol="E_c", **_POS),
            Param(
                "concrete_strength",
                "Design compressive strength of the concrete.",
                unit="MPa",
                symbol="f_c",
                **_POS,
            ),
            _opt("stud_diameter", "Shank diameter of the stud.", "mm", "d"),
            _opt("stud_tensile_strength", "Tensile strength f_u of the stud (GB/T 10433).", "MPa", "f_u"),
            _opt("flange_thickness", "Channel: mean flange thickness.", "mm", "t"),
            _opt("web_thickness", "Channel: web thickness.", "mm", "t_w"),
            _opt("channel_length", "Channel: length of the connector.", "mm", "l_c"),
            Param(
                "deck",
                "Solid slab, or profiled sheeting with ribs parallel to or across the beam.",
                kind="choice",
                choices=DECKS,
                default="solid_slab",
                default_reason="No sheeting reduction unless a profiled sheet is stated.",
            ),
            _opt("rib_width", "Mean width of the concrete rib (top width if narrower at the top).", "mm", "b_w"),
            _opt("rib_height", "Height of the concrete rib.", "mm", "h_e"),
            _opt("stud_height", "Height of the stud.", "mm", "h_d"),
            Param(
                "studs_per_rib",
                "Ribs across the beam: studs in one rib at a section.",
                symbol="n_0",
                whole=True,
                default=1,
                default_reason="One stud per rib is the usual arrangement.",
                hard_min=1,
                hard_max=10,
            ),
            Param(
                "region",
                "Sagging or hogging moment region.",
                kind="choice",
                choices=tuple(REGIONS),
                default="sagging",
                default_reason="The 0.9 factor applies only where hogging is stated.",
            ),
        ),
        outputs=(
            Output("strength", "Design shear strength of one connector.", "kN", "N_v"),
            Output("basic_strength", "Strength before the sheeting and region factors.", "kN", "N_v0"),
            Output("deck_factor", "Reduction for profiled sheeting.", "1", "β_v"),
            Output("concrete_value", "Stud: 0.43·A_s·√(E_c·f_c).", "kN", "N_c", intermediate=True),
            Output("steel_limit", "Stud: 0.7·A_s·f_u.", "kN", "N_s", intermediate=True),
            Output("stud_area", "Shank area of the stud.", "mm**2", "A_s", intermediate=True),
            Output("region_factor", "1.0 in sagging regions, 0.9 in hogging regions.", "1", "k_r", intermediate=True),
        ),
        formulas=(
            "stud: N_v0 = 0.43·A_s·√(E_c·f_c) ≤ 0.7·A_s·f_u",
            "channel: N_v0 = 0.26·(t + 0.5·t_w)·l_c·√(E_c·f_c)",
            "ribs parallel, b_w/h_e < 1.5: β_v = 0.6·(b_w/h_e)·(h_d − h_e)/h_e ≤ 1",
            "ribs across: β_v = 0.85/√n_0·(b_w/h_e)·(h_d − h_e)/h_e ≤ 1",
            "N_v = β_v·k_r·N_v0, k_r = 0.9 in hogging regions",
        ),
        assumptions=("Not more than three studs per rib are counted in the reduction for ribs across the beam.",),
        limitations=(
            "Strength of one connector. The number and spacing follow clause 14.3.4 (G-7506).",
            "The welds of a channel connector are designed for N_v separately.",
            "Stud dimensions, spacing and cover follow clause 14.7; they are not checked here.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-7506", "mechanical/G-7501"),
        formula=_formula,
    )
)
