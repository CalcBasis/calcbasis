"""mechanical/A-6411 — welds to SP 128.13330."""

from __future__ import annotations

from math import hypot, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, outside, passes, positive
from ._sp128 import SP_NOTE, WORKING, sp128

CALC_ID = "mechanical/A-6411"
DEPTH = {"automatic_one_or_two_passes": 0.9, "other": 0.7}
LEAST_LENGTH = 40.0


def _formula(v, ctx):
    size, strength = v["size"], v["weld_strength"] * v["working_factor"]
    fillet = v["weld"] == "fillet"
    loss = 0.0 if v["run_off_tabs"] == "yes" else 3.0 * size
    length = v["length"] - loss
    if length <= 0.0:
        raise outside(CALC_ID, "nothing is left of the weld after the ends are taken off.", "Use a longer weld.")
    throat = DEPTH[v["process"]] * size if fillet else size
    area = throat * length * v["runs"]
    normal, shear = v["force"] * 1.0e3 / area, v["shear"] * 1.0e3 / area
    normal += v["bending_stress"]
    combined = hypot(normal, shear) if fillet else normal / 2.0 + sqrt(normal**2 / 4.0 + shear**2)
    use = combined / strength
    passes(ctx, use, "The weld")
    if fillet:
        if length < LEAST_LENGTH * (1.0 - EPS):
            ctx.warn("weld_too_short", "The effective length of a fillet weld must be at least 40 mm.")
        if v["direction"] == "side" and length > 50.0 * size * (1.0 + EPS):
            ctx.warn("weld_too_long", "The effective length of a side weld may not be more than 50 times its leg.")
    return {
        "resistance": area * strength / 1.0e3,
        "utilization": use,
        "stress": combined,
        "effective_length": length,
        "throat": throat,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Butt and fillet joints made by welding in aluminium (Russian code SP 128)",
        version="1.0.0",
        summary=(
            "Strength of butt welds and fillet welds in aluminium by SP 128.13330.2016, with the ends that do not count, the "
            "depth by the welding process, and normal and shear stress together."
        ),
        keywords=(
            "SP 128.13330 aluminium weld strength",
            "Russian code aluminium fillet weld butt weld",
            "сварные соединения алюминий расчет СП 128",
            "угловой шов алюминий катет расчетная длина",
            "俄标 铝合金 焊缝 强度",
            "俄罗斯规范 铝结构 对接焊缝 角焊缝",
        ),
        inputs=(
            choice("weld", "Kind of weld.", "butt", "fillet"),
            positive("size", "Butt weld: thickness of the thinner part. Fillet weld: leg.", "mm", "k_f"),
            positive("length", "Full length of one weld run.", "mm", "l"),
            positive(
                "runs",
                "Number of equal welds that share the force.",
                "1",
                "n",
                whole=True,
                default=1.0,
                default_reason="One weld.",
            ),
            positive(
                "weld_strength",
                "Design strength of the weld: R_w of a butt weld in this kind of stress, or R_wf of a fillet weld, tables 8 "
                "and 9 of the amended code.",
                "MPa",
                "R_w",
            ),
            WORKING,
            load("force", "Design force across the butt weld, or on the fillet welds.", "kN", "N"),
            load(
                "shear",
                "Shear force along the butt weld, or a second force on the fillet welds at a right angle to the first.",
                "kN",
                "Q",
                default=0.0,
                default_reason="One force.",
            ),
            load(
                "bending_stress",
                "Stress from bending at the same point, in the direction of the first force.",
                "MPa",
                "σ_b",
                default=0.0,
                default_reason="No bending.",
            ),
            choice(
                "process",
                "Fillet weld: automatic_one_or_two_passes, or other (automatic with more passes, by hand, mechanized).",
                *DEPTH,
                default="other",
                default_reason="The lower depth.",
            ),
            choice(
                "run_off_tabs",
                "yes if the weld is run out past the joint on tabs, so that its full length counts.",
                "no",
                "yes",
                default="no",
                default_reason="The ends do not count.",
            ),
            choice(
                "direction",
                "Fillet weld: end (across the force) or side (along the force).",
                "side",
                "end",
                default="side",
                default_reason="The length limit is for side welds.",
            ),
        ),
        outputs=(
            Output("resistance", "Force that the welds can carry when no other force acts.", "kN", "N_R"),
            Output("utilization", "Stress over the design strength.", "1", "U"),
            Output("stress", "Stress in the weld from all actions.", "MPa", "σ_w"),
            Output("effective_length", "Length that counts for one weld.", "mm", "l_w", intermediate=True),
            Output("throat", "Thickness that counts.", "mm", "t_w", intermediate=True),
        ),
        formulas=(
            "l_w = l − 3·k_f; l with run-off tabs",
            "t_w = k_f (butt), 0.9·k_f or 0.7·k_f by the process (fillet)",
            "σ_1 = N/(n·t_w·l_w) + σ_b, τ = Q/(n·t_w·l_w)",
            "σ_w = σ_1/2 + sqrt(σ_1²/4 + τ²) (butt), sqrt(σ_1² + τ²) (fillet)",
            "N_R = n·t_w·l_w·R_w·γ_c",
            "U = σ_w/(R_w·γ_c)",
        ),
        assumptions=(SP_NOTE, "The leg is that of the isosceles triangle that fits inside the fillet weld."),
        limitations=(
            "The metal beside the weld is often weaker than the weld. Check it with its own design strength.",
            "The leg should be at least the thickness of the thinner part. This is not checked.",
            "Welds between web and flange of a beam have their own formulas in the code.",
        ),
        sources=(
            sp128("10.1, table 38, formula (87); 12.2.6", "Butt and fillet welds and their least and largest length."),
        ),
        related=("mechanical/A-6401", "mechanical/A-6402", "mechanical/A-6303"),
        formula=_formula,
    )
)
