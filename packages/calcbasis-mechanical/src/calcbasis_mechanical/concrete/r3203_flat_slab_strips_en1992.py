"""mechanical/R-3203 — Flat slab: moments in column and middle strips (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import CYLINDER, SCOPE_EN, check_range, en1992

CALC_ID = "mechanical/R-3203"


def _formula(v, ctx):
    along, wide = v["span"], v["panel_width"]
    f, d = v["concrete_strength"], v["effective_depth"]
    check_range("en1992", f, None, CALC_ID)
    strip = min(along, wide) / 2.0
    drop = v["drop_width"]
    if drop is not None:
        if drop >= wide:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: drop_width must be below panel_width.",
                hint="It is the width of the thicker part over the column.",
            )
        if drop > min(along, wide) / 3.0:
            strip = drop
        else:
            ctx.warn(
                "small_drop",
                "The drop is not wider than a third of the short span, so it does not set the width of the column strip.",
            )
    rest = wide - strip
    top, low = v["negative_moment"], v["positive_moment"]
    up, down = v["negative_share"] / 100.0, v["positive_share"] / 100.0
    result = {
        "column_strip_negative": up * top / strip,
        "column_strip_positive": down * low / strip,
        "middle_strip_negative": (1.0 - up) * top / rest,
        "middle_strip_positive": (1.0 - down) * low / rest,
        "column_strip": strip,
        "middle_strip": rest,
    }
    if v["place"] == "interior":
        zone = 0.25 * wide
        result["column_zone"] = zone
        result["column_zone_moment"] = 0.5 * top / zone
        return result
    needed = {k: v[k] for k in ("inner_face", "column_width" if v["place"] == "edge" else "side_face")}
    missing = [k for k, x in needed.items() if x is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an edge or corner column also needs {', '.join(missing)}.",
            hint="They give the width of slab that hands its moment to the column.",
        )
    if v["place"] == "edge":
        width = v["column_width"] + v["inner_face"]
    else:
        width = v["side_face"] + v["inner_face"] / 2.0
    width = min(width, wide * 1e3)
    most = 0.17 * width * d**2 * f / 1e6
    result["transfer_width"] = width
    result["transfer_moment"] = most
    result["transfer_utilization"] = 100.0 * top / most
    if top > most * (1.0 + 1e-9):
        ctx.warn(
            "transfer_too_high",
            f"The slab can hand only {most:.4g} kN·m to this column. Lower the edge moment to this value and raise the moment of the end span.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Flat slab: moments in column and middle strips (EN 1992-1-1)",
        version="1.0.0",
        summary="Splits the moments of an equivalent frame between the column strip and the middle strip of a flat slab, with the steel over the column and the largest moment an edge column can take, to EN 1992-1-1, Annex I and 9.4.",
        keywords=(
            "flat slab",
            "equivalent frame",
            "column strip",
            "middle strip",
            "moment transfer",
            "EN 1992-1-1",
            "Eurocode 2",
            "板柱结构",
            "等代框架",
            "柱上板带",
            "跨中板带",
            "欧标无梁楼盖",
        ),
        inputs=(
            Param(
                "place",
                "Column at which the negative moment stands.",
                kind="choice",
                choices=("interior", "edge", "corner"),
            ),
            positive("span", "Span of the frame, between the axes of the columns.", "m", "l_1"),
            positive("panel_width", "Width of slab that belongs to the frame.", "m", "l_2"),
            positive("drop_width", "Width of a drop panel over the column, if there is one.", "m", "b_d", False),
            not_negative(
                "negative_moment", "Top moment of the whole width at the column, from the frame.", "kN*m", "M_n"
            ),
            not_negative("positive_moment", "Bottom moment of the whole width in the span.", "kN*m", "M_p"),
            Param(
                "negative_share",
                "Share of the top moment for the column strip, 60 to 80 %.",
                unit="percent",
                symbol="p_n",
                default=70.0,
                default_reason="the middle of the range in Table I.1",
                hard_min=60.0,
                hard_max=80.0,
            ),
            Param(
                "positive_share",
                "Share of the bottom moment for the column strip, 50 to 70 %.",
                unit="percent",
                symbol="p_p",
                default=60.0,
                default_reason="the middle of the range in Table I.1",
                hard_min=50.0,
                hard_max=70.0,
            ),
            positive("effective_depth", "Effective depth of the slab for these bars.", "mm", "d"),
            CYLINDER,
            positive("column_width", "Edge column: its side along the slab edge.", "mm", "c_z", False),
            positive(
                "inner_face",
                "Edge or corner column: distance from the slab edge to the inner face of the column, in the direction of the frame.",
                "mm",
                "y",
                False,
            ),
            positive("side_face", "Corner column: the same distance from the other slab edge.", "mm", "z", False),
        ),
        outputs=(
            Output("column_strip_negative", "Top moment per metre in the column strip.", "kN*m/m", "m_cn"),
            Output("column_strip_positive", "Bottom moment per metre in the column strip.", "kN*m/m", "m_cp"),
            Output("middle_strip_negative", "Top moment per metre in the middle strip.", "kN*m/m", "m_mn"),
            Output("middle_strip_positive", "Bottom moment per metre in the middle strip.", "kN*m/m", "m_mp"),
            Output("column_strip", "Width of the column strip.", "m", "b_c"),
            Output("middle_strip", "Width of the middle strip.", "m", "b_m"),
            Output("column_zone", "Width around an inner column that takes half of all top steel.", "m", "b_0"),
            Output("column_zone_moment", "Top moment per metre for the steel in this zone.", "kN*m/m", "m_0"),
            Output("transfer_width", "Width of slab that hands its moment to an edge or corner column.", "mm", "b_e"),
            Output("transfer_moment", "Largest moment this width can hand over.", "kN*m", "M_tm"),
            Output("transfer_utilization", "Top moment over this limit.", "percent", "η"),
        ),
        formulas=(
            "b_c = min(l_1, l_2)/2, or b_d if it is wider than min(l_1, l_2)/3; b_m = l_2 − b_c",
            "m_cn = p_n·M_n/b_c, m_cp = p_p·M_p/b_c",
            "m_mn = (1 − p_n)·M_n/b_m, m_mp = (1 − p_p)·M_p/b_m",
            "Inner column: b_0 = 0.25·l_2, m_0 = 0.5·M_n/b_0",
            "Edge column: b_e = c_z + y. Corner column: b_e = z + y/2",
            "M_tm = 0.17·b_e·d²·f_ck, η = M_n/M_tm",
        ),
        assumptions=(
            "The moments come from a frame with the full load of the panel in each direction. For upright loads the full panel width counts for its stiffness, for sideways loads 40 % of it.",
        ),
        limitations=(
            SCOPE_EN,
            "For a regular grid of columns.",
            "Annex I is informative. A National Annex may replace it.",
            "The limit at edge and corner columns is for slabs without edge beams that are designed for torsion.",
            "Check punching with mechanical/R-3304.",
        ),
        sources=(
            en1992("Annex I.1.2 with Table I.1", "Strips and shares."),
            en1992("9.4.1, 9.4.2 with Figure 9.9", "Steel over the column and width at edge columns."),
        ),
        related=(
            "mechanical/R-3304",
            "mechanical/R-3204",
            "mechanical/R-3005",
        ),
        formula=_formula,
    )
)
