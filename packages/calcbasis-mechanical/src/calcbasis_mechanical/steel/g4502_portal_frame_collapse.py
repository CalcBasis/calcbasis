"""mechanical/G-4502 — plastic collapse of a rectangular portal frame: beam, sway and combined mechanisms."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4502"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

PLASTIC = Source(
    title="Plastic analysis of portal frames by the mechanism method (Baker & Heyman, Plastic Design of Frames; "
    "Neal, The Plastic Methods of Structural Analysis; Horne, Plastic Theory of Structures)",
    license_status="public_domain",
    note="Rectangular single-bay portal of uniform plastic moment M_p with a vertical load V at midspan of the "
    "beam and a horizontal load H at eaves level. Work equations: beam V·L/2 = 4·M_p; sway H·h = 4·M_p (fixed "
    "bases) or 2·M_p (pinned bases); combined H·h + V·L/2 = 6·M_p (fixed) or 4·M_p (pinned).",
)

# base -> hinge moments (in M_p) dissipated in the beam, sway and combined mechanisms
WORK = {"fixed": (4.0, 4.0, 6.0), "pinned": (4.0, 2.0, 4.0)}


def load_factors(base: str, vertical: float, horizontal: float, span: float, height: float, mp: float):
    """Collapse load factor of each mechanism (None when its loads are zero)."""
    beam, sway, combined = WORK[base]
    work_beam, work_sway = vertical * span / 2.0, horizontal * height
    return (
        beam * mp / work_beam if work_beam > 0.0 else None,
        sway * mp / work_sway if work_sway > 0.0 else None,
        combined * mp / (work_beam + work_sway) if work_beam > 0.0 and work_sway > 0.0 else None,
    )


def _formula(v, ctx):
    vertical, horizontal = v["vertical_load"], v["horizontal_load"]
    if vertical == 0.0 and horizontal == 0.0:
        raise CalcError(
            "invalid_value",
            "Both loads are zero.",
            hint="Give the vertical load, the horizontal load, or both.",
        )
    factors = load_factors(v["base"], vertical, horizontal, v["span"], v["height"], v["plastic_moment"])
    names = ("beam", "sway", "combined")
    out = {}
    for name, factor in zip(names, factors, strict=True):
        if factor is not None:
            out[f"{name}_load_factor"] = factor
    governing = min((f, i) for i, f in enumerate(factors) if f is not None)
    out["load_factor"] = governing[0]
    out["governing_mechanism"] = float(governing[1] + 1)
    out["required_plastic_moment"] = v["plastic_moment"] / governing[0]
    if governing[0] < 1.0 - 1e-9:
        ctx.warn(
            "collapse_load_exceeded",
            f"The loads are above the collapse load (load factor {governing[0]:.2f}, {names[governing[1]]} mechanism).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plastic collapse of a rectangular portal frame (beam, sway and combined mechanisms)",
        version="1.0.0",
        summary=(
            "Collapse load factor of a single-bay rectangular portal frame of uniform plastic moment, under a "
            "vertical point load at midspan of the beam and a horizontal load at eaves level, by the mechanism "
            "method. The beam, sway and combined mechanisms are evaluated for fixed or pinned bases; the "
            "smallest load factor governs. Also returns the plastic moment the loads require."
        ),
        keywords=(
            "portal frame plastic analysis",
            "sway mechanism",
            "beam mechanism",
            "combined mechanism",
            "collapse load factor",
            "plastic hinge",
            "mechanism method",
            "门式刚架塑性极限荷载",
            "梁机构",
            "侧移机构",
            "组合机构",
            "塑性铰",
        ),
        inputs=(
            Param(
                "base",
                "fixed: column bases fixed, plastic hinges can form there. pinned: column bases pinned.",
                kind="choice",
                choices=tuple(WORK),
            ),
            Param(
                "plastic_moment",
                "Plastic moment of the section (design value), the same for the beam and both columns.",
                unit="kN*m",
                symbol="M_p",
                **_POS,
            ),
            Param("span", "Span of the beam, between column centre lines.", unit="m", symbol="L", **_POS),
            Param("height", "Height of the columns.", unit="m", symbol="h", **_POS),
            Param(
                "vertical_load",
                "Factored vertical point load at midspan of the beam.",
                unit="kN",
                symbol="V",
                default=0.0,
                default_reason="no vertical load",
                hard_min=0.0,
            ),
            Param(
                "horizontal_load",
                "Factored horizontal point load at eaves level.",
                unit="kN",
                symbol="H",
                default=0.0,
                default_reason="no horizontal load",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "load_factor", "Smallest collapse load factor; 1.0 or more means the frame carries the loads.", "1", "λ"
            ),
            Output("required_plastic_moment", "Plastic moment needed for a load factor of 1.0.", "kN*m", "M_p,req"),
            Output("governing_mechanism", "1 = beam, 2 = sway, 3 = combined.", "1"),
            Output("beam_load_factor", "Load factor of the beam mechanism.", "1", intermediate=True),
            Output("sway_load_factor", "Load factor of the sway mechanism.", "1", intermediate=True),
            Output("combined_load_factor", "Load factor of the combined mechanism.", "1", intermediate=True),
        ),
        formulas=(
            "beam: λ·V·L/2 = 4·M_p",
            "sway: λ·H·h = 4·M_p (fixed bases);  2·M_p (pinned bases)",
            "combined: λ·(H·h + V·L/2) = 6·M_p (fixed bases);  4·M_p (pinned bases)",
            "λ = smallest of the three",
        ),
        assumptions=(
            "Rigid-plastic behaviour; sections can form and rotate at plastic hinges and are braced against "
            "lateral-torsional buckling.",
            "Both loads grow in proportion. The effect of axial force and shear on M_p is neglected.",
        ),
        limitations=(
            "Rectangular frame with a horizontal beam, one bay, point loads only. Pitched-roof portals, "
            "haunches and distributed loads are not covered.",
            "Second-order (P-delta) effects and frame stability are not included.",
        ),
        sources=(PLASTIC,),
        related=("mechanical/G-4501", "mechanical/G-4305", "mechanical/G-3101"),
        formula=_formula,
    )
)
