"""mechanical/J-2303 — infill or partition wall of aerated concrete blocks under wind and earthquake (JGJ/T 17)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import jgj17, missing, on_line

CALC_ID = "mechanical/J-2303"


_PANEL = (  # Appendix D: height over length, factor on l² (horizontal moment), factor on H² (vertical moment)
    (0.5, 0.0087, 0.0996),
    (0.6, 0.0140, 0.0864),
    (0.7, 0.0205, 0.0737),
    (0.8, 0.0279, 0.0621),
    (0.9, 0.0356, 0.0520),
    (1.0, 0.0435, 0.0435),
    (1.1, 0.0512, 0.0363),
    (1.2, 0.0586, 0.0304),
    (1.3, 0.0655, 0.0256),
    (1.4, 0.0719, 0.0216),
    (1.5, 0.0778, 0.0183),
    (1.6, 0.0831, 0.0156),
    (1.7, 0.0880, 0.0133),
    (1.8, 0.0923, 0.0115),
    (1.9, 0.0962, 0.0100),
    (2.0, 0.0996, 0.0087),
)
_STATE = {"parapet": 2.0, "flexible": 1.2, "other": 1.0}
_SLENDER = ((0.04, 8.0), (0.08, 6.0), (0.16, 4.0), (0.32, 2.0))  # Table 5.3.6: α_max and the limit of H/h


def _formula(v, ctx):
    high, thick, support, out = v["height"], v["thickness"] / 1000.0, v["support"], {}
    if support == "four_edges":
        if v["length"] is None:
            raise missing(CALC_ID, "a panel on four edges needs its length.", "Give length.")
        shape = high / v["length"]
        if shape < 0.5 * (1.0 - 1e-9):
            factor = 0.125
            ctx.warn(
                "long_panel", "The panel is over twice as long as high. It is taken as a strip from floor to floor."
            )
        else:
            if shape > 2.0 * (1.0 + 1e-9):
                ctx.warn(
                    "high_panel", "The panel is over twice as high as long. The factors for a ratio of 2 are used."
                )
            factor = on_line([(row[0], row[2]) for row in _PANEL], shape)
            out["horizontal_factor"] = on_line([(row[0], row[1]) for row in _PANEL], shape)
        out["moment_factor"] = factor
    else:
        factor = 0.5 if support == "cantilever" else 0.125
    wind = 0.9 * 1.5 * v["gust_factor"] * v["shape_factor"] * v["height_factor"] * v["basic_pressure"]
    seismic = 1.3 * _STATE[v["connection"]] * (1.0 + v["level"]) * v["seismic_coefficient"] * v["wall_weight"]
    if wind <= 0.0 and seismic <= 0.0:
        raise missing(CALC_ID, "there is neither wind nor earthquake.", "Give basic_pressure or seismic_coefficient.")
    axial = v["wall_weight"] * high * (1.0 if support == "cantilever" else 0.5)
    capacity = (1000.0 * v["bed_strength"] + axial / thick) * thick**2 / 6.0
    moments = [factor * load * high**2 for load in (wind, seismic)]
    if support == "cantilever" and v["seismic_coefficient"] > 0.0:
        limit = next((value for most, value in _SLENDER if v["seismic_coefficient"] <= most * (1.0 + 1e-9)), 2.0)
        if high / thick <= limit:
            ctx.warn("check_not_needed", f"H/h is not above {limit:g}, where 5.3.6 asks for no seismic check.")
    out |= {
        "utilization": max(moments) / capacity,
        "wind_utilization": moments[0] / capacity,
        "seismic_utilization": moments[1] / capacity,
        "wind_load": wind,
        "seismic_load": seismic,
        "wind_moment": moments[0],
        "seismic_moment": moments[1],
        "moment_capacity": capacity,
        "axial_force": axial,
    }
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The bending is above what the bed joint carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Infill or partition wall of aerated concrete blocks under wind and earthquake (JGJ/T 17)",
        version="1.0.0",
        summary="Bending across a wall of aerated concrete blocks that carries only its own weight, from wind and from the earthquake on its own mass, against the bending strength of the bed joints.",
        keywords=(
            "autoclaved aerated concrete",
            "infill wall",
            "partition",
            "parapet",
            "out-of-plane",
            "wind",
            "earthquake",
            "加气混凝土",
            "填充墙",
            "自承重墙",
            "女儿墙",
            "平面外",
            "JGJ/T 17",
            "masonry",
        ),
        inputs=(
            Param(
                "support",
                "four_edges: panel held on all sides. top_and_bottom: strip that spans from floor to floor. cantilever: parapet or balustrade held at the foot.",
                kind="choice",
                choices=("four_edges", "top_and_bottom", "cantilever"),
            ),
            Param("height", "Height of the wall.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the wall between its side supports. Needed for four_edges.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bed_strength",
                "Design bending strength along the bed joint, JGJ/T 17, Table 3.3.2-3 (its commentary derives 0.06 MPa for ordinary mortar M5 and 0.07 MPa for AAC mortar).",
                unit="MPa",
                symbol="f_tm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_weight",
                "Characteristic weight of the wall with its render, for each square metre.",
                unit="kPa",
                symbol="g_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "basic_pressure",
                "Basic wind pressure.",
                unit="kPa",
                symbol="w_0",
                required=False,
                default=0.0,
                default_reason="no wind",
                hard_min=0.0,
            ),
            Param(
                "gust_factor",
                "Gust factor β_gz at this height (GB 50009).",
                symbol="β_gz",
                required=False,
                default=1.0,
                default_reason="no gust factor given",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shape_factor",
                "Shape factor μ_s of the wind, with the inner pressure (GB 50009).",
                symbol="μ_s",
                required=False,
                default=1.0,
                default_reason="no factor given",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height_factor",
                "Factor μ_z for the height above ground (GB 50009).",
                symbol="μ_z",
                required=False,
                default=1.0,
                default_reason="10 m above open ground",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "seismic_coefficient",
                "Largest seismic coefficient α_max of the frequent earthquake (GB/T 50011): 0.04, 0.08, 0.16, 0.32 for intensity 6 to 9.",
                symbol="α_max",
                required=False,
                default=0.0,
                default_reason="no earthquake",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "connection",
                "parapet: 2.0. flexible: wall tied with soft joints, 1.2. other: 1.0.",
                kind="choice",
                choices=("parapet", "flexible", "other"),
                required=False,
                default="other",
                default_reason="stiff joints",
            ),
            Param(
                "level",
                "Height of the wall in the building over the height of the building.",
                symbol="z/H_b",
                required=False,
                default=1.0,
                default_reason="top storey, the worst place",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Larger of both utilizations. Safe up to 1.", "1", "u"),
            Output("wind_utilization", "Bending from wind over the bending that the joint carries.", "1", "u_w"),
            Output("seismic_utilization", "The same for the earthquake.", "1", "u_E"),
            Output("wind_load", "Design wind load.", "kPa", "w"),
            Output("seismic_load", "Design load of the earthquake on the mass of the wall.", "kPa", "g_Eh"),
            Output("wind_moment", "Vertical moment from wind for each metre.", "kN*m/m", "M_w"),
            Output("seismic_moment", "Vertical moment from the earthquake for each metre.", "kN*m/m", "M_E"),
            Output(
                "moment_capacity",
                "Moment that the bed joint carries for each metre, with the weight above it.",
                "kN*m/m",
                "M_u",
            ),
            Output("moment_factor", "Factor for the vertical moment of a panel.", "1", "α_y"),
            Output("horizontal_factor", "Factor for the horizontal moment of a panel, on l².", "1", "α_x"),
            Output("axial_force", "Weight above the checked section for each metre.", "kN/m", "N"),
        ),
        formulas=(
            "w = 0.9·1.5·β_gz·μ_s·μ_z·w_0",
            "g_Eh = 1.3·ζ_1·ζ_2·α_max·g_k, ζ_2 = 1 + z/H_b",
            "panel: M = α_y·q·H², strip: M = q·H²/8, cantilever: M = q·H²/2",
            "M/W - N/A ≤ f_tm, W = h²/6 and A = h for each metre",
            "M_u = (f_tm + N/A)·W, N = g_k·H/2 at mid-height, g_k·H at the foot",
        ),
        assumptions=(
            "The weight counts with a factor of 1.0, because it helps.",
            "The panel is hinged at its edges and has no openings.",
            "Wind and earthquake do not act together.",
        ),
        limitations=(
            "Follows JGJ/T 17-2020, with the factor 1.5 for wind and 0.9 for walls that carry only themselves.",
            "Only the bed joints are checked. The horizontal moment is α_x·q·l²; check it against the strength across the head joints.",
            "A gap at the top makes a panel with three held sides or a cantilever; do not use four_edges for it.",
            "Appendix D gives the factors without a length. The printed values are those of a hinged plate with α_x on l² and α_y on H².",
        ),
        sources=(
            jgj17(
                "5.3.2 to 5.3.6, Appendix D",
                "Equations 5.3.2-1 to 5.3.4-2, the table of slenderness and the table of moment factors.",
            ),
        ),
        related=(
            "mechanical/J-2007",
            "mechanical/J-2405",
        ),
        formula=_formula,
    )
)
