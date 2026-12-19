"""mechanical/G-5307 — GB 50017 position and stiffness of longitudinal web stiffeners."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5307"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.3.6, items 2 and 5",
    note="A longitudinal stiffener sits h_c/2.5 to h_c/2 from the compression edge of the effective web depth. "
    "Its second moment of area: I_y ≥ 1.5·h_0·t_w³ for a/h_0 ≤ 0.85, and I_y ≥ (2.5 − 0.45·a/h_0)·(a/h_0)²·h_0·t_w³ "
    "for a/h_0 > 0.85. Method cited; text not reproduced. Checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-19.",
)


def required_inertia(web_depth: float, web_thickness: float, spacing: float) -> float:
    """Minimum I_y of a longitudinal stiffener, expressions (6.3.6-4) and (6.3.6-5)."""
    ratio = spacing / web_depth
    factor = 1.5 if ratio <= 0.85 else (2.5 - 0.45 * ratio) * ratio**2
    return factor * web_depth * web_thickness**3


def _formula(v, ctx):
    h0, tw, a = v["web_depth"], v["web_thickness"], v["stiffener_spacing"]
    hc = v["compression_depth"] if v["compression_depth"] is not None else h0 / 2.0
    out = {
        "required_inertia": required_inertia(h0, tw, a),
        "minimum_distance": hc / 2.5,
        "maximum_distance": hc / 2.0,
        "aspect_ratio": a / h0,
    }
    h1 = v["stiffener_distance"]
    if h1 is not None and not out["minimum_distance"] * (1 - 1e-9) <= h1 <= out["maximum_distance"] * (1 + 1e-9):
        ctx.warn(
            "position_outside_range",
            f"The stiffener is {h1:.0f} mm from the compression edge; it should be between "
            f"{out['minimum_distance']:.0f} and {out['maximum_distance']:.0f} mm.",
        )
    if v["stiffener_inertia"] is not None:
        out["inertia_utilization"] = out["required_inertia"] / v["stiffener_inertia"]
        if out["inertia_utilization"] > 1.0:
            ctx.warn(
                "inertia_too_small",
                f"I_y = {v['stiffener_inertia']:.3g} mm⁴ is below the {out['required_inertia']:.3g} mm⁴ needed.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Position and stiffness of longitudinal web stiffeners (GB 50017)",
        version="1.0.0",
        summary=(
            "Detailing rules for a longitudinal stiffener on a beam web that also has transverse stiffeners, "
            "GB 50017 clause 6.3.6: placed h_c/2.5 to h_c/2 from the compression edge, with a second moment of "
            "area of at least 1.5·h_0·t_w³ for a/h_0 ≤ 0.85 and (2.5 − 0.45·a/h_0)·(a/h_0)²·h_0·t_w³ beyond."
        ),
        keywords=(
            "GB 50017 longitudinal stiffener",
            "longitudinal web stiffener inertia",
            "longitudinal stiffener position",
            "plate girder longitudinal stiffener",
            "纵向加劲肋",
            "纵向加劲肋惯性矩",
            "纵向加劲肋位置",
            "腹板纵向加劲肋",
        ),
        inputs=(
            Param(
                "web_depth",
                "Effective depth of the web; the web depth for a welded beam.",
                unit="mm",
                symbol="h_0",
                **_POS,
            ),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("stiffener_spacing", "Spacing of the transverse stiffeners.", unit="mm", symbol="a", **_POS),
            Param(
                "compression_depth",
                "Depth of the web in bending compression. Leave out for a doubly symmetric section, where it is h_0/2.",
                unit="mm",
                symbol="h_c",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_distance",
                "Distance from the longitudinal stiffener to the compression edge of the effective web depth.",
                unit="mm",
                symbol="h_1",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_inertia",
                "Second moment of area of the longitudinal stiffener: about the web centre line for a pair, "
                "about the web face it is attached to for a stiffener on one side.",
                unit="mm**4",
                symbol="I_y",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "required_inertia", "Minimum second moment of area of the longitudinal stiffener.", "mm**4", "I_y,min"
            ),
            Output("minimum_distance", "Smallest distance from the compression edge, h_c/2.5.", "mm", "h_1,min"),
            Output("maximum_distance", "Largest distance from the compression edge, h_c/2.", "mm", "h_1,max"),
            Output("inertia_utilization", "Required divided by provided second moment of area.", "1", "I_y,min/I_y"),
            Output("aspect_ratio", "Transverse stiffener spacing over web depth.", "1", "a/h_0", intermediate=True),
        ),
        formulas=(
            "a/h_0 ≤ 0.85: I_y ≥ 1.5·h_0·t_w³",
            "a/h_0 > 0.85: I_y ≥ (2.5 − 0.45·a/h_0)·(a/h_0)²·h_0·t_w³",
            "h_c/2.5 ≤ h_1 ≤ h_c/2",
        ),
        assumptions=("For a doubly symmetric section the compression depth is half the effective web depth.",),
        limitations=(
            "Whether a longitudinal stiffener is needed (clause 6.3.2) and the stability of the panels it "
            "forms (clause 6.3.4) are not checked here.",
            "The transverse stiffeners of such a web also need I_z ≥ 3·h_0·t_w³; see G-5306.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-5306", "mechanical/G-5309"),
        formula=_formula,
    )
)
