"""mechanical/G-7608 — composite columns of bridges, AASHTO LRFD 6.9.5 in the FHWA handbook."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aashto_girder import column_strength
from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7608"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_FACTORS = {"encased": (0.7, 0.6, 0.2), "filled": (1.0, 0.85, 0.4)}


def _formula(v, ctx):
    steel, concrete, bars = v["steel_area"], v["concrete_area"], v["rebar_area"]
    fy, fr, fc, e = v["yield_strength"], v["rebar_yield_strength"], v["concrete_strength"], v["elastic_modulus"]
    share = steel / (steel + concrete + bars)
    if share < 0.04:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel section is {100 * share:.1f} % of the total area, below 4 %. No result is returned.",
            hint="Design the member as a reinforced concrete column.",
        )
    if v["wall_slenderness"] is not None and v["kind"] == "filled":
        limit = (2.8 if v["shape"] == "circular" else 1.7) * sqrt(e / fy)
        if v["wall_slenderness"] > limit:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the tube wall is too slender (limit {limit:.1f}). No result is returned.",
                hint="Use a thicker tube.",
            )
    c1, c2, c3 = _FACTORS[v["kind"]]
    fmy = fy + (c1 * fr * bars + c2 * fc * concrete) / steel
    em = e + c3 * v["concrete_modulus"] * concrete / steel
    radius = max(v["radius_of_gyration"], 0.3 * v["overall_width"])
    squash = fmy * steel / 1000.0
    slenderness = v["effective_length"] * 1000.0 / radius
    elastic = pi**2 * em * steel / slenderness**2 / 1000.0
    nominal = column_strength(squash, elastic)
    out = {
        "design_resistance": v["compression_factor"] * nominal,
        "nominal_resistance": nominal,
        "squash_load": squash,
        "elastic_load": elastic,
        "modified_yield_strength": fmy,
        "modified_modulus": em,
        "modified_radius": radius,
        "slenderness": slenderness,
        "steel_share": share,
    }
    if v["compression"] is not None:
        out["utilisation"] = v["compression"] / out["design_resistance"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The compression is above the design resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite column of a bridge: concrete-filled tube or encased section (AASHTO LRFD)",
        version="1.0.0",
        summary="Design compression resistance of a concrete-filled steel tube or a steel section encased in concrete, with a modified yield strength, modulus and radius of gyration.",
        keywords=(
            "AASHTO composite column 6.9.5",
            "concrete-filled tube bridge pier column",
            "encased steel section column bridge",
            "modified yield strength F_my modified modulus E_m",
            "钢混组合柱 桥墩 AASHTO",
            "钢管混凝土 桥梁 轴压承载力",
            "型钢混凝土柱 折算屈服强度",
        ),
        inputs=(
            Param("kind", "Kind of column.", kind="choice", choices=("encased", "filled")),
            Param("steel_area", "Area of the steel section or tube.", unit="mm^2", symbol="A_s", **_POS),
            Param("concrete_area", "Area of the concrete.", unit="mm^2", symbol="A_c", **_POS),
            Param(
                "rebar_area",
                "Area of the continuous longitudinal bars.",
                unit="mm^2",
                symbol="A_rs",
                default=0.0,
                default_reason="No bars.",
                hard_min=0.0,
            ),
            Param(
                "yield_strength",
                "Yield strength of the steel section, at most 415 MPa (60 ksi).",
                unit="MPa",
                symbol="F_y",
                hard_max=415.0,
                **_POS,
            ),
            Param(
                "rebar_yield_strength",
                "Yield strength of the bars, at most 415 MPa (60 ksi).",
                unit="MPa",
                symbol="F_yrs",
                default=415.0,
                default_reason="Upper limit of the method.",
                hard_max=415.0,
                **_POS,
            ),
            Param(
                "concrete_strength",
                "Compressive strength of the concrete, 20 to 56 MPa (3 to 8 ksi).",
                unit="MPa",
                symbol="f'_c",
                hard_min=20.0,
                hard_max=56.0,
            ),
            Param(
                "concrete_modulus",
                "Short-term modulus of elasticity of the concrete.",
                unit="MPa",
                symbol="E_c",
                **_POS,
            ),
            Param(
                "radius_of_gyration",
                "Radius of gyration of the steel section in the plane of buckling.",
                unit="mm",
                symbol="r_s",
                **_POS,
            ),
            Param(
                "overall_width",
                "Overall width of the composite section in the plane of buckling.",
                unit="mm",
                symbol="B_c",
                **_POS,
            ),
            Param("effective_length", "Effective length.", unit="m", symbol="K·L", **_POS),
            Param("wall_slenderness", "b/t or D/t of a filled tube.", unit="1", symbol="b/t", required=False, **_POS),
            Param(
                "shape",
                "Shape of a filled tube.",
                kind="choice",
                choices=("rectangular", "circular"),
                default="rectangular",
                default_reason="Gives the lower limit.",
            ),
            Param("compression", "Factored compression.", unit="kN", symbol="P_u", required=False, hard_min=0.0),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
            Param(
                "compression_factor",
                "Resistance factor for compression.",
                unit="1",
                symbol="φ_c",
                default=0.9,
                default_reason="Value in the handbook.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_resistance", "Design compression resistance.", "kN", "φ_c·P_n"),
            Output("nominal_resistance", "Nominal compression resistance.", "kN", "P_n"),
            Output("utilisation", "Compression over the design resistance.", "1", "U"),
            Output("squash_load", "Stub column strength.", "kN", "P_o", intermediate=True),
            Output("elastic_load", "Elastic buckling load.", "kN", "P_e", intermediate=True),
            Output("modified_yield_strength", "Modified yield strength.", "MPa", "F_my", intermediate=True),
            Output("modified_modulus", "Modified modulus of elasticity.", "MPa", "E_m", intermediate=True),
            Output("modified_radius", "Modified radius of gyration.", "mm", "r_m", intermediate=True),
            Output("slenderness", "Modified slenderness.", "1", "K·L/r_m", intermediate=True),
            Output("steel_share", "Steel section over the total area.", "1", "ρ_s", intermediate=True),
        ),
        formulas=(
            "F_my = F_y + c_1·F_yrs·A_rs/A_s + c_2·f'_c·A_c/A_s",
            "E_m = E + c_3·E_c·A_c/A_s, r_m = max(r_s, 0.3·B_c)",
            "Encased: c_1 = 0.7, c_2 = 0.6, c_3 = 0.2",
            "Filled: c_1 = 1.0, c_2 = 0.85, c_3 = 0.4",
            "P_o = F_my·A_s, P_e = π²·E_m·A_s/(K·L/r_m)²",
            "P_e ≥ 0.44·P_o: P_n = 0.658^(P_o/P_e)·P_o, otherwise P_n = 0.877·P_e",
            "A_s ≥ 4 % of the total area",
            "Filled: b/t ≤ 1.7·√(E/F_y), D/t ≤ 2.8·√(E/F_y)",
        ),
        assumptions=(
            "Steel and concrete act together over the whole length.",
            "The concrete has normal weight.",
            "Longitudinal bars, ties and cover meet the rules of the standard.",
        ),
        limitations=(
            "Bending is not included.",
            "The transfer of load between steel and concrete is a separate check.",
            "Newer AISC rules give other values. See mechanical/G-7601 and mechanical/G-7602.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("behavior", "5.2.7.1 (equations 5.2.7-1 to 5.2.7-7)"),),
        related=(
            "mechanical/G-7601",
            "mechanical/G-7602",
            "mechanical/G-7199",
        ),
        formula=_formula,
    )
)
