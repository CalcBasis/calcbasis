"""mechanical/V-1311 — MAWP of a whole vessel from its components, with static head deducted."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1311"

UG98 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-98 (maximum allowable working pressure)",
    license_status="method_cited",
    note="The MAWP of a vessel is the gauge pressure at the top of the vessel in its operating position, and is the "
    "smallest of the values found for the parts after each has been adjusted for the difference in static "
    "head between that part and the top. Checked on 2026-12-22 against 46 CFR 54.10-5, the United States "
    "regulation that reproduces UG-98; the code itself was not read.",
)


def _formula(v, ctx):
    rows = v["components"]
    at_top = [row["component_mawp"] - row["static_head"] / 1e3 for row in rows]
    lowest = min(at_top)
    limiting = at_top.index(lowest) + 1
    others = sorted(at_top)
    out = {
        "vessel_mawp": lowest,
        "limiting_component": float(limiting),
        "margin_to_next": (others[1] - lowest) if len(others) > 1 else 0.0,
    }
    ctx.warn(
        "limiting_component",
        f"Row {limiting} of the list limits the vessel: its MAWP less its static head is {lowest:.4g} MPa.",
    )
    if lowest <= 0.0:
        ctx.warn("no_pressure_capacity", "The static head uses up the whole MAWP of the limiting component.")
    if v["design_pressure"] is not None:
        out["design_margin"] = lowest / v["design_pressure"] - 1.0
        if lowest < v["design_pressure"]:
            ctx.warn(
                "below_design_pressure",
                f"The vessel MAWP ({lowest:.4g} MPa) is below the design pressure ({v['design_pressure']:g} MPa).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vessel MAWP from its components, static head deducted",
        version="1.0.0",
        summary=(
            "Maximum allowable working pressure of a whole vessel at its top: the smallest component MAWP "
            "after the liquid static head at each component is deducted, with the component that limits the "
            "vessel and the margin to the next one."
        ),
        keywords=(
            "vessel MAWP",
            "limiting component",
            "static head deduction",
            "maximum allowable working pressure",
            "UG-98",
            "MAWP summary",
            "整台容器最高允许工作压力",
            "限制元件",
            "扣除液柱",
            "最大允许工作压力汇总",
        ),
        inputs=(
            Param(
                "components",
                "Pressure parts of the vessel: shells, heads, cones, nozzles, flanges.",
                kind="table",
                fields=(
                    Param(
                        "component_mawp",
                        "MAWP of the component at its own location (mechanical/V-1309, or the flange rating).",
                        unit="MPa",
                        hard_min=0.0,
                    ),
                    Param(
                        "static_head",
                        "Liquid static head at the component in operation (mechanical/V-1002); 0 for gas or "
                        "for parts at the top.",
                        unit="kPa",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
            Param(
                "design_pressure",
                "Design pressure at the top of the vessel (optional; gives the margin).",
                unit="MPa",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("vessel_mawp", "MAWP of the vessel at its top.", "MPa", "MAWP"),
            Output("limiting_component", "Row number of the component that limits the vessel.", "1", "i"),
            Output("margin_to_next", "Pressure by which the next weakest component is stronger.", "MPa", "ΔP"),
            Output("design_margin", "MAWP over design pressure, less 1 (with the design pressure).", "1", "MAWP/P − 1"),
        ),
        formulas=("MAWP = min(MAWP_i − p_h,i)",),
        assumptions=(
            "All component MAWPs are for the same condition (corroded and at design temperature, or new and "
            "cold) and the static heads for the same liquid level.",
        ),
        limitations=(
            "The component MAWPs are inputs; external loads, supports and the test condition are not considered.",
        ),
        sources=(UG98,),
        related=("mechanical/V-1309", "mechanical/V-1310", "mechanical/V-1002", "mechanical/V-1301"),
        formula=_formula,
    )
)
