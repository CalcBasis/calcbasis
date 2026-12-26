"""mechanical/Y-2311 — change gears for a thread on a lathe."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GEAR_TRAIN, scope_error

CALC_ID = "mechanical/Y-2311"


def _formula(v, ctx):
    teeth = [int(g["teeth"]) for g in v["gears"]]
    ratio = v["wanted_pitch"] / (v["screw_pitch"] * v["fixed_ratio"])
    pairs = [(a, b) for a in range(len(teeth)) for b in range(len(teeth)) if a != b]
    best = min((abs(teeth[a] / teeth[b] / ratio - 1.0), a, b) for a, b in pairs)
    choice, error = (best[1], best[2]), best[0]
    if error > 1e-12:
        for a, b in pairs:
            first = teeth[a] / (teeth[b] * ratio)
            for c, d in pairs:
                if c < a or d in (a, b) or c in (a, b):
                    continue
                other = abs(first * teeth[c] / teeth[d] - 1.0)
                if other < error - 1e-12:
                    choice, error = (a, b, c, d), other
    if error > 0.02:
        raise scope_error(CALC_ID, "no set of these gears comes within 2 %.", "Add gears or change the gear box ratio.")
    if error > 1e-9:
        ctx.warn("not_exact", "No set of these gears gives the exact pitch; see the error.")
    got = [teeth[k] for k in choice]
    real = got[0] / got[1] * (got[2] / got[3] if len(got) == 4 else 1.0) * v["screw_pitch"] * v["fixed_ratio"]
    out = {
        "ratio": ratio,
        "driver_1": got[0],
        "driven_1": got[1],
        "real_pitch": real,
        "pitch_error": 1e5 * (real / v["wanted_pitch"] - 1.0),
    }
    if len(got) == 4:
        out["driver_2"], out["driven_2"] = got[2], got[3]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Change gears for a thread on a lathe",
        version="1.0.0",
        summary="Best simple or compound set of change gears for a wanted thread pitch from the gears at hand and the pitch of the lead screw, with the pitch error.",
        keywords=(
            "change gears",
            "lathe",
            "lead screw",
            "gear train",
            "thread pitch",
            "挂轮",
            "交换齿轮",
            "丝杠",
            "车螺纹",
            "配换齿轮",
        ),
        inputs=(
            Param(
                "wanted_pitch",
                "Lead of the thread wanted.",
                unit="mm",
                symbol="P_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "screw_pitch",
                "Pitch of the lead screw.",
                unit="mm",
                symbol="P_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fixed_ratio",
                "Turns of the first gear per turn of the spindle, by the gear box.",
                symbol="i_0",
                required=False,
                default=1.0,
                default_reason="no gear box",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gears",
                "Gears at hand; list a gear twice if there are two of it.",
                kind="table",
                fields=(Param("teeth", "Number of teeth.", symbol="z_i", hard_min=1.0, whole=True, hard_max=400.0),),
                min_rows=2,
                max_rows=16,
            ),
        ),
        outputs=(
            Output("ratio", "Ratio wanted from the change gears.", "1", "i"),
            Output("driver_1", "First driving gear, on the spindle side.", "1", "z_1"),
            Output("driven_1", "First driven gear.", "1", "z_2"),
            Output("driver_2", "Second driving gear; left out for a simple train.", "1", "z_3"),
            Output("driven_2", "Second driven gear, on the lead screw.", "1", "z_4"),
            Output("real_pitch", "Pitch that these gears give.", "mm", "P_r"),
            Output("pitch_error", "Error over 100 mm of thread.", "um", "f_100"),
        ),
        formulas=(
            "i = P_w/(P_s·i_0)",
            "i ≈ z_1/z_2 or (z_1·z_3)/(z_2·z_4)",
            "P_r = P_s·i_0·(z_1·z_3)/(z_2·z_4)",
        ),
        assumptions=("The gears can be mounted in the order given; idler gears do not change the ratio.",),
        limitations=(
            "Whether the gears mesh without touching the next shaft depends on the quadrant of the lathe; swap the two driving gears if they do not fit.",
            "For an inch lead screw give 25.4 mm over its threads per inch.",
        ),
        sources=(GEAR_TRAIN,),
        related=(
            "mechanical/Y-2306",
            "mechanical/Y-2508",
            "mechanical/Y-2507",
        ),
        formula=_formula,
    )
)
