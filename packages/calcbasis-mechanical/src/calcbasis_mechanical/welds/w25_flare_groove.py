"""mechanical/W-25 — flare groove welds: effective throat and strength (AISC 360)."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, Param, register

from .w11_aisc_fillet_strength import AISC_360

# Effective throat as a fraction of the radius R, weld filled flush: (flare bevel, flare V).
_THROAT = {
    "GMAW_FCAW-G": (5.0 / 8.0, 3.0 / 4.0),
    "SMAW_FCAW-S": (5.0 / 16.0, 5.0 / 8.0),
    "SAW": (5.0 / 16.0, 1.0 / 2.0),
}
_PHI, _OMEGA = 0.75, 2.00


def _formula(v, ctx):
    radius = v["radius"] if v["radius"] is not None else 2.0 * v["wall_thickness"]
    bevel, vee = _THROAT[v["process"]]
    throat = (bevel if v["joint"] == "flare_bevel" else vee) * radius
    if v["joint"] == "flare_bevel" and radius < 10.0:
        ctx.warn(
            "radius_too_small",
            "For a flare bevel groove with a radius below 10 mm (3/8 in) the specification counts only a "
            "reinforcing fillet weld on the flush joint, not the groove weld itself.",
        )
    nominal = 0.60 * v["electrode_strength"] * throat
    available = _PHI * nominal if v["design_basis"] == "LRFD" else nominal / _OMEGA
    out = {
        "effective_throat": throat,
        "radius_used": radius,
        "nominal_strength_per_length": nominal,
        "available_strength_per_length": available,
    }
    if v["force_per_length"] is not None:
        out["utilization"] = v["force_per_length"] / available
        if out["utilization"] > 1.0:
            ctx.warn("strength_exceeded", f"The weld metal is overloaded: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id="mechanical/W-25",
        name="Flare groove weld: effective throat and strength (AISC 360)",
        version="1.0.0",
        summary=(
            "Effective throat and shear strength per unit length of a flare bevel or flare V groove weld, the "
            "weld in the curved gap beside a round bar or the corner of a rectangular hollow section, to AISC "
            "360. The throat of a weld filled flush is a fraction of the corner radius that depends on the "
            "welding process; for a hollow section the radius may be taken as twice the wall thickness."
        ),
        keywords=(
            "flare bevel",
            "flare V",
            "flare groove weld",
            "HSS corner",
            "round bar",
            "effective throat",
            "AISC 360",
            "喇叭形坡口",
            "喇叭形焊缝",
            "方管圆角",
        ),  # fmt: skip
        inputs=(
            Param(
                "joint",
                "flare_bevel: one curved surface against a flat one. flare_v: two curved surfaces. No default.",
                kind="choice",
                choices=("flare_bevel", "flare_v"),
            ),
            Param(
                "process",
                "Welding process: gas metal arc or gas-shielded flux-cored; shielded metal arc (stick) or "
                "self-shielded flux-cored; submerged arc. No default.",
                kind="choice",
                choices=("GMAW_FCAW-G", "SMAW_FCAW-S", "SAW"),
            ),
            Param(
                "radius",
                "Radius of the curved joint surface (bar radius or outside corner radius). Give this or "
                "wall_thickness.",
                unit="mm",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Design wall thickness of a hollow section; the radius is then taken as twice this. Give this "
                "or radius.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "electrode_strength",
                "Filler metal classification strength F_EXX (for example 490 MPa for E70).",
                unit="MPa",
                symbol="F_EXX",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_basis",
                "LRFD: available strength φ · R_n, to compare with factored loads. ASD: R_n / Ω, to compare with "
                "service loads. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "force_per_length",
                "Shear force per unit length of weld on the same basis as design_basis.",
                unit="N/mm",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        checks=(
            Check(
                "radius_xor_wall",
                "hard",
                'give exactly one of "radius" or "wall_thickness"',
                lambda v: (v.get("radius") is None) != (v.get("wall_thickness") is None),
                hint="For a round bar give radius. For a hollow section give wall_thickness (R = 2 · t).",
            ),
        ),
        outputs=(
            Output("effective_throat", "Effective throat of the weld filled flush.", "mm", "E"),
            Output("available_strength_per_length", "φ · R_n or R_n / Ω of the weld metal in shear.", "N/mm"),
            Output("utilization", "force_per_length / available_strength_per_length.", "1"),
            Output("radius_used", "Radius used.", "mm", "R", intermediate=True),
            Output("nominal_strength_per_length", "R_n = 0.60 · F_EXX · E.", "N/mm", "R_n", intermediate=True),
        ),
        formulas=(
            "flare bevel: E = 5/8 · R (GMAW, FCAW-G),   5/16 · R (SMAW, FCAW-S, SAW)",
            "flare V: E = 3/4 · R (GMAW, FCAW-G),   5/8 · R (SMAW, FCAW-S),   1/2 · R (SAW)",
            "R = 2 · t for a hollow section",
            "R_n = 0.60 · F_EXX · E;   φ = 0.75, Ω = 2.00",
        ),
        assumptions=(
            "The weld is filled flush with the surface of the bar or section.",
            "The load is shear along or across the weld.",
        ),
        limitations=(
            "Welds not filled flush have a smaller throat and are not covered; larger throats may be used "
            "only when qualified by test.",
            "Weld metal only: the base metal (the wall of the hollow section) often governs and is not checked.",
            "Not for fatigue.",
        ),
        sources=(AISC_360,),
        related=("mechanical/W-13", "mechanical/W-11", "mechanical/W-01"),
        formula=_formula,
    )
)
