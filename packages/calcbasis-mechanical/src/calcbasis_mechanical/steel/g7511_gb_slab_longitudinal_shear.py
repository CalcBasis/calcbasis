"""mechanical/G-7511 — GB 50017 longitudinal shear of the concrete flange of a composite beam."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7511"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="14.6.2 to 14.6.4, expressions (14.6.2-1), (14.6.2-2), (14.6.3-1) to (14.6.3-3), (14.6.4), Table 14.6.3",
    note="Longitudinal shear per unit length on the interfaces around the connectors (b-b, c-c, d-d): "
    "v = V_s/m_i. On the vertical interface through the slab (a-a): the larger of V_s/m_i·b_1/b_e and "
    "V_s/m_i·b_2/b_e. Resistance: the smaller of 0.7·f_t·b_f + 0.8·A_e·f_r and 0.25·b_f·f_c. Transverse "
    "reinforcement per unit length A_e: a-a: A_b + A_t; b-b: 2·A_b; c-c: 2·(A_b + A_bh); d-d: 2·A_bh. "
    "Minimum transverse reinforcement: A_e·f_r/b_f > 0.75 N/mm². Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

# interface -> (uses top bars, uses bottom bars, uses haunch bars, multiplier)
INTERFACES = {
    "a-a": (True, True, False, 1.0),
    "b-b": (False, True, False, 2.0),
    "c-c": (False, True, True, 2.0),
    "d-d": (False, False, True, 2.0),
}
BARS = ("top_bars", "bottom_bars", "haunch_bars")


def effective_bars(interface: str, top: float, bottom: float, haunch: float) -> float:
    use_top, use_bottom, use_haunch, factor = INTERFACES[interface]
    return factor * (top * use_top + bottom * use_bottom + haunch * use_haunch)


def interface_resistance(ft: float, bf: float, ae: float, fr: float, fc: float) -> tuple[float, float]:
    """(reinforced resistance, concrete ceiling) per unit length, N/mm with A_e in mm²/mm."""
    return 0.7 * ft * bf + 0.8 * ae * fr, 0.25 * bf * fc


def _formula(v, ctx):
    interface = v["interface"]
    flags = INTERFACES[interface][:3]
    bars = []
    for name, used in zip(BARS, flags, strict=True):
        if used and v[name] is None:
            raise CalcError(
                "invalid_value",
                f"Interface {interface} needs {name}.",
                hint="Enter the transverse bars that cross this interface (Table 14.6.3).",
            )
        bars.append((v[name] or 0.0) * 1e-3 if used else 0.0)
    ae = effective_bars(interface, *bars)
    per_length = v["span_shear"] * 1e3 / v["span_length"]
    out = {"shear_flow": per_length}
    if interface == "a-a":
        sides = [v[n] for n in ("left_width", "right_width", "effective_width")]
        if any(s is None for s in sides):
            raise CalcError(
                "invalid_value",
                "Interface a-a needs the flange widths on both sides and the effective width.",
                hint="Enter left_width, right_width and effective_width.",
            )
        b1, b2, be = sides
        if max(b1, b2) > be:
            raise CalcError(
                "invalid_value",
                "A side width of the flange is larger than the effective width.",
                hint="b_1 and b_2 are the parts of the effective width on each side of the interface.",
            )
        shear = per_length * max(b1, b2) / be
    else:
        shear = per_length
    reinforced, ceiling = interface_resistance(
        v["concrete_tensile_strength"], v["interface_length"], ae, v["rebar_strength"], v["concrete_strength"]
    )
    resistance = min(reinforced, ceiling)
    ratio = ae * v["rebar_strength"] / v["interface_length"]
    out.update(
        design_shear=shear,
        effective_bars=ae * 1e3,
        reinforced_resistance=reinforced,
        concrete_ceiling=ceiling,
        resistance=resistance,
        utilisation=shear / resistance,
        reinforcement_ratio=ratio,
    )
    if out["utilisation"] > 1.0:
        ctx.warn("check_fails", "The longitudinal shear exceeds the resistance of the interface.")
    if ratio <= 0.75:
        ctx.warn("below_minimum_reinforcement", "A_e·f_r/b_f does not exceed 0.75 N/mm² (clause 14.6.4).")
    return out


_BAR = {"unit": "mm**2/m", "required": False, "hard_min": 0.0}

register(
    Calculation(
        id=CALC_ID,
        name="Longitudinal shear of the concrete flange of a composite beam (GB 50017)",
        version="1.0.0",
        summary=(
            "Longitudinal shear per unit length on a shear interface of the concrete flange or haunch, the "
            "interface resistance with transverse reinforcement and the minimum transverse reinforcement "
            "per GB 50017 clauses 14.6.2 to 14.6.4."
        ),
        keywords=(
            "GB 50017 composite beam longitudinal shear slab",
            "transverse reinforcement concrete flange shear interface",
            "longitudinal splitting slab studs",
            "minimum transverse reinforcement composite beam",
            "组合梁 纵向抗剪",
            "混凝土翼板 横向钢筋",
            "纵向受剪界面 a-a b-b",
            "横向钢筋最小配筋率",
        ),
        inputs=(
            Param(
                "interface",
                "Shear interface: a-a through the slab beside the beam, b-b around the connectors, "
                "c-c and d-d through the haunch.",
                kind="choice",
                choices=tuple(INTERFACES),
            ),
            Param(
                "span_shear", "Longitudinal shear in the shear span (clause 14.3.4).", unit="kN", symbol="V_s", **_POS
            ),
            Param("span_length", "Length of the shear span.", unit="mm", symbol="m_i", **_POS),
            Param(
                "interface_length",
                "Length of the interface in the cross-section, the shortest line clear of the connectors.",
                unit="mm",
                symbol="b_f",
                **_POS,
            ),
            Param(
                "concrete_tensile_strength",
                "Design tensile strength of the concrete.",
                unit="MPa",
                symbol="f_t",
                **_POS,
            ),
            Param(
                "concrete_strength",
                "Design compressive strength of the concrete.",
                unit="MPa",
                symbol="f_c",
                **_POS,
            ),
            Param("rebar_strength", "Design strength of the transverse bars.", unit="MPa", symbol="f_r", **_POS),
            Param("top_bars", "Transverse bars near the top of the slab, per unit length.", symbol="A_t", **_BAR),
            Param("bottom_bars", "Transverse bars at the bottom of the slab, per unit length.", symbol="A_b", **_BAR),
            Param(
                "haunch_bars", "Transverse bars at the bottom of the haunch, per unit length.", symbol="A_bh", **_BAR
            ),
            Param(
                "left_width",
                "Part of the effective width on the left of the beam (interface a-a).",
                unit="mm",
                symbol="b_1",
                required=False,
                **_POS,
            ),
            Param(
                "right_width",
                "Part of the effective width on the right of the beam (interface a-a).",
                unit="mm",
                symbol="b_2",
                required=False,
                **_POS,
            ),
            Param(
                "effective_width",
                "Effective width of the concrete flange at mid-span (interface a-a).",
                unit="mm",
                symbol="b_e",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilisation", "Design shear divided by the interface resistance.", "1", "v_l1/v_lu1"),
            Output("design_shear", "Longitudinal shear per unit length on the interface.", "N/mm", "v_l1"),
            Output("resistance", "Interface resistance per unit length.", "N/mm", "v_lu1"),
            Output("reinforcement_ratio", "A_e·f_r/b_f, to exceed 0.75 N/mm².", "MPa", "A_e·f_r/b_f"),
            Output("effective_bars", "Transverse reinforcement counted on the interface.", "mm**2/m", "A_e"),
            Output("shear_flow", "V_s/m_i.", "N/mm", "V_s/m_i", intermediate=True),
            Output("reinforced_resistance", "0.7·f_t·b_f + 0.8·A_e·f_r.", "N/mm", "v_a", intermediate=True),
            Output("concrete_ceiling", "0.25·b_f·f_c.", "N/mm", "v_b", intermediate=True),
        ),
        formulas=(
            "b-b, c-c, d-d: v_l1 = V_s/m_i",
            "a-a: v_l1 = max(V_s/m_i·b_1/b_e, V_s/m_i·b_2/b_e)",
            "v_lu1 = min(0.7·f_t·b_f + 0.8·A_e·f_r, 0.25·b_f·f_c)",
            "A_e: a-a: A_b + A_t; b-b: 2·A_b; c-c: 2·(A_b + A_bh); d-d: 2·A_bh",
            "A_e·f_r/b_f > 0.75 N/mm²",
        ),
        assumptions=(
            "The longitudinal shear is taken from the plastic equilibrium of the shear span, spread evenly.",
            "The interface length b_f is measured by the user from the cross-section.",
        ),
        limitations=(
            "The interface length is not worked out from the connector layout.",
            "Detailing of the transverse bars follows GB 50010 and clause 14.7 and is not checked.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-7506", "mechanical/G-7501"),
        formula=_formula,
    )
)
