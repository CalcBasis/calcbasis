"""mechanical/G-7637 — pick points for lifting a curved girder, by geometry after the FHWA superstructure manual 6.3.2.4.3.2."""

from __future__ import annotations

from math import acos, atan, cos, degrees, pi, sin

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7637"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    radius, length = v["radius"], v["length"]
    turn = length / radius
    if turn >= pi:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the piece turns by 180 degrees or more. No result is returned.",
            hint="Check radius and length.",
        )
    centre = 2.0 * radius / turn * sin(0.5 * turn)
    half = acos(centre / radius)
    end = length / 2.0 - radius * half
    out = {
        "end_distance": end,
        "end_ratio": end / length,
        "pick_spacing": 2.0 * radius * sin(half),
        "centroid_offset": centre - radius * cos(0.5 * turn),
        "sagitta": radius * (1.0 - cos(0.5 * turn)),
    }
    used = end
    if v["used_end_distance"] is not None:
        used = v["used_end_distance"]
        if used >= 0.5 * length:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the pick points must lie between the end and the middle. No result is returned.",
                hint="Check used_end_distance.",
            )
        lever = centre - radius * cos((0.5 * length - used) / radius)
        out["eccentricity"] = lever * 1000.0
        if v["hook_height"] is not None:
            out["roll"] = degrees(atan(lever / v["hook_height"]))
            if abs(out["roll"]) > 1.5:
                ctx.warn("roll", "The girder hangs more than 1.5 degrees out of plumb: move the pick points.")
    if v["weight"] is not None:
        out |= {
            "clamp_load": 0.5 * v["weight"] * length,
            "end_moment": 0.5 * v["weight"] * used**2,
            "middle_moment": 0.5 * v["weight"] * length * (0.25 * length - used),
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pick points for lifting a curved bridge girder: geometry, roll and moments",
        version="1.0.0",
        summary="Places on a horizontally curved girder where two lift clamps hold it plumb, its centre of gravity, the roll with other pick points, and the clamp load and moments while it hangs.",
        keywords=(
            "lifting curved girder pick points",
            "center of gravity of a circular arc girder",
            "crane lift clamps curved I-girder erection",
            "rigid body rotation lifted girder",
            "曲线梁 吊装 吊点 位置",
            "弯梁 重心 吊点 计算",
            "弧形钢梁 起吊 倾斜角",
        ),
        inputs=(
            Param("radius", "Radius of the girder in plan.", unit="m", symbol="R", **_POS),
            Param("length", "Length of the piece along the arc.", unit="m", symbol="L", **_POS),
            Param("weight", "Weight of the piece for each metre.", unit="kN/m", symbol="w", required=False, **_POS),
            Param(
                "used_end_distance",
                "Distance along the arc from each end to the pick point, if other points are used.",
                unit="m",
                symbol="a_u",
                required=False,
                **_POS,
            ),
            Param(
                "hook_height",
                "Height of the axis of rotation above the centre of gravity.",
                unit="m",
                symbol="h_o",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("end_distance", "Distance along the arc from each end to the best pick point.", "m", "a"),
            Output("end_ratio", "The same over the length.", "1", "a/L"),
            Output("pick_spacing", "Straight distance between the pick points.", "m", "s_p"),
            Output(
                "eccentricity",
                "Distance of the centre of gravity from the line through the used points, positive to the outside.",
                "mm",
                "e",
            ),
            Output("roll", "Angle at which the girder then hangs.", "deg", "ω"),
            Output("clamp_load", "Load of one clamp.", "kN", "P"),
            Output("end_moment", "Hogging moment at a pick point.", "kN*m", "M_a"),
            Output("middle_moment", "Sagging moment in the middle.", "kN*m", "M_m"),
            Output(
                "centroid_offset",
                "Distance of the centre of gravity from the chord through the ends.",
                "m",
                "x_c",
                intermediate=True,
            ),
            Output("sagitta", "Rise of the arc above that chord.", "m", "f", intermediate=True),
        ),
        formulas=(
            "θ = L/R, r_c = (2·R/θ)·sin(θ/2), x_c = r_c − R·cos(θ/2)",
            "φ = arccos(r_c/R), a = L/2 − R·φ, s_p = 2·R·sin φ",
            "φ_u = (L/2 − a_u)/R, e = r_c − R·cos φ_u, ω = arctan(e/h_o)",
            "P = w·L/2, M_a = w·a²/2",
            "M_m = (w·L/2)·(L/4 − a)",
            "M_a and M_m use a_u if it is given",
        ),
        assumptions=(
            "The piece has the same section all along.",
            "The moments are those of a straight girder of the same length.",
        ),
        limitations=(
            "Real pieces have changing flanges, splice plates and cross-frames. Work out their centre of gravity, and make a trial lift a few inches high.",
            "Torsion, lateral bending and buckling while hanging are not checked. The manual names the ratio a/L as the key figure for them.",
            "The roll does not include the twist of the section itself.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.3.2.4.3.2 (pages 6.42 to 6.45)",
                "The manual gives the offset of the centre of gravity and the rule that the pick points lie on a line through it. The rest is geometry and statics.",
            ),
        ),
        related=(
            "mechanical/G-7621",
            "mechanical/G-7615",
        ),
        formula=_formula,
    )
)
