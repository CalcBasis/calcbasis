"""mechanical/R-8106 — Bearing length of a precast beam or floor (EN 1992-1-1)."""

from __future__ import annotations

import math
from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-8106"
# rows: stress up to 0.15, up to 0.4 and above 0.4 of f_cd; Tables 10.2 and 10.3, mm
LEAST = {"line": (25.0, 30.0, 40.0), "ribbed": (55.0, 70.0, 80.0), "concentrated": (90.0, 110.0, 140.0)}
LOST = {  # line support, concentrated support; None: use a padstone
    "steel": ((0.0, 0.0, 10.0), (5.0, 10.0, 15.0)),
    "precast_concrete": ((5.0, 10.0, 15.0), (10.0, 15.0, 25.0)),
    "cast_concrete": ((5.0, 10.0, 15.0), (10.0, 15.0, 25.0)),
    "weak_concrete": ((10.0, 15.0, 25.0), (20.0, 25.0, 35.0)),
    "brickwork": ((10.0, 15.0, None), (20.0, 25.0, None)),
}


def _formula(v, ctx):
    f = v["concrete_strength"]
    check_range("en1992", f, 500.0, CALC_ID)
    kind = v["support_kind"]
    row = 0 if kind == "line" else 1
    fcd = v["long_term_factor"] * f / 1.5
    if v["joint"] == "dry":
        strength = 0.4 * fcd
    elif v["bedding_strength"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a bedded joint needs bedding_strength.",
            hint="Design strength of the mortar, concrete or pad.",
        )
    else:
        strength = min(v["bedding_strength"], 0.85 * fcd)
    width = v["bearing_width"] if v["even_pressure"] == "yes" else min(v["bearing_width"], 600.0)
    force = v["reaction"] * 1000.0
    cover, bend = v["end_cover"], v["bend_radius"]
    beyond = {
        "continuous_bars": (0.0, 0.0),
        "straight_or_loops": (5.0, max(15.0, cover)),
        "exposed_bars": (5.0, 15.0),
        "vertical_loops": (15.0, cover + bend),
    }[v["end_bars"]][row]

    def step(net):
        """Row of the stress in Tables 10.2 and 10.3 for a net length"""
        use = force / (width * net * fcd)
        return 0 if use <= 0.15 * (1.0 + 1e-9) else 1 if use <= 0.4 * (1.0 + 1e-9) else 2

    least, lost = LEAST[kind], LOST[v["support"]][row]
    choices = [force / (width * strength), force / (width * 0.15 * fcd), force / (width * 0.4 * fcd), *least]
    fits = []
    for net in choices:
        k = step(net)
        if force / (width * net) <= strength * (1.0 + 1e-9) and net >= least[k] * (1.0 - 1e-9) and lost[k] is not None:
            fits.append((net + lost[k], net, lost[k]))
    _, net, edge = min(fits)
    span = v["span"] * 1000.0
    gap = (
        min(max(span / 1200.0, 10.0), 30.0)
        if v["support"] in ("steel", "precast_concrete")
        else min(max(span / 1200.0 + 5.0, 15.0), 40.0)
    )
    size = v["member_length"] * 1000.0 / 2500.0
    alone = 20.0 if v["isolated"] == "yes" else 0.0
    total = net + alone + edge + beyond + math.hypot(gap, size)
    result = {
        "seat_length": total,
        "net_length": net,
        "edge_loss": edge,
        "end_loss": beyond,
        "gap_allowance": gap,
        "length_allowance": size,
        "bearing_stress": force / (width * net),
        "bearing_strength": strength,
    }
    if v["pad_thickness"] is not None:
        fyd = v["yield_strength"] / 1.15
        result["bars_across"] = 0.25 * v["pad_thickness"] / width * force / fyd
        result["bars_along"] = 0.25 * v["pad_thickness"] / net * force / fyd
    if v["seat"] is not None:
        result["utilization"] = 100.0 * total / v["seat"]
        if total > v["seat"] * (1.0 + 1e-9):
            ctx.warn("short_seat", "The seat is too short.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bearing length of a precast beam or floor (EN 1992-1-1)",
        version="1.0.0",
        summary="Least length of the seat for a precast beam, rib or floor unit with its allowances for tolerances, and the bars beside a soft pad, to EN 1992-1-1, 10.9.4.3 and 10.9.5.",
        keywords=(
            "precast",
            "bearing length",
            "seat",
            "support length",
            "corbel",
            "ledge",
            "padding",
            "dry joint",
            "tolerance",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "预制梁",
            "搁置长度",
            "支座长度",
            "垫块",
        ),
        inputs=(
            positive("reaction", "Design reaction on this bearing.", "kN", "F_Ed"),
            positive("bearing_width", "Width of the bearing, at right angles to the span.", "mm", "b_1"),
            Param(
                "support_kind",
                "line: floors and roofs on a wall or ledge. ribbed: ribbed floors and purlins. concentrated: beams.",
                kind="choice",
                choices=("line", "ribbed", "concentrated"),
            ),
            Param(
                "support",
                "What the member sits on. precast_concrete and cast_concrete are reinforced, C30/37 or better. weak_concrete is plain or below C30/37.",
                kind="choice",
                choices=("steel", "precast_concrete", "cast_concrete", "weak_concrete", "brickwork"),
            ),
            replace(
                CYLINDER,
                description="Characteristic cylinder strength of the weaker concrete, of the member or of the support.",
            ),
            ALPHA_CC,
            Param(
                "joint",
                "dry: concrete on concrete. bedded: with mortar, concrete or a pad between.",
                kind="choice",
                choices=("dry", "bedded"),
            ),
            positive("bedding_strength", "Design strength of the mortar or pad.", "MPa", "f_bed", False),
            Param(
                "even_pressure",
                "yes: mortar, neoprene or a similar pad spreads the pressure evenly. no: at most 600 mm of the width counts.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the stricter case",
            ),
            positive("span", "Clear distance between the faces of the supports.", "m", "l"),
            positive("member_length", "Length of the precast member.", "m", "l_n"),
            Param(
                "end_bars",
                "How the bars end in the member over the support.",
                kind="choice",
                choices=("continuous_bars", "straight_or_loops", "exposed_bars", "vertical_loops"),
                default="straight_or_loops",
                default_reason="the usual end",
            ),
            Param(
                "end_cover",
                "Cover of the bars at the end of the member.",
                unit="mm",
                symbol="c",
                default=25.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_radius",
                "Inner radius of the bend of vertical loops.",
                unit="mm",
                symbol="r",
                default=40.0,
                default_reason="four diameters of 10 mm bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "isolated",
                "yes: the load cannot move to other members when this one fails.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="floor units that are tied to each other",
            ),
            positive("pad_thickness", "Thickness of a soft pad, for the bars beside it.", "mm", "t", False),
            Param(
                "yield_strength",
                "Characteristic yield strength of these bars.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            positive("seat", "Length of the seat on the drawing, for a check.", "mm", "a_p", False),
        ),
        outputs=(
            Output("seat_length", "Least nominal length of the seat.", "mm", "a"),
            Output("net_length", "Net bearing length.", "mm", "a_1"),
            Output("edge_loss", "Length that does not count at the edge of the support.", "mm", "a_2"),
            Output("end_loss", "Length that does not count at the end of the member.", "mm", "a_3"),
            Output("gap_allowance", "Allowance for the distance between the supports.", "mm", "Δ a_2"),
            Output("length_allowance", "Allowance for the length of the member.", "mm", "Δ a_3"),
            Output("bearing_stress", "Stress on the net bearing.", "MPa", "σ_Ed"),
            Output("bearing_strength", "Bearing strength.", "MPa", "f_Rd"),
            Output("bars_across", "Bars in each surface beside the pad, along the width.", "mm**2", "A_sb"),
            Output("bars_along", "The same along the net length.", "mm**2", "A_sa"),
            Output("utilization", "Length that is needed over the length on the drawing.", "percent", "η"),
        ),
        formulas=(
            "dry: f_Rd = 0.4·f_cd; bedded: f_Rd = min(f_bed, 0.85·f_cd); f_cd = α_cc·f_ck/1.5",
            "a_1 = max[F_Ed/(b_1·f_Rd), least value of Table 10.2], b_1 ≤ 600 mm without a pad",
            "a_2 from Table 10.3, a_3 from Table 10.4",
            "steel, precast: Δa_2 = l/1200, from 10 to 30 mm; others: Δa_2 = l/1200 + 5 mm, from 15 to 40 mm",
            "Δa_3 = l_n/2500",
            "a = a_1 + a_2 + a_3 + √(Δa_2² + Δa_3²), and 20 mm more for an isolated member",
            "A_sb = 0.25·(t/b_1)·F_Ed/f_yd, A_sa = 0.25·(t/a_1)·F_Ed/f_yd",
        ),
        assumptions=(
            "The tables ask for less length when the stress is low. The page takes the net length that gives the shortest seat.",
            "The bearing lies flat and the reaction acts in its middle.",
        ),
        limitations=(
            SCOPE_EN,
            "A joint that lets the member move needs more length for this movement.",
            "The bars in the member and in the support must be anchored within the net length. Check this on the drawing.",
            "The support itself, for example a corbel, needs its own check, see R-6202.",
            "A steel dowel or angle at the bearing holds the member in place. It is not part of this page.",
        ),
        sources=(
            en1992("10.9.5.2, Expression (10.6), Tables 10.2 to 10.5", "Length of the seat."),
            en1992("10.9.4.3, Expression (10.5)", "Bars beside a soft pad."),
            en1992("10.9.5.3", "Isolated members."),
        ),
        related=(
            "mechanical/R-6202",
            "mechanical/R-8302",
            "mechanical/R-8001",
        ),
        formula=_formula,
    )
)
