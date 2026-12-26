"""mechanical/J-8101 — design forces and lengths of a light timber truss member (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, jgj265

CALC_ID = "mechanical/J-8101"


def _formula(v, ctx):
    force = (v["start_force"] + v["end_force"]) / 2.0
    side = v["node_spacing"]
    if v["member"] != "web" and v["lateral_spacing"] is not None:
        side = v["lateral_spacing"]
    if force > 0.0 and v["member"] == "bottom_chord" and v["lateral_spacing"] is None:
        ctx.warn("bottom_chord", "A compressed bottom chord needs lateral_spacing, the distance of its side supports.")
    shared = (
        v["member"] != "web"
        and v["sheathed"] == "yes"
        and v["trusses"] >= 3.0
        and v["truss_spacing"] is not None
        and v["truss_spacing"] <= 610.0 + 1e-9
    )
    return {
        "axial_force": force,
        "moment": max(abs(v["start_moment"]), abs(v["middle_moment"]), abs(v["end_moment"])),
        "in_plane_length": 0.8 * v["node_spacing"],
        "out_of_plane_length": side,
        "sharing_factor": 1.15 if shared else 1.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design forces and lengths of a light timber truss member (GB 50005)",
        version="1.0.0",
        summary="Axial force, moment, effective lengths and bending strength factor for a member of a metal plate truss, from the results of a frame analysis.",
        keywords=(
            "truss",
            "light truss",
            "metal plate truss",
            "chord",
            "web",
            "effective length",
            "轻型木桁架",
            "弦杆",
            "腹杆",
            "计算长度",
            "共同作用系数",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            Param(
                "member", "top_chord, bottom_chord or web.", kind="choice", choices=("top_chord", "bottom_chord", "web")
            ),
            Param("start_force", "Axial force at the start, compression positive.", unit="kN", symbol="N_1"),
            Param("end_force", "Axial force at the end, compression positive.", unit="kN", symbol="N_2"),
            Param(
                "start_moment",
                "Moment at the start, with its sign.",
                unit="kN*m",
                symbol="M_a",
                required=False,
                default=0.0,
                default_reason="hinged end",
            ),
            Param(
                "middle_moment",
                "Largest moment between the ends, with its sign.",
                unit="kN*m",
                symbol="M_m",
                required=False,
                default=0.0,
                default_reason="no load between the ends",
            ),
            Param(
                "end_moment",
                "Moment at the end, with its sign.",
                unit="kN*m",
                symbol="M_b",
                required=False,
                default=0.0,
                default_reason="hinged end",
            ),
            Param(
                "node_spacing",
                "Distance between the centres of the nodes.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lateral_spacing",
                "Distance between the points that hold the chord sideways, for example the purlins. Without it the distance of the nodes.",
                unit="m",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trusses",
                "Equal trusses side by side.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="a single truss",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "truss_spacing",
                "Spacing of the trusses.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sheathed",
                "yes: panels are fixed to all the trusses.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="no panels that share the load",
            ),
        ),
        outputs=(
            Output("axial_force", "Axial force for design, compression positive.", "kN", "N"),
            Output("moment", "Moment for design.", "kN*m", "M"),
            Output("in_plane_length", "Effective length in the plane of the truss.", "m", "l_x"),
            Output("out_of_plane_length", "Effective length out of the plane.", "m", "l_y"),
            Output("sharing_factor", "Factor on the bending strength for shared action.", "1", "k_sys"),
        ),
        formulas=(
            "N = (N_1 + N_2)/2",
            "M = max(|M_a|, |M_m|, |M_b|)",
            "l_x = 0.8·l, l_y = a (chord), l (web)",
            "k_sys = 1.15 for chords of 3 or more sheathed trusses at up to 610 mm, else 1",
        ),
        assumptions=(
            "The analysis runs the chords through as continuous members, with hinges at the ridge, at changes of slope and at the ends of the webs.",
        ),
        limitations=(
            GB_SCOPE,
            "The joints are designed for the forces at the ends of the members, not for the mean from here.",
            "JGJ/T 265-2012 allows the factor 1.15 up to a spacing of 600 mm, GB 50005-2017 up to 610 mm; the newer one is used.",
        ),
        sources=(
            gb50005("9.4.2 to 9.4.6", "Model, forces, lengths and shared action."),
            jgj265("6.1.6, 6.1.7", "The same rules in the code for light trusses."),
        ),
        related=(
            "mechanical/J-6202",
            "mechanical/J-6201",
            "mechanical/J-7101",
            "mechanical/J-7102",
        ),
        formula=_formula,
    )
)
