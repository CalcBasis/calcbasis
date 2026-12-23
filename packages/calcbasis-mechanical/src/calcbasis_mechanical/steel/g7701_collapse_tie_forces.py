"""mechanical/G-7701 — tie forces of a framed steel building against progressive collapse, after UFC 4-023-03, Section 3-1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._collapse import collapse_manual

CALC_ID = "mechanical/G-7701"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STRIP = 0.9144  # width of the edge strip in m, 3 ft


def _formula(v, ctx):
    long, across = v["longitudinal_span"], v["transverse_span"]
    load = 1.2 * v["dead_load"] + 0.5 * v["live_load"]
    edge = load + 1.2 * v["facade_load"] / STRIP
    inner = (3.0 * load * long, 3.0 * load * across)
    outer = (6.0 * edge * long * STRIP, 6.0 * edge * across * STRIP)
    out = {
        "longitudinal_tie": inner[0],
        "transverse_tie": inner[1],
        "longitudinal_edge_tie": outer[0],
        "transverse_edge_tie": outer[1],
        "floor_load": load,
        "edge_load": edge,
        "longitudinal_tie_spacing": 0.2 * across,
        "transverse_tie_spacing": 0.2 * long,
    }
    if v["column_area"] is not None:
        out["column_tie"] = load * v["column_area"] + 1.2 * v["facade_load"] * v["column_facade_length"]
    if v["beam_spacing"] is not None:
        out["beam_tie"] = max(inner) * v["beam_spacing"]
    uses = []
    if v["floor_tie_strength"] is not None:
        uses.append(max(inner) / v["floor_tie_strength"])
    if v["edge_tie_strength"] is not None:
        uses.append(max(outer) / v["edge_tie_strength"])
    if uses:
        out["use"] = max(uses)
        if out["use"] > 1.0:
            ctx.warn(
                "ties_too_weak",
                "The ties are weaker than the required force. Add reinforcement in the slab, or bridge over the lost column in another way.",
            )
    if v["beam_spacing"] is not None:
        ctx.warn(
            "rotation_of_beams",
            "Beams may act as ties only if they and their connections are shown to carry this force at a rotation of 0.20 rad. Otherwise the slab has to carry it.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tie forces of a steel framed building against progressive collapse, US rules",
        version="1.0.0",
        summary="Forces of the internal, edge and column ties that hold a framed building together when a column is lost, with the greatest tie spacing and the share of a beam that acts as a tie.",
        keywords=(
            "UFC 4-023-03 tie force",
            "progressive collapse tie forces steel frame",
            "peripheral tie internal tie vertical tie",
            "slab reinforcement tie composite deck collapse",
            "美标 抗连续倒塌 拉结力",
            "钢框架 周边拉结 内部拉结",
            "UFC 4-023-03 拉结强度",
        ),
        inputs=(
            Param("dead_load", "Dead load of the floor.", unit="kPa", symbol="D", **_POS),
            Param("live_load", "Live load of the floor, not reduced.", unit="kPa", symbol="L", hard_min=0.0),
            Param(
                "longitudinal_span",
                "Greatest distance between column lines in the long direction, of any two neighbouring bays.",
                unit="m",
                symbol="L_1",
                **_POS,
            ),
            Param(
                "transverse_span",
                "Greatest distance between column lines in the other direction.",
                unit="m",
                symbol="L_2",
                **_POS,
            ),
            Param(
                "facade_load",
                "Dead load of the cladding per length of the floor edge.",
                unit="kN/m",
                symbol="f",
                default=0.0,
                default_reason="No cladding on the frame.",
                hard_min=0.0,
            ),
            Param(
                "column_area",
                "Floor area that one storey brings to the column. Entered: the column tie is found.",
                unit="m^2",
                symbol="A",
                required=False,
                **_POS,
            ),
            Param(
                "column_facade_length",
                "Length of the floor edge that belongs to the column.",
                unit="m",
                symbol="l_f",
                default=0.0,
                default_reason="Inner column.",
                hard_min=0.0,
            ),
            Param(
                "beam_spacing",
                "Spacing of beams that are to act as ties.",
                unit="m",
                symbol="s",
                required=False,
                **_POS,
            ),
            Param(
                "floor_tie_strength",
                "Design tensile strength of the internal ties per width of floor, in the weaker direction.",
                unit="kN/m",
                symbol="R_i",
                required=False,
                **_POS,
            ),
            Param(
                "edge_tie_strength",
                "Design tensile strength of the edge ties.",
                unit="kN",
                symbol="R_p",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("longitudinal_tie", "Internal tie force per width of floor, long direction.", "kN/m", "F_1"),
            Output("transverse_tie", "Internal tie force per width of floor, other direction.", "kN/m", "F_2"),
            Output("longitudinal_edge_tie", "Edge tie force along the long side.", "kN", "F_p1"),
            Output("transverse_edge_tie", "Edge tie force along the other side.", "kN", "F_p2"),
            Output("column_tie", "Tension that the column and its splices must carry.", "kN", "F_v"),
            Output("beam_tie", "Greatest tie force in one beam.", "kN", "F_b"),
            Output("use", "Greatest tie force over tie strength. At most 1.", "1", "η"),
            Output(
                "longitudinal_tie_spacing", "Greatest spacing of the ties that run in the long direction.", "m", "s_1"
            ),
            Output(
                "transverse_tie_spacing", "Greatest spacing of the ties that run in the other direction.", "m", "s_2"
            ),
            Output("floor_load", "Floor load for the tie forces.", "kPa", "w_F", intermediate=True),
            Output("edge_load", "Load of the edge strip, cladding included.", "kPa", "w_Fp", intermediate=True),
        ),
        formulas=(
            "w_F = 1.2·D + 0.5·L; w_Fp = w_F + 1.2·f/L_p; L_p = 0.914 m",
            "F_1 = 3·w_F·L_1; F_2 = 3·w_F·L_2",
            "F_p1 = 6·w_Fp·L_1·L_p; F_p2 = 6·w_Fp·L_2·L_p",
            "F_v = w_F·A + 1.2·f·l_f; F_b = max(F_1; F_2)·s",
            "s_1 = 0.2·L_2; s_2 = 0.2·L_1",
            "η = max(max(F_1; F_2)/R_i; max(F_p1; F_p2)/R_p)",
        ),
        assumptions=(
            "The floor has one load over the whole storey. With different loads, divide the floor as the manual says.",
            "The tie strength counts alone, without the forces from normal loads.",
        ),
        limitations=(
            "The edge ties lie within 0.91 m of the edge and run around corners without a gap.",
            "The floor must keep the tie strength while it turns by 0.20 rad.",
            "Buildings of a higher risk class also need a check for a lost column. See G-7703.",
            "EN 1991-1-7 has other tie forces. See L-9107.",
            "This is the edition of July 2009 as first issued. Later changes exist, so check the edition that your project uses.",
        ),
        sources=(collapse_manual("Section 3-1, equations 3-1 to 3-6, pages 21 to 33"),),
        related=(
            "mechanical/G-7703",
            "mechanical/L-9107",
        ),
        formula=_formula,
    )
)
