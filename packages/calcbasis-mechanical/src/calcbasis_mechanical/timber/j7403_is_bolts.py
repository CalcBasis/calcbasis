"""mechanical/J-7403 — bolted timber joint: strength and layout (IS 11096)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import is883, is11096, on_line, scope_error, sp33, whole_up

CALC_ID = "mechanical/J-7403"


# Table 1: thickness over diameter, per cent of the stress along and across the grain
_RATIOS = tuple(1.0 + 0.5 * k for k in range(19))
_ALONG = (100, 100, 100, 100, 100, 100, 96, 90, 80, 72, 65, 58, 52, 46, 40, 36, 34, 32, 30)
_ACROSS = (100, 96, 88, 80, 72, 66, 60, 56, 52, 49, 46, 43, 40, 39, 38, 36, 34, 33, 31)
_DIAMETERS = (6.0, 10.0, 12.0, 16.0, 20.0, 22.0, 25.0)  # Table 2
_BIG = (5.70, 3.60, 3.35, 3.15, 3.05, 3.00, 2.90)


def _formula(v, ctx):
    d, planes, angle = v["diameter"], v["shear_planes"], math.radians(v["angle"])
    if not 6.0 <= d <= 25.0:
        raise scope_error(CALC_ID, "Table 2 covers bolts of 6 to 25 mm.", "Take a bolt within these sizes.")
    main = v["main_thickness"]
    side = v["side_thickness"] if v["side_thickness"] is not None else main if planes != 2 else main / 2.0
    thickness = min(main, 2.0 * side) if planes == 2 else 2.0 * min(main, side)
    slender = thickness / d
    if slender > 10.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the bolt is too slender: Table 1 ends at 10 diameters.", "Take a thicker bolt.")
    along, across = on_line(slender, _RATIOS, _ALONG) / 100.0, on_line(slender, _RATIOS, _ACROSS) / 100.0
    big = on_line(d, _DIAMETERS, _BIG)
    share = (planes / 2.0) * (1.0 / 3.0 if v["location"] == "wet" else 1.0) * thickness * d / 1000.0
    straight = v["strength_along"] * along * share
    cross = min(v["strength_across"] * across * big * share, straight)
    each = straight * cross / (straight * math.sin(angle) ** 2 + cross * math.cos(angle) ** 2)
    needed = max(whole_up(v["force"] / each), 2)
    bolts = needed if v["bolts"] is None else v["bolts"]
    if bolts < 2:
        ctx.warn("too_few", "The code asks for at least 2 bolts in a node joint and 4 in a splice, 2 on each side.")
    if main < 40.0:
        ctx.warn("thin_main", "The code asks for main members of 40 mm in trusses with single chords.")
    if side < 20.0:
        ctx.warn("thin_side", "Side members should be at least 20 mm thick.")
    if v["force"] > bolts * each * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joint needs more or thicker bolts.")
    rows = max((bolts - 4) * d, 2.5 * d)
    if v["angle"] > 0.0:
        rows = on_line(slender, (2.0, 6.0), (2.5 * d, 5.0 * d))
    end = 4.0 if v["force_type"] == "compression" else 7.0 if v["wood"] == "soft" else 5.0
    return {
        "needed": needed,
        "utilization": v["force"] / (bolts * each),
        "load_per_bolt": each,
        "load_along": straight,
        "load_across": cross,
        "factor_along": along,
        "factor_across": across,
        "diameter_factor": big,
        "counted_thickness": thickness,
        "spacing_in_row": 4.0 * d,
        "row_spacing": rows,
        "end_distance": end * d,
        "edge_distance": 4.0 * d if v["angle"] > 0.0 else max(1.5 * d, rows / 2.0),
        "least_net_area": 0.8 * bolts * thickness * d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bolted timber joint: strength and layout (IS 11096)",
        version="1.0.0",
        summary="Permissible load of bolts in timber along, across and at an angle to the grain in single, double or multiple shear, with the smallest spacings.",
        keywords=(
            "bolt",
            "bolted joint",
            "timber bolt",
            "bearing",
            "single shear",
            "double shear",
            "bolt spacing",
            "螺栓连接",
            "螺栓承载力",
            "单剪",
            "双剪",
            "IS 11096",
            "timber",
            "India",
            "Indian standard",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param("force", "Force at the joint.", unit="kN", symbol="F", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "diameter",
                "Diameter of the bolts, 6 to 25 mm.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "main_thickness",
                "Thickness of the main member, in the middle.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_thickness",
                "Thickness of each side member of wood; the thinner one if they differ.",
                unit="mm",
                symbol="t_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_along",
                "Permissible compression along the grain with its factors, from mechanical/J-5201.",
                unit="MPa",
                symbol="f_cp",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_across",
                "Permissible compression across the grain with its factors.",
                unit="MPa",
                symbol="f_cn",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle",
                "Angle between the force and the grain.",
                unit="deg",
                symbol="θ",
                required=False,
                default=0.0,
                default_reason="force along the grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "shear_planes",
                "Shear planes: 2 for a member between two others.",
                symbol="n_s",
                required=False,
                default=2.0,
                default_reason="three members, double shear",
                hard_min=1.0,
                hard_max=10.0,
                whole=True,
            ),
            Param(
                "location",
                "dry, or wet: continually wet, a third of the load.",
                kind="choice",
                choices=("dry", "wet"),
                required=False,
                default="dry",
                default_reason="most covered structures",
            ),
            Param(
                "wood",
                "soft or hard wood, for the end distance in tension.",
                kind="choice",
                choices=("soft", "hard"),
                required=False,
                default="soft",
                default_reason="the longer end distance",
            ),
            Param(
                "force_type",
                "tension or compression in the member.",
                kind="choice",
                choices=("tension", "compression"),
                required=False,
                default="tension",
                default_reason="the longer end distance",
            ),
            Param(
                "bolts",
                "Bolts in the joint, to check. For a splice: on each side.",
                symbol="n",
                required=False,
                hard_min=1.0,
                hard_max=200.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("needed", "Bolts needed, on each side of a splice.", "1", "n_n"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("load_per_bolt", "Permissible load of one bolt.", "kN", "F_1"),
            Output("load_along", "The same for a force along the grain.", "kN", "P"),
            Output("load_across", "The same across the grain, at most the load along it.", "kN", "Q"),
            Output("factor_along", "Share of the stress along the grain, Table 1.", "1", "λ_1"),
            Output("factor_across", "Share of the stress across the grain, Table 1.", "1", "λ_2"),
            Output("diameter_factor", "Diameter factor across the grain, Table 2.", "1", "d_f"),
            Output("counted_thickness", "Thickness that counts.", "mm", "t_e"),
            Output("spacing_in_row", "Smallest spacing in a row.", "mm", "s_1"),
            Output("row_spacing", "Smallest spacing between rows.", "mm", "s_2"),
            Output("end_distance", "Smallest end distance.", "mm", "a_e"),
            Output(
                "edge_distance", "Smallest edge distance, to the loaded edge for a force across the grain.", "mm", "a_b"
            ),
            Output(
                "least_net_area",
                "Smallest net area of the main member behind the holes, for a force along the grain.",
                "mm**2",
                "A_n",
            ),
        ),
        formulas=(
            "P = f_cp·t_e·d·λ_1",
            "Q = f_cn·t_e·d·λ_2·d_f ≤ P",
            "F_1 = P·Q/(P·sin² θ + Q·cos² θ)",
            "double shear: t_e = t ≤ 2·t_s",
            "else: t_e = 2·min(t, t_s) and half the load in each plane",
            "s_1 = 4·d, A_n = 0.8·n·t_e·d",
        ),
        assumptions=(
            "Without a side thickness the side members are taken as thick enough: half the main member in double shear, else as thick as it.",
            "Values between the lines of both tables run on straight lines.",
            "Any angle to the grain takes the spacings for a force across the grain; the code calls this a guide.",
            "The bolts are of mild steel, as in the tests behind the code.",
        ),
        limitations=(
            "A code of permissible stresses: forces are working values, without load factors.",
            "The load across the grain is held at the load along the grain, by 4.4.4.1. The example of SP 33 leaves this limit out.",
            "Below 2 diameters the row spacing stays at 2.5 diameters, and above 6 diameters at 5.",
        ),
        sources=(
            is11096("4.4, Tables 1 and 2, Appendix A", "Strength of bolted joints and their spacings."),
            sp33("Tables 28 and 29, Appendix K, examples 7 and 8", "Worked examples."),
            is883("6", "Permissible stresses."),
        ),
        related=(
            "mechanical/J-7401",
            "mechanical/J-5201",
            "mechanical/J-5303",
            "mechanical/J-7101",
            "mechanical/J-7502",
        ),
        formula=_formula,
    )
)
