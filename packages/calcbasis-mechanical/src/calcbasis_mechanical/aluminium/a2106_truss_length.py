"""mechanical/A-2106 — buckling lengths of aluminium truss members (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb50429 import EPS, GB_NOTE, bad, choice, gb50429, need, positive

CALC_ID = "mechanical/A-2106"
MEMBERS = ("chord", "support_web", "other_web", "through_web")


def _formula(v, ctx):
    member, length = v["member"], v["length"]
    out = {}
    if member in ("chord", "through_web"):
        spacing = need(v, "side_support_spacing", "This member", "Enter the distance between the side supports.")
        inside, share = length, 1.0
        high, low = v["larger_compression"], v["other_force"]
        if (high is None) != (low is None):
            raise bad("Only one of the two forces is given.", "Enter larger_compression and other_force, or neither.")
        if high is not None:
            if low > high * (1.0 + EPS):
                raise bad("other_force is above larger_compression.", "Enter the larger compression first.")
            if abs(spacing - 2.0 * length) > 0.01 * spacing:
                raise bad(
                    "The rule for two forces needs side supports two panels apart.",
                    "Leave out the forces, or enter side_support_spacing = 2 times length.",
                )
            share = max(0.5, 0.75 + 0.25 * low / high)
        outside_plane = share * spacing
        out["force_factor"] = share
    else:
        inside = outside_plane = oblique = length
        if member == "other_web" and v["gusset"] == "yes":
            inside, oblique = 0.8 * length, 0.9 * length
        out["oblique_length"] = oblique
    for name, size in (("in_plane", inside), ("out_of_plane", outside_plane)):
        if v[f"radius_{name}"] is not None:
            out[f"slenderness_{name}"] = size * 1.0e3 / v[f"radius_{name}"]
    return {"in_plane_length": inside, "out_of_plane_length": outside_plane, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Buckling lengths of aluminium truss members (GB 50429)",
        version="1.0.0",
        summary=(
            "Buckling lengths of chords and web members of an aluminium truss in the plane of the truss, out of it "
            "and about the oblique axis of an angle, by GB 50429-2007."
        ),
        keywords=(
            "aluminium truss member effective length",
            "aluminum truss chord out of plane buckling length",
            "truss web member buckling length aluminium",
            "铝合金桁架 杆件 计算长度",
            "铝桁架弦杆 平面外计算长度",
            "铝合金桁架腹杆",
        ),
        inputs=(
            choice(
                "member",
                "Chord, diagonal or post at a support, other web member, or a web member that runs through a joint with "
                "a change of force: the main diagonal of a subdivided panel or the post of a K panel.",
                *MEMBERS,
            ),
            positive("length", "Length between the joints.", "m", "l"),
            choice(
                "gusset",
                "yes if the web members join the chords through gusset plates.",
                "yes",
                "no",
                default="no",
                default_reason="On the safe side.",
            ),
            positive("side_support_spacing", "Distance between points held sideways.", "m", "l_1", required=False),
            positive(
                "larger_compression", "Larger compression in the two panels between them.", "kN", "N_1", required=False
            ),
            Param(
                "other_force",
                "Force in the other panel, compression positive, tension negative.",
                unit="kN",
                symbol="N_2",
                required=False,
            ),
            positive("radius_in_plane", "Radius of gyration for buckling in the plane.", "mm", "i_x", required=False),
            positive("radius_out_of_plane", "Radius of gyration out of the plane.", "mm", "i_y", required=False),
        ),
        outputs=(
            Output("in_plane_length", "Buckling length in the plane of the truss.", "m", "l_0x"),
            Output("out_of_plane_length", "Buckling length out of the plane.", "m", "l_0y"),
            Output("oblique_length", "Buckling length of a web member about an oblique axis.", "m", "l_0u"),
            Output("slenderness_in_plane", "Slenderness in the plane.", "1", "λ_x"),
            Output("slenderness_out_of_plane", "Slenderness out of the plane.", "1", "λ_y"),
            Output("force_factor", "Factor for the change of the force.", "1", "k_N", intermediate=True),
        ),
        formulas=(
            "chord and through web member: l_0x = l, l_0y = k_N·l_1",
            "k_N = 0.75 + 0.25·N_2/N_1 ≥ 0.5 if l_1 spans two panels, otherwise 1",
            "web member at a support, or without gussets: l_0x = l_0y = l_0u = l",
            "other web member with gussets: l_0x = 0.8·l, l_0y = l, l_0u = 0.9·l",
            "λ_x = l_0x/i_x, λ_y = l_0y/i_y",
        ),
        assumptions=("The joints do not move out of the plane at the side supports.",),
        limitations=(
            GB_NOTE,
            "The oblique axis matters for single angles and for double angles set as a cross.",
            "Trusses of tubes welded without gussets follow their own rules in the code.",
            "A tension member that runs through a joint keeps the full distance l_1 out of the plane.",
        ),
        sources=(gb50429("4.5.1, table 4.5.1 and expression (4.5.1)", "Buckling lengths of truss members."),),
        related=("mechanical/A-1003", "mechanical/A-2102", "mechanical/A-9305"),
        formula=_formula,
    )
)
