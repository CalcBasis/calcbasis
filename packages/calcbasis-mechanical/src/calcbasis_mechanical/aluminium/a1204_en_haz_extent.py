"""mechanical/A-1204 — extent of the heat-affected zone in aluminium (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, bad, choice, en1999, outside, positive

CALC_ID = "mechanical/A-1204"
MIG = ((6.0, 20.0), (12.0, 30.0), (25.0, 35.0), (float("inf"), 40.0))  # 6.1.6.3(3)


def _formula(v, ctx):
    thin, mean = v["thinnest"], v["mean_thickness"] or v["thinnest"]
    if mean < thin * (1.0 - EPS):
        raise bad("The mean thickness is below the thinnest part.", "Average the thicknesses of all joined parts.")
    if mean > 1.5 * thin * (1.0 + EPS):
        raise outside(
            CALC_ID,
            "the mean thickness is more than 1.5 times the thinnest part.",
            "The code asks for hardness tests in this case.",
        )
    if v["process"] == "TIG":
        if mean > 6.0 * (1.0 + EPS):
            raise outside(CALC_ID, "the TIG value holds up to 6 mm.", "Use MIG welding or hardness tests.")
        base = 30.0
    else:
        base = next(size for most, size in MIG if mean <= most * (1.0 + EPS))
    warm = max(0.0, v["interpass_temperature"] - 60.0) / 120.0
    heat = 1.0 + (1.5 if v["alloy"] == "7xxx" else 1.0) * warm
    if v["weld"] == "butt":
        paths = 1.0
    else:
        paths = 3.0 / v["heat_paths"]
    extent = base * heat * paths
    out = {"extent": extent, "base_extent": base, "temperature_factor": heat, "path_factor": paths}
    if mean > 12.0 and v["interpass_temperature"] <= 60.0:
        ctx.warn(
            "check_interpass",
            "Above 12 mm the metal may stay hotter than 60 °C between passes unless it is controlled.",
        )
    edge = v["edge_distance"]
    if edge is not None:
        out["least_edge_distance"] = 3.0 * extent
        out["soft_width"] = extent if edge >= 3.0 * extent * (1.0 - EPS) else edge
        if edge < 3.0 * extent * (1.0 - EPS):
            ctx.warn("soft_outstand", "The weld is close to the free edge: the whole outstand counts as soft.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extent of the heat-affected zone in aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Distance from an aluminium weld over which the metal is softened by Eurocode 9, for MIG and TIG welding, "
            "warm multi-pass welds and joints with few heat paths."
        ),
        keywords=(
            "extent of HAZ aluminium Eurocode 9",
            "b haz MIG TIG aluminum",
            "interpass temperature aluminium weld softened width",
            "欧标铝合金 热影响区 范围",
            "EN 1999 MIG TIG 热影响区宽度",
        ),
        inputs=(
            choice("process", "Welding process.", "MIG", "TIG"),
            choice("alloy", "Alloy group: 7xxx, or 6xxx and work-hardened 3xxx and 5xxx.", "6xxx_5xxx_3xxx", "7xxx"),
            choice("weld", "In-line butt weld or fillet weld.", "butt", "fillet"),
            positive("thinnest", "Thickness of the thinnest joined part.", "mm", "t_min"),
            positive(
                "mean_thickness",
                "Mean thickness of all joined parts, if they differ.",
                "mm",
                "t_m",
                required=False,
            ),
            positive(
                "interpass_temperature",
                "Temperature of the metal between passes.",
                "degC",
                "T_1",
                hard_max=120.0,
                default=60.0,
                default_reason="Cooling to 60 °C or less between passes is the base case of the code.",
            ),
            positive(
                "heat_paths",
                "Paths for the heat to flow away from a fillet weld: 3 for a T-joint.",
                "1",
                "n",
                whole=True,
                default=3,
                default_reason="T-joint.",
            ),
            positive(
                "edge_distance",
                "Distance from the edge of the weld to the free edge of the outstand.",
                "mm",
                "e",
                required=False,
            ),
        ),
        outputs=(
            Output("extent", "Extent of the soft zone from the weld.", "mm", "b_haz"),
            Output("soft_width", "Width that counts as soft towards the free edge.", "mm", "b_s"),
            Output("least_edge_distance", "Edge distance from which the zone does not spread.", "mm", "e_min"),
            Output("base_extent", "Extent for metal kept at 60 °C or less.", "mm", "b_0", intermediate=True),
            Output("temperature_factor", "Factor for warm metal between passes.", "1", "α_2", intermediate=True),
            Output("path_factor", "Factor for the number of heat paths.", "1", "k_n", intermediate=True),
        ),
        formulas=(
            "MIG: b_0 = 20, 30, 35, 40 mm for t ≤ 6, 12, 25 mm and above; TIG: 30 mm, t ≤ 6 mm",
            "t = t_m ≤ 1.5·t_min",
            "α_2 = 1 + k·(T_1 − 60)/120 ≥ 1, k = 1.5 for 7xxx alloys, otherwise 1",
            "k_n = 3/n (fillet), 1 (butt)",
            "b_haz = α_2·k_n·b_0, e_min = 3·b_haz, b_s = e for e < e_min",
        ),
        assumptions=(
            "Measured from the centre line of a butt weld, and from the corner of the joined surfaces of a fillet weld.",
        ),
        limitations=(
            EN_NOTE,
            "For alloys in temper O there is no soft zone.",
            "Welds close to each other share one zone: take the outer edges of the zones together.",
        ),
        sources=(en1999("6.1.6.3", "Extent of the soft zone and its corrections."),),
        related=("mechanical/A-1203", "mechanical/A-1208", "mechanical/A-1202"),
        formula=_formula,
    )
)
