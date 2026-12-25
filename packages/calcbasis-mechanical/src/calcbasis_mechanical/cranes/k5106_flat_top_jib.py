"""mechanical/K-5106 — jib of a flat-top tower crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-5106"


def _formula(v, ctx):
    rows = v["sections"]
    total = sum(r["length"] for r in rows)
    place = v["trolley_place"]
    if place > total:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the trolley is beyond the end of the jib.",
            hint="Measure its place from the jib root.",
        )
    load = v["load_factor"] * v["load_mass"] * GRAVITY
    ends = [0.0]
    for r in rows:
        ends.append(ends[-1] + r["length"])

    def own(x):
        moment = 0.0
        for r, start, end in zip(rows, ends, ends[1:], strict=False):
            if end > x:
                begin = max(start, x)
                moment += r["line_mass"] * GRAVITY * (end - begin) * ((begin + end) / 2.0 - x)
        return moment

    def lifted(x):
        return load * max(0.0, place - x)

    def drop(moment, at):
        sink = 0.0
        for r, start, end in zip(rows, ends, ends[1:], strict=False):
            top, low = r["upper_area"], r["lower_area"]
            stiff = v["elastic_modulus"] * top * low / (top + low) * r["depth"] ** 2 * 100.0  # kN·m²
            cuts = sorted({start, min(max(place, start), end), min(max(at, start), end), end})
            for a, b in zip(cuts, cuts[1:], strict=False):
                mid = (a + b) / 2.0
                parts = moment(a) * max(0.0, at - a) + 4.0 * moment(mid) * max(0.0, at - mid)
                sink += (b - a) / 6.0 * (parts + moment(b) * max(0.0, at - b)) / stiff
        return sink * 1000.0

    worst = {}
    for number, (r, start) in enumerate(zip(rows, ends, strict=False), 1):
        chord = (own(start) + lifted(start)) / r["depth"]
        stress = chord * 10.0 / min(r["upper_area"], r["lower_area"])
        if not worst or stress > worst["largest_stress"]:
            worst = {
                "governing_section": number,
                "chord_force": chord,
                "upper_stress": chord * 10.0 / r["upper_area"],
                "lower_stress": chord * 10.0 / r["lower_area"],
                "largest_stress": stress,
            }
    weight = sum(r["line_mass"] * r["length"] for r in rows) * GRAVITY
    return {
        "jib_length": total,
        "root_moment": own(0.0) + lifted(0.0),
        "own_moment": own(0.0),
        "root_shear": weight + load,
        **worst,
        "load_drop": drop(lifted, place),
        "end_drop": drop(lifted, total),
        "own_drop": drop(own, total),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Jib of a flat-top tower crane: chords and deflection",
        version="1.0.0",
        summary="Moment, chord forces and stresses of a lattice jib that sticks out without tie bars, section by section, and how far it sinks from the load and its own weight.",
        keywords=(
            "flat top tower crane jib chord force",
            "topless tower crane jib deflection",
            "cantilever lattice jib sections",
            "平头塔机 起重臂 弦杆",
            "平头塔吊 臂架 挠度",
            "悬臂桁架 起重臂 内力",
        ),
        inputs=(
            Param(
                "sections",
                "Jib sections in order from the root.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    positive("length", "Length.", "m", "l_i"),
                    positive("line_mass", "Mass per metre.", "t/m", "w_i"),
                    positive("depth", "Distance between the axes of upper and lower chords.", "m", "h_i"),
                    positive("upper_area", "Area of all upper chords.", "cm**2", "A_o"),
                    positive("lower_area", "Area of all lower chords.", "cm**2", "A_u"),
                ),
            ),
            positive("load_mass", "Mass of load, trolley and hook block.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("trolley_place", "Trolley from the jib root.", "m", "x_Q"),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E"),
        ),
        outputs=(
            Output("jib_length", "Length of the jib.", "m", "L"),
            Output("root_moment", "Moment at the jib root.", "kN*m", "M_0"),
            Output("own_moment", "Part of it from the own weight.", "kN*m", "M_g"),
            Output("root_shear", "Shear force at the root.", "kN", "V_0"),
            Output("governing_section", "Number of the section with the largest chord stress.", "1", "i"),
            Output("chord_force", "Chord force at its inner end, tension above and compression below.", "kN", "N"),
            Output("upper_stress", "Tension in its upper chords.", "MPa", "σ_o"),
            Output("lower_stress", "Compression in its lower chords.", "MPa", "σ_u"),
            Output("largest_stress", "Larger of both.", "MPa", "σ"),
            Output("load_drop", "The jib sinks at the trolley from the load.", "mm", "f_Q"),
            Output("end_drop", "Its end sinks from the load.", "mm", "f_1"),
            Output("own_drop", "Its end sinks from the own weight.", "mm", "f_g"),
        ),
        formulas=(
            "M(x) = M_w(x) + φ·m_Q·g·(x_Q − x), M_w(x) = g·∫ w·(s − x) ds from x to L",
            "N_i = M(x_i)/h_i, σ_o = N_i/A_o, σ_u = N_i/A_u, x_i: inner end of section i",
            "I_i = A_o·A_u/(A_o + A_u)·h_i²",
            "f(z) = ∫ M(x)·(z − x)/(E·I) dx from 0 to z",
            "V_0 = g·(Σ w_i·l_i + φ·m_Q)",
        ),
        assumptions=(
            "The jib is fixed at its root, and the chords of each section stay the same over its length.",
            "The diagonals are taken as stiff.",
        ),
        limitations=(
            "Bending of the mast, stretch of the diagonals and play in the joints let the jib sink further.",
            "The trolley also bends the lower chord between its joints. Side forces from wind and slewing load both lower chords.",
            "The lower chords are pressed. Check their buckling between the joints.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5101", "mechanical/K-5103", "mechanical/K-5104", "mechanical/K-5108"),
        formula=_formula,
    )
)
