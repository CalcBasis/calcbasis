"""mechanical/N-3308 — supply face and evenness of an operating room."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50333_SUPPLY

CALC_ID = "mechanical/N-3308"


def _formula(v, ctx):
    face, clean = v["face_area"], v["clean_area"]
    if clean > face:
        raise CalcError(
            "out_of_scope",
            "The clean part of the face cannot be larger than the whole face.",
            hint="Give a clean area no larger than the supply face.",
        )
    ratio = clean / face
    out = {"coverage_ratio": ratio, "meets_coverage": 1.0 if ratio > 0.9 else 0.0}
    if ratio <= 0.9:
        ctx.warn(
            "coverage_too_small",
            "The clean stream covers 0.9 or less of the supply face, which clause 8.2.3 does not allow.",
        )
    rows = v["velocities"] or ()
    if rows:
        values = [row["value"] for row in rows]
        mean = sum(values) / len(values)
        out["point_count"] = float(len(values))
        out["mean_velocity"] = mean
        if mean > 0.0:
            spread = math.sqrt(sum((x - mean) ** 2 for x in values) / len(values))
            unevenness = spread / mean
            out["unevenness"] = unevenness
            out["meets_unevenness"] = 1.0 if unevenness <= 0.24 else 0.0
            if unevenness > 0.24:
                ctx.warn(
                    "unevenness_too_large",
                    "The unevenness of the velocity is above the 0.24 of clause 8.2.3, so the stream does not "
                    "hold together.",
                )
            if mean < 0.2 or mean > 0.25:
                ctx.warn(
                    "velocity_outside_range",
                    "The mean velocity 1.2 m above the floor is outside the 0.2 m/s to 0.25 m/s the standard asks for.",
                )
        else:
            ctx.warn(
                "no_velocity",
                "The velocities measured are all zero, so no unevenness can be worked out.",
            )
    if v["supply_flow"] is not None:
        velocity = v["supply_flow"] / (3600.0 * face)
        out["face_velocity"] = velocity
        if velocity < 0.13:
            ctx.warn(
                "face_velocity_low",
                "The velocity at the supply face is below the 0.13 m/s the standard sets.",
            )
    if v["blind_side"] is not None and v["blind_side"] > 0.25:
        ctx.warn(
            "blind_corner_large",
            "The largest blind corner of the face is wider than the 0.25 m clause 8.2.3 allows.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Supply face of a clean operating room: the share the clean stream covers and the evenness of its "
            "velocity (GB 50333 clause 8.2.3)"
        ),
        version="1.0.0",
        summary=(
            "Supply face of a clean operating room, after clause 8.2.3 of GB 50333: the clean stream has to come "
            "out of almost the whole of the supply face, and its velocity, measured over a section 1.2 m above "
            "the floor, has to be even enough that the stream stays a stream, which the standard holds to an "
            "unevenness of 0.24."
        ),
        keywords=(
            "clean operating room",
            "laminar supply face",
            "velocity unevenness",
            "air supply coverage",
            "operating theatre ventilation",
            "洁净手术室送风",
            "洁净气流满布比",
            "速度不均匀度",
            "送风面风速",
            "手术室气流组织",
        ),
        inputs=(
            Param(
                "face_area",
                "Area of the whole supply face over the operating table.",
                unit="m**2",
                symbol="F_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "clean_area",
                "Part of that face the clean stream really comes out of, which leaves out the frames, the lights and the blind corners.",
                unit="m**2",
                symbol="F_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "velocities",
                "Velocities measured over the section 1.2 m above the floor. Give one row for each point. Leave the table out not to work the unevenness out.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param("value", "Velocity at that point.", unit="m/s", symbol="v", hard_min=0.0, hard_max=10.0),
                ),
            ),
            Param(
                "supply_flow",
                "Air the supply face sends, to work its mean velocity out. Leave it out not to work that out.",
                unit="m**3/h",
                symbol="L",
                hard_min=0.0,
                hard_max=1000000.0,
                required=False,
            ),
            Param(
                "blind_side",
                "Longest side of the largest blind corner of the face, which clause 8.2.3 holds to 0.25 m. Leave it out not to check.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_max=5.0,
                required=False,
            ),
        ),
        outputs=(
            Output("coverage_ratio", "Share of the supply face the clean stream covers.", "1", "r"),
            Output("unevenness", "Unevenness of the velocity over the section.", "1", "β"),
            Output("mean_velocity", "Mean of the velocities measured.", "m/s", "v_m"),
            Output("face_velocity", "Mean velocity over the whole supply face, from the air it sends.", "m/s", "v_f"),
            Output("point_count", "Points the velocity was measured at.", "1", "k"),
            Output("meets_coverage", "1 when the share reaches the 0.9 of the clause, 0 when it does not.", "1", "m_r"),
            Output(
                "meets_unevenness",
                "1 when the unevenness stays inside the 0.24 of the clause, 0 when it does not.",
                "1",
                "m_b",
            ),
        ),
        formulas=(
            "r = F_c/F_s",
            "β = √(Σ(v_i − v_m)²/k)/v_m",
            "v_f = L/(3600·F_s)",
        ),
        assumptions=(
            (
                "The velocities are measured over the section 1.2 m above the floor that the clause names, with "
                "nothing in the way."
            ),
            "The points are spread evenly over that section, so their mean stands for the whole of it.",
            "The clean stream comes out of the whole of the area given as clean.",
        ),
        limitations=(
            (
                "Clause 8.2.3 is for an operating room of class I. A room of another class is held to the air changes "
                "of clause 8.2.1 instead, for which mechanical/N-3301 or mechanical/N-3304 can be used."
            ),
            (
                "The unevenness is worked out over the points that were measured. Too few points, or points that miss "
                "the edge of the stream, make it look better than it is."
            ),
            (
                "The standard asks for 0.2 m/s to 0.25 m/s at 1.2 m above the floor and for at least 0.13 m/s at the "
                "supply face itself. Those are checked against the values handed in, not worked out here."
            ),
            (
                "A positive pressure operating room also has to take at least 250 m³ an hour out, which clause 8.2.3 "
                "asks for apart from this."
            ),
        ),
        sources=(GB_50333_SUPPLY,),
        related=(
            "mechanical/N-3301",
            "mechanical/N-3304",
            "mechanical/N-3305",
            "mechanical/N-3306",
        ),
        formula=_formula,
    )
)
