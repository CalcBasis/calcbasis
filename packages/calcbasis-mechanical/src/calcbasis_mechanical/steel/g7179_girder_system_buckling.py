"""mechanical/G-7179 — global (system) lateral buckling of a narrow girder group, FHWA handbook volume 13, 2.6."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7179"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_GROUP = {2: (1.0, 1.0), 3: (1.5, 2.0), 4: (2.0, 3.0)}


def _formula(v, ctx):
    factor, bays = _GROUP[int(v["girder_count"])]
    span, spacing = v["span"] * 1e3, v["girder_spacing"] * 1e3 * bays
    i_eff = (factor * v["compression_flange_inertia"] + v["tension_side_ratio"] * v["tension_flange_inertia"]) * 1e4
    m_gs = pi**2 * spacing * v["elastic_modulus"] / span**2 * sqrt(i_eff * v["girder_inertia_x"] * 1e4) / 1e6
    out = {
        "system_buckling_moment": m_gs,
        "group_buckling_moment": m_gs * v["girder_count"],
        "effective_inertia": i_eff / 1e4,
        "outer_spacing": spacing / 1e3,
    }
    if v["moment"] is not None:
        ratio = abs(v["moment"]) / m_gs
        out["utilisation"] = ratio
        out["longest_span"] = v["span"] / sqrt(ratio) if ratio else None
        if ratio > 1.0:
            ctx.warn(
                "system_buckling", "The moment is above the elastic buckling moment. More cross-frames do not help."
            )
        if not ratio:
            del out["longest_span"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="System buckling of two to four bridge girders during erection",
        version="1.0.0",
        summary=(
            "Elastic moment at which a narrow group of two to four I-girders, joined by cross-frames, buckles sideways as one "
            "unit over the whole span. Used for girder erection and deck casting."
        ),
        keywords=(
            "global lateral buckling twin girder",
            "system buckling mode girder pair",
            "girder erection stability",
            "narrow I-girder system deck placement",
            "双主梁 整体失稳 吊装",
            "钢板梁桥 施工阶段 整体侧倾 屈曲",
            "窄梁组 系统屈曲 弯矩",
        ),
        inputs=(
            Param("span", "Span of the girders.", unit="m", symbol="L_g", **_POS),
            Param("girder_spacing", "Spacing of neighbouring girders.", unit="m", symbol="S", **_POS),
            Param(
                "girder_count",
                "Girders in the group.",
                unit="1",
                symbol="n_g",
                default=2.0,
                default_reason="A pair of girders.",
                whole=True,
                hard_min=2.0,
                hard_max=4.0,
            ),
            Param(
                "girder_inertia_x",
                "Moment of inertia of one girder about its strong axis.",
                unit="cm^4",
                symbol="I_x",
                **_POS,
            ),
            Param(
                "compression_flange_inertia",
                "Moment of inertia of the compression flange of one girder about the web axis.",
                unit="cm^4",
                symbol="I_yc",
                **_POS,
            ),
            Param(
                "tension_flange_inertia",
                "Moment of inertia of the tension flange of one girder about the web axis.",
                unit="cm^4",
                symbol="I_yt",
                **_POS,
            ),
            Param(
                "tension_side_ratio",
                "Distance from the centroid to the tension flange over that to the compression flange.",
                unit="1",
                symbol="t/c",
                default=1.0,
                default_reason="Section with equal flanges.",
                **_POS,
            ),
            Param(
                "moment",
                "Largest factored moment in one girder during construction.",
                unit="kN*m",
                symbol="M_u",
                required=False,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("system_buckling_moment", "Elastic buckling moment for each girder.", "kN*m", "M_gs"),
            Output("group_buckling_moment", "The same for the whole group.", "kN*m", "M_g"),
            Output("utilisation", "Moment over the buckling moment.", "1", "U"),
            Output("longest_span", "Span at which this moment, kept constant, reaches buckling.", "m", "L_max"),
            Output("effective_inertia", "Effective out-of-plane inertia.", "cm^4", "I_eff", intermediate=True),
            Output("outer_spacing", "Distance between the outer girders.", "m", "S_o", intermediate=True),
        ),
        formulas=(
            "M_gs = π²·S_o·E/L_g²·√(I_eff·I_x)",
            "I_eff = c_n·I_yc + (t/c)·I_yt",
            "c_n = 1, 3/2, 2 and S_o = S, 2·S, 3·S for 2, 3 and 4 girders",
            "U = M_u/M_gs, L_max = L_g/√U",
        ),
        assumptions=(
            "The girders are alike, span freely between two supports and are joined by cross-frames.",
            "The supports hold the group against twist.",
            "The deck gives no help yet.",
        ),
        limitations=(
            "Elastic buckling only. Keep a good margin: imperfect girders twist well before this moment.",
            "Lateral trusses between the flanges raise the moment and are not counted.",
            "Buckling of one girder between the cross-frames is a separate check, see mechanical/G-7178 for the braces.",
        ),
        sources=(fhwa("bracing", "2.6, equations 22 and 23"),),
        related=("mechanical/G-7178",),
        formula=_formula,
    )
)
