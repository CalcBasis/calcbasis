"""mechanical/A-6413 — weld groups with eccentric load (EN 1999-1-1)."""

from __future__ import annotations

from math import hypot, sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EN_NOTE, EPS, GAMMA_W, en1999, outside, passes, positive

CALC_ID = "mechanical/A-6413"


def _formula(v, ctx):
    lines, area, first_x, first_y = [], 0.0, 0.0, 0.0
    for row in v["welds"]:
        x1, y1, x2, y2, throat = row["x1"], row["y1"], row["x2"], row["y2"], row["throat"]
        length = hypot(x2 - x1, y2 - y1)
        if length < 8.0 * throat * (1.0 - EPS):
            raise outside(CALC_ID, "a weld shorter than 8 throats does not count in the code.", "Use longer welds.")
        lines.append((x1, y1, x2, y2, throat, length))
        area += throat * length
        first_x += throat * length * (x1 + x2) / 2.0
        first_y += throat * length * (y1 + y2) / 2.0
    cx, cy = first_x / area, first_y / area
    polar = sum(
        a * n * (n**2 / 12.0 + ((x1 + x2) / 2.0 - cx) ** 2 + ((y1 + y2) / 2.0 - cy) ** 2)
        for x1, y1, x2, y2, a, n in lines
    )
    fx, fy = v["force_x"] * 1.0e3, v["force_y"] * 1.0e3
    turn = v["moment"] * 1.0e6 + fy * (v["load_x"] - cx) - fx * (v["load_y"] - cy)
    worst = (-1.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    for x1, y1, x2, y2, _, n in lines:
        ux, uy = (x2 - x1) / n, (y2 - y1) / n
        for x, y in ((x1, y1), (x2, y2)):
            sx, sy = fx / area - turn * (y - cy) / polar, fy / area + turn * (x - cx) / polar
            along, across = abs(sx * ux + sy * uy), abs(sy * ux - sx * uy)
            combined = sqrt(2.0 * across**2 + 3.0 * along**2)
            if combined > worst[0]:
                worst = (combined, along, across, x, y, hypot(sx, sy))
    combined, along, across, x, y, _ = worst
    strength = v["weld_strength"] / v["gamma_mw"]
    use = combined / strength
    out = {
        "combined_stress": combined,
        "stress_along": along,
        "stress_across": across,
        "point_x": x,
        "point_y": y,
        "centroid_x": cx,
        "centroid_y": cy,
        "torque": turn / 1.0e6,
        "polar_moment": polar,
        "scale_for_throats": use,
    }
    uses = [use]
    if v["haz_strength"] is not None:
        # largest shear on the plate face, which is sqrt(2) throats wide
        resultant = max(
            hypot(fx / area - turn * (y - cy) / polar, fy / area + turn * (x - cx) / polar)
            for x1, y1, x2, y2, _, _ in lines
            for x, y in ((x1, y1), (x2, y2))
        )
        out["fusion_stress"] = resultant * sqrt(1.5)
        uses.append(out["fusion_stress"] * v["gamma_mw"] / v["haz_strength"])
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The weld group")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium fillet weld group with eccentric load in its plane (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Largest stress in a group of aluminium fillet welds that carries a force and a moment in its "
            "plane, by the elastic method, checked by Eurocode 9."
        ),
        keywords=(
            "eccentric weld group aluminium",
            "fillet weld group torsion elastic method aluminum bracket",
            "in-plane moment on welds Eurocode 9",
            "铝合金 焊缝群 偏心受力",
            "铝合金 角焊缝 牛腿 扭矩",
        ),
        inputs=(
            Param(
                "welds",
                "Straight welds of the group.",
                kind="table",
                symbol="i",
                max_rows=20,
                fields=(
                    Param("x1", "Start, horizontal.", unit="mm", symbol="x_1"),
                    Param("y1", "Start, vertical.", unit="mm", symbol="y_1"),
                    Param("x2", "End, horizontal.", unit="mm", symbol="x_2"),
                    Param("y2", "End, vertical.", unit="mm", symbol="y_2"),
                    positive("throat", "Throat.", "mm", "a"),
                ),
            ),
            Param(
                "force_x",
                "Design force to the right.",
                unit="kN",
                symbol="F_x",
                default=0.0,
                default_reason="No force in this direction.",
            ),
            Param(
                "force_y",
                "Design force upwards.",
                unit="kN",
                symbol="F_y",
                default=0.0,
                default_reason="No force in this direction.",
            ),
            Param(
                "load_x",
                "Horizontal position of the force.",
                unit="mm",
                symbol="x_F",
                default=0.0,
                default_reason="Origin of the coordinates.",
            ),
            Param(
                "load_y",
                "Vertical position of the force.",
                unit="mm",
                symbol="y_F",
                default=0.0,
                default_reason="Origin of the coordinates.",
            ),
            Param(
                "moment",
                "Extra design moment in the plane, counter-clockwise.",
                unit="kN*m",
                symbol="M",
                default=0.0,
                default_reason="Only the force acts.",
            ),
            positive(
                "weld_strength",
                "Strength of the weld metal, table 8.8 of the code or from the wire maker.",
                "MPa",
                "f_w",
            ),
            positive(
                "haz_strength", "Tensile strength in the soft zone beside the weld.", "MPa", "f_u,haz", required=False
            ),
            GAMMA_W,
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("combined_stress", "Largest combined stress on a throat.", "MPa", "σ_c"),
            Output("stress_along", "Stress along the weld at that point.", "MPa", "s_l"),
            Output("stress_across", "Stress across the weld at that point.", "MPa", "s_t"),
            Output("point_x", "Horizontal position of that point.", "mm", "x_m"),
            Output("point_y", "Vertical position of that point.", "mm", "y_m"),
            Output("torque", "Moment about the centroid of the welds.", "kN*m", "T"),
            Output("centroid_x", "Centroid of the welds, horizontal.", "mm", "x_c"),
            Output("centroid_y", "Centroid of the welds, vertical.", "mm", "y_c"),
            Output("polar_moment", "Polar second moment of the throat areas.", "mm**4", "I_p"),
            Output("fusion_stress", "Largest combined stress at the fusion face.", "MPa", "σ_h"),
            Output(
                "scale_for_throats", "Factor on all throats that just carries the load in the weld metal.", "1", "k_a"
            ),
        ),
        formulas=(
            "A_w = Σ(a·l), x_c = Σ(a·l·x)/A_w, y_c = Σ(a·l·y)/A_w",
            "I_p = Σ(a·l·(l²/12 + r²)), r from the middle of each weld to the centroid",
            "T = M + F_y·(x_F − x_c) − F_x·(y_F − y_c)",
            ("s_x = F_x/A_w − T·(y − y_c)/I_p, s_y = F_y/A_w + T·(x − x_c)/I_p at the ends of each weld"),
            "s_l, s_t: parts of (s_x, s_y) along and across the weld",
            "σ_c = √(2·s_t² + 3·s_l²) ≤ f_w/γ_Mw",
            "σ_h = √1.5·√(s_x² + s_y²) ≤ f_u,haz/γ_Mw",
            "k_a = σ_c·γ_Mw/f_w, U = max(k_a, σ_h·γ_Mw/f_u,haz)",
        ),
        assumptions=(
            "The parts are stiff, so that they turn as one about the centroid of the welds.",
            ("A force across a weld acts in the plane of the plate on one leg, and the throat is at 45 degrees."),
        ),
        limitations=(
            EN_NOTE,
            "Forces out of the plane are not covered.",
            (
                "A real group carries more, because the most loaded weld yields first. Aluminium welds have "
                "little stretch, so do not count on it."
            ),
            "Long welds need the length reduction of A-6406.",
        ),
        sources=(
            en1999(
                "8.6.3.3 and 8.6.3.4",
                "Stresses on the throat and in the soft zone. The elastic group follows from statics (own derivation).",
            ),
        ),
        related=(
            "mechanical/A-6406",
            "mechanical/A-6407",
            "mechanical/W-02",
            "mechanical/W-03",
        ),
        formula=_formula,
    )
)
