"""mechanical/P-707 — friction force at a sliding pipe support."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-707"

COULOMB = Source(
    title="Coulomb friction at a sliding support",
    license_status="own_derivation",
    note="A pipe that slides on a support drags it with a force μ·N, where N is the load on the support, "
    "directed against the movement. With simultaneous axial and lateral movement the force lies along the "
    "resultant movement, so its components are in proportion to the two movements. The moment at the "
    "underside of a shoe of height h is the friction force times h. Derived here from statics.",
)
TYPICAL_VALUES = Source(
    title="Typical design friction coefficients for pipe supports",
    license_status="method_cited",
    note="Figures commonly used in pipe stress practice, quoted from memory and not checked against a "
    "published table: steel on steel about 0.3 (up to 0.4 to 0.5 when rusted), steel on concrete about 0.4 to "
    "0.6, PTFE on polished stainless steel about 0.1, graphite pads about 0.15, rollers about 0.1 or less. "
    "They are guidance for the input only; the calculation uses the value given.",
)


def _formula(v, ctx):
    mu = v["friction_coefficient"]
    force = mu * v["normal_load"]  # kN
    out = {"friction_force": force}
    ax, lat = v["axial_movement"], v["lateral_movement"]
    if (ax is None) != (lat is None):
        raise CalcError(
            "missing_input",
            "axial_movement and lateral_movement must be given together.",
            hint="Give both movements (one of them may be 0) to split the force, or neither.",
        )
    if ax is not None:
        total = math.hypot(ax, lat)
        if total == 0.0:
            raise CalcError(
                "invalid_value",
                "Both movements are zero: the pipe does not slide and the friction direction is undefined.",
                hint="Leave the movements out to get the friction force alone.",
            )
        out["axial_friction_force"] = force * abs(ax) / total
        out["lateral_friction_force"] = force * abs(lat) / total
    if v["shoe_height"] is not None:
        out["support_moment"] = force * v["shoe_height"] * 1e-3
    if mu > 0.6:
        ctx.warn(
            "high_friction_coefficient",
            f"A friction coefficient of {mu:g} is above the usual design range for pipe supports (about 0.1 "
            "for PTFE slide plates to 0.6 for steel on concrete).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Support friction force",
        version="1.0.0",
        summary=(
            "Friction force a sliding pipe puts on its support, F = μ·N, its axial and lateral components "
            "when the pipe moves in both directions, and the moment at the base of a pipe shoe."
        ),
        keywords=(
            "pipe support friction",
            "sliding support friction force",
            "friction load on pipe rack",
            "pipe shoe friction",
            "slide plate PTFE",
            "支架摩擦力",
            "滑动支架",
            "管架水平推力",
        ),
        inputs=(
            Param(
                "normal_load",
                "Vertical load on the support in the operating condition (mechanical/P-704).",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_coefficient",
                "Coefficient of friction between the sliding surfaces. No default; it depends on the pair of "
                "materials and their condition (typical figures are listed under the sources).",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "axial_movement",
                "Movement of the pipe along its axis at this support. Optional; with lateral_movement it "
                "splits the force into components. Only the size matters.",
                unit="mm",
                symbol="Δ_a",
                required=False,
            ),
            Param(
                "lateral_movement",
                "Horizontal movement of the pipe across its axis at this support. Optional.",
                unit="mm",
                symbol="Δ_l",
                required=False,
            ),
            Param(
                "shoe_height",
                "Height from the sliding surface to the pipe centreline or to the section being checked. "
                "Optional; gives the moment from the friction force.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("friction_force", "Friction force on the support, against the movement.", "kN", "F_f"),
            Output("axial_friction_force", "Component along the pipe axis.", "kN", "F_a"),
            Output("lateral_friction_force", "Component across the pipe axis.", "kN", "F_l"),
            Output("support_moment", "Friction force times the shoe height.", "kN*m", "M_f"),
        ),
        formulas=(
            "F_f = μ·N",
            "F_a = F_f·|Δ_a|/√(Δ_a² + Δ_l²), F_l = F_f·|Δ_l|/√(Δ_a² + Δ_l²)",
            "M_f = F_f·h",
        ),
        assumptions=(
            "The pipe actually slides, so the full friction force develops.",
            "One coefficient for all directions; static and sliding friction are not distinguished.",
            "The support load is the operating load; it changes if the pipe lifts or bears harder when hot.",
        ),
        limitations=(
            "Friction is not a reliable restraint: do not count on it to resist wind, seismic or surge loads.",
            "If the pipe is stiff and the movement small, the force needed to deflect the pipe can be less "
            "than μ·N and the pipe does not slide; a pipe stress model with friction is needed for that.",
            "For several lines on one pipe rack the friction forces do not all act at once or in one direction; "
            "the usual reduction for the rack design is a structural design decision not made here.",
            "The typical coefficients quoted are from memory; use the slide plate maker's value where given.",
        ),
        sources=(COULOMB, TYPICAL_VALUES),
        related=("mechanical/P-704", "mechanical/P-601", "mechanical/P-709"),
        formula=_formula,
    )
)
