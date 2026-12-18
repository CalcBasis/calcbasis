"""mechanical/G-3409 — longitudinal shear flow at a joint of a built-up beam, q = V·Q/I."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3409"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Shear flow in beams (strength of materials: Jourawski's formula q = V·Q/I)",
    license_status="public_domain",
    note="Equilibrium of the part of the cross-section beyond a longitudinal cut gives the shear force per unit "
    "length of beam on that cut as V·Q/I, where Q is the first moment of the cut-off part about the neutral axis.",
)


def _formula(v, ctx):
    flow = v["shear"] * 1000.0 * v["first_moment"] / v["inertia"]
    out = {"shear_flow": flow}
    lines = v["connector_lines"]
    out["flow_per_line"] = flow / lines
    if v["connector_spacing"] is not None:
        out["force_per_connector"] = flow * v["connector_spacing"] / lines / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear flow between flange and web of a built-up beam",
        version="1.0.0",
        summary=(
            "Longitudinal shear force per unit length that the welds or fasteners of a built-up beam must "
            "transfer, q = V·Q/I. Use it at the joint between a flange and the web of a plate girder, or between "
            "a cover plate and a flange. With a fastener spacing it also gives the force on each fastener."
        ),
        keywords=(
            "shear flow",
            "VQ/I",
            "built-up beam",
            "plate girder",
            "flange to web weld",
            "cover plate",
            "fastener spacing",
            "longitudinal shear",
            "剪力流",
            "翼缘与腹板连接",
            "组合梁",
            "纵向剪力",
            "焊缝受力",
        ),
        inputs=(
            Param("shear", "Shear force in the beam at the section.", unit="kN", symbol="V", hard_min=0.0),
            Param(
                "first_moment",
                "First moment about the neutral axis of the part connected through the joint (for a flange: its "
                "area times the distance from its centroid to the neutral axis).",
                unit="mm**3",
                symbol="Q",
                **_POS,
            ),
            Param(
                "inertia",
                "Second moment of area of the whole section about the neutral axis.",
                unit="mm**4",
                symbol="I",
                **_POS,
            ),
            Param(
                "connector_lines",
                "Number of weld lines or fastener rows that share the joint (2 for fillet welds on both sides of "
                "a web).",
                symbol="n",
                default=1.0,
                default_reason="one line carries the whole shear flow unless you say otherwise",
                hard_min=1.0,
            ),
            Param(
                "connector_spacing",
                "Longitudinal spacing of fasteners or of intermittent weld centres. Optional.",
                unit="mm",
                symbol="s",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("shear_flow", "Longitudinal shear per unit length on the joint.", "N/mm", "q"),
            Output("flow_per_line", "Shear per unit length on each weld line or fastener row.", "N/mm"),
            Output(
                "force_per_connector",
                "Force on one fastener, or on one length of intermittent weld (when the spacing is given).",
                "kN",
            ),
        ),
        formulas=(
            "q = V·Q/I",
            "per line: q/n",
            "per connector: q·s/n",
        ),
        assumptions=(
            "Elastic beam theory; the connected parts act as one section.",
            "The shear is constant over one connector spacing.",
        ),
        limitations=(
            "The strength of the weld or fastener is checked separately.",
            "Local forces from concentrated loads on the flange are not included.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3407", "mechanical/G-1201"),
        formula=_formula,
    )
)
