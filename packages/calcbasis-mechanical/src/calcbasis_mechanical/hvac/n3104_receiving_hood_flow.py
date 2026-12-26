"""mechanical/N-3104 — air a receiving hood above a hot source takes."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50019_RECEIVING_HOOD

CALC_ID = "mechanical/N-3104"


def _formula(v, ctx):
    area = v["enlarged_area"]
    if area is None:
        if v["hood_area"] is None or v["plume_area"] is None:
            raise CalcError(
                "out_of_scope",
                "Either the enlarged area of the face, or the face of the hood together with the section of the "
                "rising stream, is needed.",
                hint="Give enlarged_area, or both hood_area and plume_area.",
            )
        area = v["hood_area"] - v["plume_area"]
        if area < 0.0:
            raise CalcError(
                "out_of_scope",
                "The rising stream fills more than the whole face of the hood.",
                hint="Give a face of the hood larger than the section of the rising stream.",
            )
        if area == 0.0:
            ctx.warn(
                "no_enlarged_area",
                "The rising stream fills the whole face of the hood, so clause 6.6.7 adds nothing and the hood "
                "has no margin against a draught in the room.",
            )
    induced = 3600.0 * v["face_velocity"] * area
    flow = v["plume_flow"] + induced
    out = {
        "exhaust_flow": flow,
        "enlarged_area_used": area,
        "induced_flow": induced,
        "plume_share": v["plume_flow"] / flow,
    }
    whole = v["hood_area"]
    if whole is None and v["plume_area"] is not None:
        whole = area + v["plume_area"]
    if whole is not None and whole > 0.0:
        out["mean_face_velocity"] = flow / (3600.0 * whole)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air a receiving hood above a hot source has to take (GB 50019 clause 6.6.7)",
        version="1.0.0",
        summary=(
            "Air a receiving hood above a hot source has to take, after clause 6.6.7 of GB 50019: the rising "
            "stream arrives at the face of the hood with a flow of its own, and on top of that the hood has to "
            "draw air in over the part of its face the stream does not fill, at 0.5 m/s to 0.7 m/s, so that the "
            "stream is not pushed out again by the room."
        ),
        keywords=(
            "receiving hood",
            "canopy hood over a hot source",
            "thermal plume flow",
            "hood face velocity",
            "local exhaust of a hot source",
            "热接受罩",
            "热射流",
            "伞形罩",
            "罩口风速",
            "局部排风罩",
        ),
        inputs=(
            Param(
                "plume_flow",
                "Flow of the rising stream where it reaches the face of the hood.",
                unit="m**3/h",
                symbol="L_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000000.0,
            ),
            Param(
                "face_velocity",
                "Velocity the hood draws air in with over the rest of its face. The clause asks for 0.5 m/s to 0.7 m/s.",
                unit="m/s",
                symbol="v",
                hard_min=0.1,
                hard_max=3.0,
                default=0.6,
                default_reason="the middle of the range the clause asks for",
            ),
            Param(
                "enlarged_area",
                "Part of the face of the hood that the rising stream does not fill. Leave it out and give the two areas below instead.",
                unit="m**2",
                symbol="F",
                hard_min=0.0,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "hood_area",
                "Whole face of the hood.",
                unit="m**2",
                symbol="F_h",
                hard_min=0.0,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "plume_area",
                "Section the rising stream fills at the face of the hood.",
                unit="m**2",
                symbol="F_z",
                hard_min=0.0,
                hard_max=1000.0,
                required=False,
            ),
        ),
        outputs=(
            Output("exhaust_flow", "Air the hood has to take.", "m**3/h", "L"),
            Output("enlarged_area_used", "Part of the face the calculation worked with.", "m**2", "F_u"),
            Output("induced_flow", "Air drawn in over that part.", "m**3/h", "L_v"),
            Output("plume_share", "Share of the whole flow that the rising stream is.", "1", "s"),
            Output("mean_face_velocity", "Mean velocity over the whole face of the hood.", "m/s", "v_m"),
        ),
        formulas=(
            "L = L_z + v·F",
            "F = F_h − F_z where the two areas are given",
        ),
        assumptions=(
            "The rising stream reaches the hood without being blown aside, which is what the clause takes.",
            "The air drawn in over the rest of the face comes in evenly at the velocity given.",
            (
                "The flow of the rising stream is known from the source and the height, which the clause does not "
                "work out itself."
            ),
        ),
        limitations=(
            (
                "Clause 6.6.7 is for a hood that only receives a stream that rises to it. A hood that has to pull air "
                "in from a source that does not rise is sized by the capture velocity instead, for which "
                "mechanical/N-3103 or mechanical/N-3102 can be used."
            ),
            "The flow of the rising stream has to come from another calculation or from a measurement.",
            (
                "The clause says nothing about a cross draught in the room. A draught across the stream can carry it "
                "past the hood whatever the flow is, which is why the clause asks for the enlarged face."
            ),
            (
                "Where the hood sits more than one to two times its width above the source, the stream spreads so far "
                "that a receiving hood stops being the right thing."
            ),
        ),
        sources=(GB_50019_RECEIVING_HOOD,),
        related=(
            "mechanical/N-3103",
            "mechanical/N-3102",
            "mechanical/N-3105",
            "mechanical/N-3101",
        ),
        formula=_formula,
    )
)
