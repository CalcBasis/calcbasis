"""mechanical/G-5306 — GB 50017 spacing and size of transverse web stiffeners."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5306"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.3.6, items 2 to 5 and 7",
    note="Spacing of transverse stiffeners between 0.5·h_0 and 2·h_0 (2.5·h_0 without local compression and "
    "h_0/t_w ≤ 100); outstand b_s ≥ h_0/30 + 40 mm for plate stiffeners in pairs, 1.2 times that on one side; "
    "thickness t_s ≥ b_s/15 for load-bearing and b_s/19 for other stiffeners; I_z ≥ 3·h_0·t_w³ where there are "
    "longitudinal stiffeners as well. Method cited; text not reproduced. Checked against a public online copy "
    "of the text of GB 50017-2017 on 2026-12-19.",
)


def stiffener_inertia(outstand: float, thickness: float, web_thickness: float, pairs: bool) -> float:
    """Second moment of area per 6.3.6 item 7: about the web centre line for pairs, about the web face otherwise."""
    if pairs:
        return thickness * (2.0 * outstand + web_thickness) ** 3 / 12.0
    return thickness * outstand**3 / 3.0


def _formula(v, ctx):
    h0, tw = v["web_depth"], v["web_thickness"]
    a, bs, ts = v["stiffener_spacing"], v["stiffener_outstand"], v["stiffener_thickness"]
    pairs = v["arrangement"] == "pairs"
    ratio = 15.0 if v["duty"] == "load_bearing" else 19.0
    wide_spacing = v["local_compression"] == "no" and h0 / tw <= 100.0
    out = {
        "minimum_outstand": (h0 / 30.0 + 40.0) * (1.0 if pairs else 1.2),
        "minimum_spacing": 0.5 * h0,
        "maximum_spacing": (2.5 if wide_spacing else 2.0) * h0,
        "required_inertia": 3.0 * h0 * tw**3,
    }
    out["minimum_thickness"] = (bs if bs is not None else out["minimum_outstand"]) / ratio
    if a is not None and not out["minimum_spacing"] <= a <= out["maximum_spacing"]:
        ctx.warn(
            "spacing_outside_limits",
            f"The spacing of {a:.0f} mm is outside the range {out['minimum_spacing']:.0f} to "
            f"{out['maximum_spacing']:.0f} mm.",
        )
    if (bs is None) != (ts is None):
        raise CalcError(
            "invalid_value",
            "Give both the outstand and the thickness of the stiffener, or neither.",
            hint="Enter stiffener_outstand and stiffener_thickness together to check a stiffener, or leave "
            "both out for the minimum dimensions.",
        )
    if bs is not None:
        out["provided_inertia"] = stiffener_inertia(bs, ts, tw, pairs)
        out["outstand_utilization"] = out["minimum_outstand"] / bs
        out["thickness_utilization"] = out["minimum_thickness"] / ts
        if out["outstand_utilization"] > 1.0 if pairs else out["outstand_utilization"] >= 1.0:
            ctx.warn(
                "outstand_too_small",
                f"The outstand of {bs:.0f} mm is less than the {out['minimum_outstand']:.0f} mm needed.",
            )
        if out["thickness_utilization"] > 1.0:
            ctx.warn(
                "stiffener_too_thin",
                f"The thickness of {ts:.0f} mm is less than b_s/{ratio:.0f} = {out['minimum_thickness']:.1f} mm.",
            )
        if v["longitudinal_stiffeners"] == "yes":
            out["inertia_utilization"] = out["required_inertia"] / out["provided_inertia"]
            if out["inertia_utilization"] > 1.0:
                ctx.warn(
                    "inertia_too_small",
                    f"I_z = {out['provided_inertia']:.3g} mm⁴ is below 3·h_0·t_w³ = {out['required_inertia']:.3g} mm⁴.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spacing and size of transverse web stiffeners (GB 50017)",
        version="1.0.0",
        summary=(
            "Detailing rules for the transverse stiffeners of a welded beam web, GB 50017 clause 6.3.6: "
            "spacing between 0.5·h_0 and 2·h_0, outstand at least h_0/30 + 40 mm, thickness at least b_s/15 "
            "or b_s/19, and a second moment of area of at least 3·h_0·t_w³ when the web also has longitudinal "
            "stiffeners. Returns the limits and, when a stiffener is given, how it compares with them."
        ),
        keywords=(
            "GB 50017 transverse stiffener",
            "web stiffener spacing",
            "stiffener outstand h0/30+40",
            "stiffener thickness bs/15",
            "intermediate stiffener size",
            "横向加劲肋尺寸",
            "加劲肋间距",
            "加劲肋外伸宽度",
            "加劲肋厚度",
            "加劲肋惯性矩",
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
            Param(
                "arrangement",
                "Stiffeners in pairs on both sides of the web, or on one side only. Bearing stiffeners and "
                "the stiffeners of heavy-duty crane girders are not to be placed on one side only.",
                kind="choice",
                choices=("pairs", "one_side"),
            ),
            Param(
                "duty",
                "load_bearing for stiffeners that carry a load or reaction, non_bearing for stiffeners that "
                "only hold the web.",
                kind="choice",
                choices=("load_bearing", "non_bearing"),
            ),
            Param(
                "local_compression",
                "Whether the web carries local compressive stress from loads on the flange (yes or no).",
                kind="choice",
                choices=("yes", "no"),
            ),
            Param(
                "longitudinal_stiffeners",
                "Whether the web has longitudinal stiffeners as well (yes or no).",
                kind="choice",
                choices=("yes", "no"),
            ),
            Param(
                "stiffener_spacing",
                "Spacing of the transverse stiffeners.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_outstand",
                "Outstand of the plate stiffener from the web face.",
                unit="mm",
                symbol="b_s",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_thickness",
                "Thickness of the plate stiffener.",
                unit="mm",
                symbol="t_s",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("minimum_outstand", "Smallest outstand of the stiffener.", "mm", "b_s,min"),
            Output(
                "minimum_thickness",
                "Smallest thickness, for the outstand given or else for the smallest outstand.",
                "mm",
                "t_s,min",
            ),
            Output("minimum_spacing", "Smallest spacing of transverse stiffeners.", "mm", "a_min"),
            Output("maximum_spacing", "Largest spacing of transverse stiffeners.", "mm", "a_max"),
            Output(
                "required_inertia",
                "Second moment of area needed when the web also has longitudinal stiffeners.",
                "mm**4",
                "I_z,min",
            ),
            Output("provided_inertia", "Second moment of area of the stiffener given.", "mm**4", "I_z"),
            Output("outstand_utilization", "Smallest outstand divided by the outstand given.", "1", "b_s,min/b_s"),
            Output("thickness_utilization", "Smallest thickness divided by the thickness given.", "1", "t_s,min/t_s"),
            Output(
                "inertia_utilization",
                "Required divided by provided second moment of area, with longitudinal stiffeners.",
                "1",
                "I_z,min/I_z",
            ),
        ),
        formulas=(
            "0.5·h_0 ≤ a ≤ 2·h_0 (2.5·h_0 without local compression and h_0/t_w ≤ 100)",
            "b_s ≥ h_0/30 + 40 mm (pairs); more than 1.2 times that on one side",
            "t_s ≥ b_s/15 (load-bearing) or b_s/19 (non-bearing)",
            "I_z ≥ 3·h_0·t_w³ (with longitudinal stiffeners)",
            "I_z = t_s·(2·b_s + t_w)³/12 (pairs, about the web centre line); I_z = t_s·b_s³/3 (one side, about the web face)",
        ),
        assumptions=(
            "Plate (flat) stiffeners. A stiffener of a rolled section needs at least the second moment of "
            "area of the corresponding plate stiffener.",
        ),
        limitations=(
            "These are detailing rules; the stability of the web panels (clause 6.3.3) and the strut check "
            "of bearing stiffeners (clause 6.3.7) are separate.",
            "Short stiffeners between the compression flange and a longitudinal stiffener are not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-5307", "mechanical/G-5305", "mechanical/G-5208"),
        formula=_formula,
    )
)
