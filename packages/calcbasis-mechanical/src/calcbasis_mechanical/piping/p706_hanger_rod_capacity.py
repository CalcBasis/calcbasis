"""mechanical/P-706 — load capacity of a threaded hanger rod (allowable stress on the thread root area)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-706"

INCH = 25.4
# Unified coarse thread: nominal diameter (in), threads per inch. 2 1/4 and larger use the 4.5 and 4 thread series.
UNC = {
    "3/8": (0.375, 16.0),
    "1/2": (0.5, 13.0),
    "5/8": (0.625, 11.0),
    "3/4": (0.75, 10.0),
    "7/8": (0.875, 9.0),
    "1": (1.0, 8.0),
    "1 1/8": (1.125, 7.0),
    "1 1/4": (1.25, 7.0),
    "1 1/2": (1.5, 6.0),
    "1 3/4": (1.75, 5.0),
    "2": (2.0, 4.5),
    "2 1/4": (2.25, 4.5),
    "2 1/2": (2.5, 4.0),
}
# ISO metric coarse thread: nominal diameter and pitch, mm.
METRIC = {
    "M10": (10.0, 1.5),
    "M12": (12.0, 1.75),
    "M16": (16.0, 2.0),
    "M20": (20.0, 2.5),
    "M24": (24.0, 3.0),
    "M30": (30.0, 3.5),
    "M36": (36.0, 4.0),
    "M42": (42.0, 4.5),
    "M48": (48.0, 5.0),
}
SIZES = tuple(UNC) + tuple(METRIC)

ROD_TABLES = Source(
    title="Published hanger rod load tables: Piping Technology & Products, Fig. 128/129 hanger rod (maximum "
    "recommended load at 650 °F and 750 °F); Engineering ToolBox, threaded rods, loads",
    license_status="method_cited",
    note="Both tables are an allowable tensile stress times the root area of the coarse thread. Read on "
    "2026-12-15: the manufacturer's 650 °F loads (730 lb for 3/8 in, 1350 lb for 1/2 in, 5900 lb for 1 in, "
    "9500 lb for 1 1/4 in, 24 600 lb for 2 in, 39 800 lb for 2 1/2 in) equal 10.7 ksi (73.8 MPa) times the root "
    "area computed here to within rounding, and its 750 °F loads are 78 % of those; the Engineering ToolBox "
    "table uses 9 ksi (12 ksi reduced by 25 %) and lists root areas that agree with the ones computed here. "
    "The 10.7 ksi figure is inferred from the table, not quoted from a standard. MSS SP-58, which hanger "
    "catalogues cite for these loads, was not read.",
    url="https://pipingtech.com/?p=22262",
)
THREAD_GEOMETRY = Source(
    title="Thread root (minor diameter) area of unified and ISO metric threads",
    license_status="public_domain",
    note="Unified: A_r = π/4·(D − 1.3/n)² with n threads per inch. ISO metric: A_r = π/4·(d − 1.22687·P)². "
    "Basic profile geometry (ASME B1.1, ISO 68-1 and ISO 724); the root area is smaller than the tensile "
    "stress area used for bolts, which is the convention of hanger rod tables.",
)


def root_area(size: str) -> float:
    """Thread root area in mm²."""
    if size in UNC:
        d, tpi = UNC[size]
        return math.pi / 4.0 * ((d - 1.3 / tpi) * INCH) ** 2
    d, pitch = METRIC[size]
    return math.pi / 4.0 * (d - 1.22687 * pitch) ** 2


def _formula(v, ctx):
    area = root_area(v["rod_size"])
    capacity = v["allowable_stress"] * area
    out = {"root_area": area, "allowable_load": capacity}
    load = v["applied_load"]
    if load is not None:
        out["utilisation"] = load / capacity
        if load > capacity:
            ctx.warn(
                "rod_overloaded",
                f"The load is {load / capacity:.2f} times the allowable load of this rod; use a larger rod or "
                "more hangers.",
            )
    if v["rod_size"] in ("3/8", "M10") and load is None:
        ctx.warn(
            "minimum_rod_size",
            "3/8 in (M10) is the smallest rod normally allowed for pipe hangers, and only for small pipe.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hanger rod load capacity",
        version="1.0.0",
        summary=(
            "Allowable tensile load of a threaded hanger rod as an allowable stress times the root area of "
            "its coarse thread, for unified sizes 3/8 to 2 1/2 in and metric M10 to M48, the basis of the load "
            "tables in pipe hanger catalogues; with the utilisation for a given hanger load."
        ),
        keywords=(
            "hanger rod load",
            "threaded rod capacity",
            "pipe hanger rod size",
            "rod root area",
            "MSS SP-58 rod load",
            "吊杆承载力",
            "吊架拉杆",
            "螺纹吊杆载荷",
        ),
        inputs=(
            Param(
                "rod_size",
                "Nominal rod size: unified coarse thread in inches or ISO metric coarse thread.",
                kind="choice",
                choices=SIZES,
            ),
            Param(
                "allowable_stress",
                "Allowable tensile stress on the root area. Hanger catalogues for carbon steel rod up to 650 °F "
                "(343 °C) correspond to about 73.8 MPa (10.7 ksi), and to 78 % of that at 750 °F (399 °C); older "
                "tables use 62 MPa (9 ksi). No default.",
                unit="MPa",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=250.0,
                range_reason="well above the allowable stress used for hanger rod; check the unit.",
            ),
            Param(
                "applied_load",
                "Load on the rod, including pipe, contents, insulation and, where it governs, hydrotest water.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("allowable_load", "Allowable tensile load of the rod.", "N", "F_allow"),
            Output("root_area", "Root area of the thread.", "mm**2", "A_r"),
            Output("utilisation", "Applied load over allowable load.", "1", "U"),
        ),
        formulas=(
            "A_r = π/4·(D − 1.3/n)²   (unified, n threads per inch)",
            "A_r = π/4·(d − 1.22687·P)²   (ISO metric, pitch P)",
            "F_allow = S·A_r, U = F/F_allow",
        ),
        assumptions=(
            "Straight rod in pure tension; the hanger is free to swing, so the rod carries no bending.",
            "Coarse thread series, cut or rolled, with the full root area effective.",
        ),
        limitations=(
            "Only the rod: clamps, clevises, eye nuts, beam attachments, welds and the structure each have "
            "their own rating and often govern.",
            "No bending from horizontal pipe movement; keep the rod swing within about 4° or use a longer rod "
            "or a roller.",
            "The allowable stress is an input; take it from the governing code or the hanger standard for the "
            "rod material and temperature.",
        ),
        sources=(ROD_TABLES, THREAD_GEOMETRY),
        related=("mechanical/P-704", "mechanical/P-705", "mechanical/P-709", "mechanical/P-701"),
        formula=_formula,
    )
)
