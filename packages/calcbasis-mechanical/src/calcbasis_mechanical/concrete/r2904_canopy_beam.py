"""mechanical/R-2904 — Beam that carries a canopy (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    crushing,
    gb50010,
    need_together,
    plastic_torsion,
    statics,
    web_factor,
)

CALC_ID = "mechanical/R-2904"


def _formula(v, ctx):
    b, h, h0 = v["width"], v["height"], v["effective_depth"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    out, span, area, edge = v["projection"], v["clear_span"], v["slab_load"], v["edge_load"]
    if area <= 0.0 and edge <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give slab_load, edge_load or both.",
            hint="Without them the beam has no torsion.",
        )
    line = v["beam_load"] + area * out + edge
    twist = area * out * (out + b / 1000.0) / 2.0 + edge * (out + b / 2000.0)
    shear, torsion = line * span / 2.0, twist * span / 2.0
    fc, ft, _ = CONCRETE[v["concrete"]]
    modulus = plastic_torsion(b, h)
    limit = web_factor(h0 / b) * crushing(v["concrete"]) * fc
    use = 100.0 * (shear * 1000.0 / (b * h0) + torsion * 1e6 / (0.8 * modulus)) / limit
    low_shear, low_torsion = 0.35 * ft * b * h0 / 1000.0, 0.175 * ft * modulus / 1e6
    result = {
        "moment": line * span**2 / 8.0,
        "shear": shear,
        "torsion": torsion,
        "slab_moment": area * out**2 / 2.0 + edge * out,
        "limit_use": use,
        "small_shear": low_shear,
        "small_torsion": low_torsion,
        "shear_counts": 1.0 if shear > low_shear else 0.0,
        "torsion_counts": 1.0 if torsion > low_torsion else 0.0,
    }
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("section_too_small", "Shear and torsion crush the concrete. Make the beam wider or higher.")
    if need_together(
        CALC_ID,
        "Both are needed for the safety against tipping over.",
        holding_weight=v["holding_weight"],
        holding_distance=v["holding_distance"],
    ):
        pivot = v["pivot_distance"] / 1000.0
        wide = v["canopy_width"] if v["canopy_width"] is not None else span
        arm = v["holding_distance"] - pivot
        if arm <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: holding_distance must be above pivot_distance.",
                hint="Both count from the outer face of the wall.",
            )
        tip = wide * (area * out * (out / 2.0 + pivot) + edge * (out + pivot))
        hold = v["holding_weight"] * arm
        if hold <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: holding_weight must be above zero.",
                hint="Leave holding_weight and holding_distance out to skip the check against tipping over.",
            )
        result.update({"tipping_moment": tip, "holding_moment": hold, "tipping_utilization": 100.0 * tip / hold})
        if tip > hold * (1.0 + 1e-9):
            ctx.warn(
                "tips_over", "The canopy tips over. Let the beam reach farther into the wall or put more weight on it."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam that carries a canopy (GB/T 50010)",
        version="1.0.1",
        summary="Bending moment, shear force and torsion of a beam in a wall that carries a cantilever canopy slab, the checks whether shear or torsion may be left out, and the safety against tipping over.",
        keywords=(
            "canopy",
            "torsion",
            "edge beam",
            "cantilever slab",
            "overturning",
            "GB 50010",
            "雨篷梁",
            "雨篷",
            "挑檐",
            "倾覆验算",
            "受扭",
            "弯剪扭",
        ),
        inputs=(
            positive("projection", "Projection of the canopy slab from the face of the beam.", "m", "l"),
            positive("clear_span", "Clear span of the beam over the opening.", "m", "l_n"),
            zero("slab_load", "Design load on the canopy, own weight included.", "kN/m**2", "q", "no load on the area"),
            zero(
                "edge_load",
                "Design load along the free edge, for example from a person at work or a parapet.",
                "kN/m",
                "p",
                "no load at the edge",
            ),
            zero(
                "beam_load",
                "Design load straight on the beam: own weight and the wall above.",
                "kN/m",
                "g",
                "no load on the beam itself",
            ),
            positive("width", "Width of the beam, mostly the thickness of the wall.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Distance from the top to the centre of the bottom bars.", "mm", "h_0"),
            CONCRETE_GRADE,
            positive(
                "canopy_width",
                "Length of the canopy along the wall. Left out, it is as long as the clear span.",
                "m",
                "B",
                False,
            ),
            not_negative(
                "holding_weight",
                "Permanent weight that holds the beam down, with its favourable load factor.",
                "kN",
                "G_r",
                False,
            ),
            positive(
                "holding_distance",
                "Distance from the outer face of the wall to the line of this weight.",
                "m",
                "a_r",
                False,
            ),
            zero(
                "pivot_distance",
                "Distance from the outer face of the wall to the line around which the canopy tips.",
                "mm",
                "x_0",
                "the outer face itself",
            ),
        ),
        outputs=(
            Output("torsion", "Torsion at the support of the beam.", "kN*m", "T"),
            Output("shear", "Shear force at the support.", "kN", "V"),
            Output("moment", "Bending moment in the middle.", "kN*m", "M"),
            Output("slab_moment", "Moment of the canopy slab at the beam, per metre.", "kN*m/m", "m_s"),
            Output("limit_use", "Shear and torsion over the section limit.", "percent", "η"),
            Output(
                "shear_counts", "1 if shear must be counted together with torsion, 0 if it may be left out.", "1", "k_V"
            ),
            Output("torsion_counts", "1 if torsion must be counted, 0 if it may be left out.", "1", "k_T"),
            Output("small_shear", "Shear force up to which it may be left out.", "kN", "V_0"),
            Output("small_torsion", "Torsion up to which it may be left out.", "kN*m", "T_0"),
            Output("tipping_moment", "Moment that tips the canopy over.", "kN*m", "M_ov"),
            Output("holding_moment", "Moment that holds it.", "kN*m", "M_r"),
            Output("tipping_utilization", "Tipping moment over the holding moment.", "percent", "η_r"),
        ),
        formulas=(
            "V = (g + q·l + p)·l_n/2, M = (g + q·l + p)·l_n²/8",
            "T = (q·l·(l + b)/2 + p·(l + b/2))·l_n/2",
            "m_s = q·l²/2 + p·l",
            "η = (V/(b·h_0) + T/(0.8·W_t))/(k_s·β_c·f_c), W_t = b²·(3·h − b)/6",
            "V_0 = 0.35·f_t·b·h_0, T_0 = 0.175·f_t·W_t",
            "M_ov = B·(q·l·(l/2 + x_0) + p·(l + x_0))",
            "M_r = G_r·(a_r − x_0), η_r = M_ov/M_r",
        ),
        assumptions=(
            "The beam rests freely for bending, and the wall holds both of its ends fully against twisting.",
            "The canopy slab passes its moment evenly along the clear span.",
        ),
        limitations=(
            SCOPE,
            "Which part of the wall counts as holding weight, its load factor and the pivot distance come from the code for the wall, for masonry GB 50003.",
            "Take the largest torsion and the largest moment from their own load positions if a point load moves along the edge.",
            "Work out the bars with R-2205, and with R-2002 for bending.",
        ),
        sources=(
            gb50010("6.4.12", "When shear or torsion may be left out."),
            gb50010("6.4.1 and 6.4.3", "Section limit and torsion modulus."),
            statics,
        ),
        related=(
            "mechanical/R-2205",
            "mechanical/R-3508",
            "mechanical/R-2203",
        ),
        formula=_formula,
    )
)
