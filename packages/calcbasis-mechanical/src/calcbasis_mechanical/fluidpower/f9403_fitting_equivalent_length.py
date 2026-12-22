"""mechanical/F-9403 — fittings of a compressed air line as pipe length."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

ETB_FITTINGS = Source(
    title="Compressed air pipes: fittings and pressure loss",
    publisher="The Engineering ToolBox",
    license_status="method_cited",
    url="https://engineeringtoolbox.com/compressed-air-pressure-drop-fittings-d_1279.html",
    note="Read for the equivalent lengths at 25, 50, 80 and 100 mm. Divided by the bore they are nearly the same for all "
    "sizes: 10 to 12 for a bend, 20 to 24 for an elbow, 16 to 17 for the run and 54 to 58 for the side outlet of a tee.",
)
BORES = {"bends": 12.0, "elbows": 22.0, "tees_run": 16.0, "tees_side": 56.0}
"""Equivalent length over bore, middle values of the source."""

CALC_ID = "mechanical/F-9403"


def _formula(v, ctx):
    bore = v["bore"] / 1000.0
    parts = {name: v[name] * ratio * bore for name, ratio in BORES.items()}
    extra = sum(parts.values()) + v["other_ratio"] * bore + v["other_length"]
    total = v["pipe_length"] + extra
    out = {
        "fitting_length": extra,
        "total_length": total,
        "length_factor": total / v["pipe_length"],
        "tee_length": parts["tees_run"] + parts["tees_side"],
        "bend_length": parts["bends"] + parts["elbows"],
    }
    if v["drop_per_length"] is not None:
        out["pressure_drop"] = v["drop_per_length"] * total
        if v["allowed_drop"] is not None:
            out["use_of_drop"] = out["pressure_drop"] / v["allowed_drop"]
            if out["use_of_drop"] > 1.0 + 1e-9:
                ctx.warn(
                    "drop_too_high", "The line loses more pressure than allowed: take a larger pipe or fewer fittings."
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bends, elbows and tees in compressed air: length of straight pipe to add",
        version="1.0.0",
        summary=(
            "Turns the bends, elbows and tees of a compressed air line into a length of straight pipe, and adds "
            "it to the pipe for the pressure drop."
        ),
        keywords=(
            "equivalent length fittings compressed air",
            "compressed air tee run and branch",
            "air pipe effective length",
            "compressed air bends in metres",
            "fittings of a ring main",
            "压缩空气管道 当量长度",
            "压缩空气 三通 支管",
            "气管 管件 折算长度",
            "空压管路 弯头 损失",
            "压缩空气 管件",
        ),
        inputs=(
            positive("bore", "Inside diameter of the pipe.", "mm", "d"),
            positive("pipe_length", "Length of straight pipe.", "m", "L"),
            Param(
                "bends",
                "Long 90° bends.",
                symbol="n_1",
                required=False,
                default=0,
                default_reason="none",
                whole=True,
                hard_min=0,
            ),
            Param(
                "elbows",
                "Sharp 90° elbows.",
                symbol="n_2",
                required=False,
                default=0,
                default_reason="none",
                whole=True,
                hard_min=0,
            ),
            Param(
                "tees_run",
                "Tees the air passes straight on.",
                symbol="n_3",
                required=False,
                default=0,
                default_reason="none",
                whole=True,
                hard_min=0,
            ),
            Param(
                "tees_side",
                "Tees in which the air turns into or out of the branch.",
                symbol="n_4",
                required=False,
                default=0,
                default_reason="none",
                whole=True,
                hard_min=0,
            ),
            Param(
                "other_ratio",
                "Other parts: sum of their equivalent lengths over the bore.",
                symbol="k_x",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "other_length",
                "Other parts: sum of their equivalent lengths, for example of a dryer or valve.",
                unit="m",
                symbol="L_x",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            positive("drop_per_length", "Pressure drop of one metre of straight pipe.", "bar/m", "p_L", required=False),
            positive("allowed_drop", "Drop you accept for the line.", "bar", "Δp_a", required=False),
        ),
        outputs=(
            Output("total_length", "Length to use for the pressure drop.", "m", "L_t"),
            Output("fitting_length", "Equivalent length of all fittings.", "m", "L_f"),
            Output("bend_length", "Part of bends and elbows.", "m", "L_b"),
            Output("tee_length", "Part of the tees.", "m", "L_3"),
            Output("length_factor", "Total length over the straight pipe.", "1", "k"),
            Output("pressure_drop", "Pressure drop of the line.", "bar", "Δp"),
            Output("use_of_drop", "Drop over the accepted one.", "1", "x"),
        ),
        formulas=(
            "L_b = (12·n_1 + 22·n_2)·d",
            "L_3 = (16·n_3 + 56·n_4)·d",
            "L_f = L_b + L_3 + k_x·d + L_x",
            "L_t = L + L_f, k = L_t/L",
            "Δp = p_L·L_t, x = Δp/Δp_a",
        ),
        assumptions=(("All parts have the bore of the pipe, and the flow is turbulent."),),
        limitations=(
            ("The ratios are middle values; the source varies by up to about 15 % around them with the size."),
            (
                "Filters, dryers and quick couplings often lose more than all bends together: add them with their "
                "own drop."
            ),
        ),
        sources=(ETB_FITTINGS,),
        related=(
            "mechanical/P-411",
            "mechanical/F-9406",
            "mechanical/P-309",
        ),
        formula=_formula,
    )
)
