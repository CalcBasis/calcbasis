"""mechanical/A-6409 — strength of welds (Aluminum Design Manual 2020)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._adm2020 import ADM_NOTE, METHOD, available, errata_2015, errata_may, optional_load
from ._en1999 import EPS, bad, choice, need, outside, passes, positive

CALC_ID = "mechanical/A-6409"
KINDS = ("complete_groove", "partial_groove", "fillet", "plug", "stud")
FILLET_SIZES = ((6.0, 3.0), (13.0, 5.0), (20.0, 6.0))


def _fillet(v, ctx, out):
    size, length = need(v, "size", "A fillet weld"), need(v, "length", "A fillet weld")
    if length < 4.0 * size * (1.0 - EPS):
        size = length / 4.0
        ctx.warn("short_weld", "The weld is shorter than 4 times its size. Its size counts as a quarter of its length.")
    if v["end_loaded"] == "yes" and length > 100.0 * size:
        length = 100.0 * size
        ctx.warn("long_weld", "Only 100 times the weld size counts as length of a weld that is loaded from its end.")
    if v["thicker_part"] is not None:
        out["least_size"] = next((least for limit, least in FILLET_SIZES if v["thicker_part"] <= limit), 8.0)
        if v["size"] < out["least_size"] * (1.0 - EPS):
            ctx.warn("small_weld", "The fillet weld is smaller than the least size for this thickness.")
    throat = size / sqrt(2.0) if v["throat"] is None else v["throat"] * size / v["size"]
    base = 0.6 * v["base_strength"], size * length
    metal = 0.6 * 0.85 * v["filler_strength"], throat * length
    return base, metal


def _areas(v, ctx, out):
    """Nominal stress and area of the base metal and of the weld metal."""
    kind, tension = v["weld"], v["load"] == "normal"
    base, filler = v["base_strength"], v["filler_strength"]
    if kind == "fillet":
        return _fillet(v, ctx, out)
    if kind == "stud":
        diameter, pitch = need(v, "diameter", "A stud"), need(v, "pitch", "A stud")
        core = diameter - 1.191 * pitch
        if core <= 0.0:
            raise bad("The thread is deeper than the stud.", "Check the diameter and the pitch.")
        share = 1.0 if tension else 0.6
        return (share * base, pi * diameter**2 / 4.0), (share * filler, pi * core**2 / 4.0)
    if kind == "plug":
        if tension:
            raise outside(CALC_ID, "plug and slot welds are for shear only.", "Choose shear, or another weld.")
        area = need(v, "plug_area", "A plug or slot weld")
        return (0.6 * base, area), (0.6 * filler, area)
    area = need(v, "size", "A groove weld") * need(v, "length", "A groove weld")
    share = 1.0 if tension else 0.6
    return (share * base, area), ((share if kind == "complete_groove" else 0.6) * filler, area)


def _formula(v, ctx):
    out = {}
    transverse = v["load"] == "transverse"
    if transverse and v["weld"] != "fillet":
        raise bad("The load direction transverse is for fillet welds.", "Use normal or shear for this weld.")
    if v["load"] == "normal" and v["weld"] == "fillet":
        raise bad("A fillet weld counts as loaded in shear.", "Use shear, or transverse for a load across the weld.")
    (base_stress, base_area), (weld_stress, weld_area) = _areas(v, ctx, out)
    more = 1.36 if transverse else 1.0  # note 1 of the table stands at the weld metal only
    strengths = base_stress * base_area, more * weld_stress * weld_area
    out["base_strength_nominal"], out["weld_strength_nominal"] = (value / 1.0e3 for value in strengths)
    out["nominal_strength"] = min(strengths) / 1.0e3
    out["available_strength"] = available(min(strengths), "weld", v["method"]) / 1.0e3
    out["governing"] = 1 if strengths[0] <= strengths[1] else 2
    out["weld_area"] = weld_area
    if v["force"] is not None:
        out["utilization"] = v["force"] / out["available_strength"]
        passes(ctx, out["utilization"], "The weld")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength of aluminium welds: groove, fillet, plug and stud (US manual 2020)",
        version="1.0.1",
        summary=(
            "Force that an aluminium weld may carry, as the lesser of the softened base metal and the weld metal, by the "
            "Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum fillet weld strength ADM J.2.2",
            "aluminum groove weld allowable force Ftuw",
            "aluminum weld filler 4043 5356 5556 shear strength",
            "铝合金 焊缝 承载力 美标 2020",
            "铝合金 角焊缝 对接焊缝 强度 美标",
        ),
        inputs=(
            choice(
                "weld",
                "Weld: complete_groove (full penetration), partial_groove, fillet, plug (or slot) or stud.",
                *KINDS,
            ),
            choice(
                "load",
                "Load: normal (tension or compression across a groove weld, tension in a stud), shear, or transverse (fillet "
                "weld with the load across its length).",
                "normal",
                "shear",
                "transverse",
            ),
            positive("base_strength", "Tensile strength of the welded base metal, the weaker part.", "MPa", "F_tuw"),
            positive("filler_strength", "Tensile strength of the weld metal of this filler.", "MPa", "F_tux"),
            positive(
                "size",
                "Size of the weld: leg of a fillet weld, thickness of the thinner part, or depth of a partial groove.",
                "mm",
                "S_w",
                required=False,
            ),
            positive("length", "Effective length of the weld.", "mm", "L_we", required=False),
            positive(
                "throat",
                "Throat of a fillet weld, if its legs are not equal.",
                "mm",
                "S_we",
                required=False,
            ),
            choice(
                "end_loaded",
                "Is the fillet weld loaded from its end, along its length, as at the end of a bar: yes or no.",
                "no",
                "yes",
                default="no",
                default_reason="The force enters along the whole weld.",
            ),
            positive("thicker_part", "For fillet welds: thickness of the thicker part.", "mm", "t", required=False),
            positive("plug_area", "Area of the hole or slot of a plug weld.", "mm**2", "A_p", required=False),
            positive("diameter", "Nominal diameter of a stud.", "mm", "D", required=False),
            positive("pitch", "Thread pitch of a stud.", "mm", "p", required=False),
            METHOD,
            optional_load("force", "Force on the weld.", "kN", "R_r"),
        ),
        outputs=(
            Output("available_strength", "Force that the weld may carry.", "kN", "R_a"),
            Output("nominal_strength", "Nominal strength.", "kN", "R_n"),
            Output("base_strength_nominal", "Nominal strength of the base metal.", "kN", "R_B"),
            Output("weld_strength_nominal", "Nominal strength of the weld metal.", "kN", "R_W"),
            Output("governing", "What governs: 1 base metal, 2 weld metal.", "1", "n"),
            Output("least_size", "Least size of a fillet weld for the thickness.", "mm", "S_min"),
            Output("utilization", "Force over strength.", "1", "U"),
            Output("weld_area", "Effective area of the weld metal.", "mm**2", "A_we", intermediate=True),
        ),
        formulas=(
            "R_B = F_tuw·S_w·L_we, R_W = F_tux·S_w·L_we (complete_groove, normal)",
            "R_B = F_tuw·S_w·L_we, R_W = 0.6·F_tux·S_w·L_we (partial_groove, normal)",
            "R_B = 0.6·F_tuw·S_w·L_we, R_W = 0.6·F_tux·S_w·L_we (groove, shear)",
            "R_B = 0.6·F_tuw·S_w·L_we, R_W = 0.6·0.85·F_tux·S_we·L_we, S_we = S_w/sqrt(2) (fillet); R_W times 1.36 (transverse)",
            "R_B = 0.6·F_tuw·A_p, R_W = 0.6·F_tux·A_p (plug)",
            "R_B = c·F_tuw·π·D²/4, R_W = c·F_tux·π·(D − 1.191·p)²/4, c = 1 (normal), 0.6 (shear) (stud)",
            "S_w ≤ L_we/4, L_we ≤ 100·S_w (end_loaded) (fillet)",
            "S_min = 3 for t ≤ 6, 5 for t ≤ 13, 6 for t ≤ 20, 8 for t > 20 mm",
            "R_n = min(R_B, R_W)",
            "R_a = R_n/1.95 (asd), 0.75·R_n (lrfd)",
            "U = R_r/R_a",
        ),
        assumptions=(
            ADM_NOTE,
            "The two strengths are for the welded state, from the tables of the manual or a tested procedure.",
        ),
        limitations=(
            "Welds along a member that only carry its own stress along the weld need no check for that stress.",
            "The welded base metal beside the joint must also carry the force. Use A-1206 or the net section there.",
            "Not for repeated loads. A weld that is heat treated again after welding has other strengths.",
            "The 1.36 for a load across a fillet weld is an option of the manual, for the weld metal only. With bending of the root "
            "do not use it.",
        ),
        sources=(
            errata_may("J.2, tables J.2.1 and J.2.2", "Areas, stresses, least sizes and factors."),
            errata_2015("J.2.2, table J.2.2", "The same table in the edition before."),
        ),
        related=("mechanical/A-6401", "mechanical/A-1206", "mechanical/A-1005"),
        formula=_formula,
    )
)
