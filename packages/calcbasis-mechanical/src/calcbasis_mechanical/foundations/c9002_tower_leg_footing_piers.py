"""mechanical/C-9002 — Piers and tie beam of tower leg footings (GB 50135)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50135, not_negative, positive, statics, zero

CALC_ID = "mechanical/C-9002"
SCOPE = "Follows GB 50135-2019. The loads come from the analysis of the tower."


def _formula(v, ctx):
    height, lean = v["pier_height"], v["pier_slope"]
    # a leaning pier is an upright one whose horizontal load has the share of the axial load taken off
    side = (v["horizontal_1"] + v["load_1"] * lean, v["horizontal_2"] - v["load_2"] * lean)
    result = {"line_load_1": side[0], "line_load_2": side[1]}
    if v["tie_beam"] == "no":
        moments = [h * height for h in side]
    else:
        sizes = [v[n] for n in ("pier_side", "pier_width", "beam_height", "beam_width", "span")]
        if any(s is None for s in sizes):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the tie beam needs pier_side, pier_width, beam_height, beam_width and span.",
                hint="Sections of pier and beam, and the distance between the piers.",
            )
        deep, wide, beam_h, beam_b, span = sizes
        deep, wide, beam_h, beam_b = (x / 1000.0 for x in (deep, wide, beam_h, beam_b))
        above = v["beam_depth"]
        column = height - above
        if column <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the beam lies below the foot of the pier.",
                hint="beam_depth counts from the top of the pier.",
            )
        pier, beam, area = wide * deep**3 / 12.0, beam_b * beam_h**3 / 12.0, beam_b * beam_h
        fixed = v["beam_load"] * span**2 / 12.0
        a11, a12, a22 = 12.0 * pier / column**3, -6.0 * pier / column**2, 4.0 * pier / column

        def solve(push, turn, tie, bend):
            p, q = a11 + tie, a22 + bend
            det = p * q - a12**2
            move, spin = (push * q - turn * a12) / det, (turn * p - push * a12) / det
            return move, spin, a11 * move + a12 * spin, a12 * move + a22 * spin

        even = (side[0] - side[1]) / 2.0  # the piers move apart or together
        odd = (side[0] + side[1]) / 2.0  # both move the same way
        es = solve(even, even * above + fixed, 2.0 * area / span, 2.0 * beam / span)
        os = solve(odd, odd * above, 0.0, 6.0 * beam / span)
        shears = (es[2] + os[2], os[2] - es[2])
        heads = (es[3] + os[3], os[3] - es[3])
        moments = [s * column + m for s, m in zip(shears, heads, strict=True)]
        result["beam_force"] = -2.0 * area / span * es[0]
        left = 2.0 * beam / span * es[1] + 6.0 * beam / span * os[1] - fixed
        right = -2.0 * beam / span * es[1] + 6.0 * beam / span * os[1] + fixed
        result["beam_end_1"], result["beam_end_2"] = left, -right
        result["beam_middle"] = v["beam_load"] * span**2 / 8.0 + (left - right) / 2.0
        result["foot_shear_1"] = shears[0] - v["load_1"] * lean
        result["foot_shear_2"] = shears[1] + v["load_2"] * lean
    result["foot_moment_1"], result["foot_moment_2"] = moments
    result["free_moment_1"], result["free_moment_2"] = side[0] * height, side[1] * height
    result["foot_load_1"] = v["load_1"] + v["pier_weight"]
    result["foot_load_2"] = v["load_2"] + v["pier_weight"]
    if min(v["load_1"], v["load_2"]) < 0.0:
        ctx.warn(
            "uplift",
            "A leg pulls its footing up. The footing then also needs steel in its top, and a check against uplift (C-2409).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Piers and tie beam of tower leg footings (GB 50135)",
        version="1.0.0",
        summary="Moments at the foot of the two piers of one side of a lattice tower, with or without a tie beam between them, and the forces of the beam, to GB 50135-2019, 7.3.1 and 7.3.2.",
        keywords=(
            "铁塔基础连梁",
            "铁塔四个基础之间的连梁",
            "beam between tower footings",
            "lattice tower",
            "tower leg",
            "pier",
            "pedestal",
            "tie beam",
            "ground beam",
            "inclined pier",
            "single footing",
            "构架式塔",
            "塔腿基础",
            "柱墩",
            "连系梁",
            "斜立式基础",
            "短柱弯矩",
            "独立基础",
            "GB 50135",
        ),
        inputs=(
            positive("pier_height", "Height of the pier from the top of the footing slab to the load.", "m", "h"),
            Param("load_1", "Design load of leg 1, down positive, uplift negative.", unit="kN", symbol="N_1"),
            Param(
                "horizontal_1", "Design horizontal load on pier 1, positive towards pier 2.", unit="kN", symbol="H_1"
            ),
            Param("load_2", "Design load of leg 2, down positive, uplift negative.", unit="kN", symbol="N_2"),
            Param(
                "horizontal_2",
                "Design horizontal load on pier 2, positive in the direction from pier 1 to pier 2.",
                unit="kN",
                symbol="H_2",
            ),
            Param(
                "pier_slope",
                "Lean of both piers towards each other, horizontal over vertical. An inclined pier follows the leg.",
                unit="1",
                symbol="s",
                default=0.0,
                default_reason="upright piers",
                hard_min=0.0,
                hard_max=1.0,
            ),
            zero("pier_weight", "Design weight of one pier.", "kN", "G_p", "left out"),
            Param(
                "tie_beam",
                "Is there a tie beam between the piers?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the larger moments at the feet of the piers",
            ),
            not_negative(
                "beam_depth",
                "Depth of the axis of the beam below the top of the pier.",
                "m",
                "t",
                default=0.3,
                default_reason="about 300 mm, as the standard says",
            ),
            positive("span", "Distance between the axes of the piers.", "m", "l", False),
            positive("pier_side", "Side of the pier in the plane of the two piers.", "mm", "a_p", False),
            positive("pier_width", "Side of the pier across that plane.", "mm", "b_p", False),
            positive("beam_height", "Height of the beam.", "mm", "h_b", False),
            positive("beam_width", "Width of the beam.", "mm", "b_b", False),
            zero(
                "beam_load",
                "Design load on the beam, at least its own weight.",
                "kN/m",
                "g",
                "left out; enter the weight of the beam, the standard asks for it",
            ),
        ),
        outputs=(
            Output(
                "foot_moment_1",
                "Moment at the foot of pier 1, positive when it presses the side towards pier 2.",
                "kN*m",
                "M_1",
            ),
            Output("foot_moment_2", "Moment at the foot of pier 2, positive in the same direction.", "kN*m", "M_2"),
            Output("free_moment_1", "Moment at the foot of pier 1 without a beam.", "kN*m", "M_01"),
            Output("free_moment_2", "Moment at the foot of pier 2 without a beam.", "kN*m", "M_02"),
            Output("line_load_1", "Horizontal load on pier 1 less the part that the lean carries.", "kN", "H_e1"),
            Output("line_load_2", "The same for pier 2.", "kN", "H_e2"),
            Output("foot_load_1", "Load at the foot of pier 1.", "kN", "N_f1"),
            Output("foot_load_2", "Load at the foot of pier 2.", "kN", "N_f2"),
            Output("beam_force", "Force in the beam, tension positive.", "kN", "N_b"),
            Output("beam_end_1", "Moment of the beam at pier 1, positive when the bottom is pulled.", "kN*m", "M_b1"),
            Output("beam_end_2", "Moment of the beam at pier 2, positive when the bottom is pulled.", "kN*m", "M_b2"),
            Output(
                "beam_middle", "Moment in the middle of the beam, positive when the bottom is pulled.", "kN*m", "M_bm"
            ),
            Output("foot_shear_1", "Horizontal force at the foot of pier 1.", "kN", "V_1"),
            Output("foot_shear_2", "Horizontal force at the foot of pier 2.", "kN", "V_2"),
        ),
        formulas=(
            "H_e1 = H_1 + N_1·s, H_e2 = H_2 − N_2·s",
            "M_01 = H_e1·h, M_02 = H_e2·h, M_i = M_0i without a beam",
            "H_s = (H_e1 − H_e2)/2, H_a = (H_e1 + H_e2)/2",
            "H_s = (12·I_p/c³ + 2·A_b/l)·u − (6·I_p/c²)·θ, c = h − t",
            "H_s·t + g·l²/12 = −(6·I_p/c²)·u + (4·I_p/c + 2·I_b/l)·θ",
            "H_a = (12·I_p/c³)·u − (6·I_p/c²)·θ, H_a·t = −(6·I_p/c²)·u + (4·I_p/c + 6·I_b/l)·θ",
            "M_1 and M_2: sum and difference of both parts, M = V·c + M_t with V and M_t at the axis of the beam",
        ),
        assumptions=(
            "The footings hold the feet of the piers fixed. The soil around the piers does not count (7.3.2).",
            "Pier and beam have the same concrete and full sections. The piers do not get shorter, and the footings do not settle.",
        ),
        limitations=(
            SCOPE,
            "With a beam, a leaning pier is treated as an upright one with the reduced horizontal load.",
            "Treat both sides of the tower and add the axial loads of the piers. Each pier bends in two directions.",
            "A beam in tension cracks and gets softer; the piers then take more. Compare with the result without a beam.",
            "Design piers and beam for axial load with bending (C-4501), and the footing for pressure and for uplift.",
            "A tower without a bar between its legs at the foot needs these beams, or piers that lean like the legs (7.3.1).",
        ),
        sources=(
            gb50135("7.3.1 and 7.3.2", "Inclined piers and tie beams."),
            statics,
        ),
        related=(
            "mechanical/C-4501",
            "mechanical/C-2001",
            "mechanical/C-2409",
        ),
        formula=_formula,
    )
)
