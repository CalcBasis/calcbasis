"""mechanical/A-9305 — buckling lengths of aluminium space frame and shell members (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, choice, gb50429, positive

CALC_ID = "mechanical/A-9305"
FACTOR = {"space_frame": (1.0, 1.0), "single_layer_shell": (0.9, 1.6)}  # tables 4.5.3-1 and 4.5.3-2


def _formula(v, ctx):
    inside, outside = (factor * v["length"] for factor in FACTOR[v["structure"]])
    out = {"in_surface_length": inside, "out_of_surface_length": outside}
    slender = []
    for name, size in (("in_surface", inside), ("out_of_surface", outside)):
        radius = v[f"radius_{name}"]
        if radius is not None:
            out[f"slenderness_{name}"] = size * 1.0e3 / radius
            slender.append(size * 1.0e3 / radius)
    if max(slender, default=0.0) > 150.0 * (1.0 + 1.0e-9):
        ctx.warn("too_slender", "The slenderness is above 150, the limit for members in compression.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling lengths in aluminium space frames and domes (GB 50429)",
        version="1.0.0",
        summary=(
            "Buckling lengths of the members of aluminium space frames and single-layer lattice shells by "
            "GB 50429-2007, in the surface and out of it, with the slenderness."
        ),
        keywords=(
            "aluminium dome member effective length",
            "aluminum single layer lattice shell buckling length",
            "space frame member aluminium slenderness",
            "铝合金网壳 杆件 计算长度",
            "单层网壳 铝合金 曲面外",
            "铝合金网架 杆件",
        ),
        inputs=(
            choice(
                "structure",
                "Space frame, flat or curved, with pinned joints, or single-layer shell with stiff joints.",
                *FACTOR,
            ),
            positive("length", "Length between the centres of the joints.", "m", "l"),
            positive(
                "radius_in_surface", "Radius of gyration for buckling in the surface.", "mm", "i_y", required=False
            ),
            positive("radius_out_of_surface", "Radius of gyration out of the surface.", "mm", "i_x", required=False),
        ),
        outputs=(
            Output("in_surface_length", "Buckling length in the surface.", "m", "l_0y"),
            Output("out_of_surface_length", "Buckling length out of the surface.", "m", "l_0x"),
            Output("slenderness_in_surface", "Slenderness in the surface.", "1", "λ_y"),
            Output("slenderness_out_of_surface", "Slenderness out of the surface.", "1", "λ_x"),
        ),
        formulas=(
            "space frame: l_0x = l_0y = l",
            "single-layer shell: l_0y = 0.9·l in the surface, l_0x = 1.6·l out of it",
            "λ_x = l_0x/i_x, λ_y = l_0y/i_y",
        ),
        assumptions=("In a space frame the joints count as pinned, so chords and web members use the full length.",),
        limitations=(
            GB_NOTE,
            "A single-layer shell can also snap through as a whole; that needs a non-linear analysis of the shell.",
            "Members in tension have other slenderness limits (A-1003).",
        ),
        sources=(
            gb50429("4.5.3, tables 4.5.3-1 and 4.5.3-2, with commentary", "Buckling lengths; limit 150 from 4.5.4."),
        ),
        related=("mechanical/A-1003", "mechanical/A-2102", "mechanical/A-2106"),
        formula=_formula,
    )
)
