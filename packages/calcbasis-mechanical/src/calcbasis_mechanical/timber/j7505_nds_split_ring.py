"""mechanical/J-7505 — split ring and shear plate connectors (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_FACTOR, NDS_JOINT_SCOPE, nds2024, scope_error

CALC_ID = "mechanical/J-7505"


_INCH, _POUND = 25.4, 0.0044482216152605
_CAP = {"shear_plate_2_625": 2900.0, "shear_plate_4_bolt_3_4": 4400.0, "shear_plate_4_bolt_7_8": 6000.0}
_STEEL = {"A": 1.18, "B": 1.11, "C": 1.05, "D": 1.0}  # Table 13.2.4
# Table 13.2.3, shank diameters: for C_d = 0.75, for 1.0, and for 1.0 of the small shear plate on wood
_DEPTH = {"A": (3.0, 7.0, 4.0), "B": (3.5, 8.0, 5.0), "C": (4.0, 10.0, 7.0), "D": (4.5, 11.0, 8.0)}
# Table 13.3 in inches: lowest distance, its factor, distance for 1.0. End distances: tension, then compression.
_SMALL = {
    "unloaded": (1.5, 0.88, 1.75),
    "loaded": (1.5, None, 2.75),
    "tension": (2.75, 0.63, 5.5),
    "compression": (2.5, 0.63, 4.0),
    "spacing": 3.5,
    "S_A": (6.75, 6.0, 5.13, 4.25, 3.5),
    "S_B": (3.5, 3.75, 3.88, 4.13, 4.25),
}
_LARGE = {
    "unloaded": (2.5, 0.93, 2.75),
    "loaded": (2.5, None, 3.75),
    "tension": (3.5, 0.63, 7.0),
    "compression": (3.25, 0.63, 5.5),
    "spacing": 5.0,
    "S_A": (9.0, 8.0, 7.0, 6.0, 5.0),
    "S_B": (5.0, 5.25, 5.5, 5.75, 6.0),
}


def _between(name: str, distance: float, low: float, factor: float, full: float) -> float:
    """Geometry factor by linear interpolation; distances in inches."""
    if distance < low * (1.0 - 1e-9):
        raise scope_error(CALC_ID, f"{name} is below the lowest value of {low} in.", "Move the connector.")
    if full <= low * (1.0 + 1e-9):
        return 1.0
    return min(1.0, factor + (1.0 - factor) * (distance - low) / (full - low))


def _depth(v) -> float:
    if v["penetration"] is None:
        return 1.0
    low, full, small = _DEPTH[v["species_group"]]
    if v["connector"] == "shear_plate_2_625":
        full = small if v["side_plate"] == "wood" else low
    if v["penetration"] < low * (1.0 - 1e-9):
        raise scope_error(CALC_ID, f"lag screws must reach {low} diameters into the main member.", "Use longer ones.")
    if full <= low:
        return 1.0
    return min(1.0, 0.75 + 0.25 * (v["penetration"] - low) / (full - low))


def _spacing(table, angle: float, beta: float) -> float:
    """Spacing for a factor of 1 along a line at the angle beta to the grain, in inches, 13.3.2.2."""
    step = min(angle, 60.0) / 15.0
    row = min(int(step), 3)
    along, across = (table[k][row] + (step - row) * (table[k][row + 1] - table[k][row]) for k in ("S_A", "S_B"))
    return along * across / math.hypot(along * math.sin(beta), across * math.cos(beta))


def _geometry(v) -> tuple[float, float, float]:
    """Factors for the parts along and across the grain and the full spacing, 13.3.2."""
    table = _LARGE if "_4" in v["connector"] else _SMALL
    ring, angle = v["connector"].startswith("split"), v["angle"]
    full = _spacing(table, angle, math.radians(v["spacing_angle"]))
    both, along, across = [1.0], [], []
    if v["unloaded_edge"] is not None:
        both.append(_between("unloaded_edge", v["unloaded_edge"] / _INCH, *table["unloaded"]))
    if v["spacing"] is not None:
        both.append(_between("spacing", v["spacing"] / _INCH, table["spacing"], 0.5, full))
    if v["loaded_edge"] is not None and angle > 0.0:
        low, _, wide = table["loaded"]
        across.append(_between("loaded_edge", v["loaded_edge"] / _INCH, low, 0.7 if ring else 0.83, wide))
    if v["end_distance"] is not None:
        end = v["end_distance"] / _INCH
        if angle < 90.0:
            along.append(_between("end_distance", end, *table[v["member"]]))
        if angle > 0.0:
            across.append(_between("end_distance", end, *table["tension"]))
    return min(both + along), min(both + across), full * _INCH


def _hankinson(first: float, second: float, degrees: float) -> float:
    turn = math.radians(degrees)
    return first * second / (first * math.sin(turn) ** 2 + second * math.cos(turn) ** 2)


def _formula(v, ctx):
    kind, cut = v["connector"], v["cut_angle"]
    names = ("unloaded_edge", "loaded_edge", "end_distance", "spacing")
    if cut > 0.0:
        if any(v[name] is not None for name in names):
            raise scope_error(CALC_ID, "the distances are for side grain.", "Give end_grain_factor for a cut end.")
        along = across = v["end_grain_factor"]
        full = 0.0
    else:
        if v["end_grain_factor"] < 1.0:
            raise scope_error(CALC_ID, "end_grain_factor is for a cut end.", "Give cut_angle or the distances.")
        along, across, full = _geometry(v)
    depth = _depth(v)
    plate = _STEEL[v["species_group"]] if v["side_plate"] == "steel" and kind.startswith("shear_plate_4") else 1.0
    cap = _CAP.get(kind, math.inf) * _POUND
    parallel = min(v["parallel_value"] * v["factor"] * depth * plate * along, cap)
    cross = v["cross_value"] * v["factor"] * depth * across
    if cut > 0.0:
        square = 0.6 * cross
        unit = _hankinson(_hankinson(parallel, square, cut), _hankinson(cross, square, cut), v["angle"])
    else:
        unit = _hankinson(parallel, cross, v["angle"])
    unit = min(unit, cap)
    total = v["connectors"] * v["group_factor"] * unit
    if v["force"] > total * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is above the design value of the connectors.")
    return {
        "utilization": v["force"] / total,
        "design_value": total,
        "unit_value": unit,
        "parallel_strength": parallel,
        "cross_strength": cross,
        "parallel_geometry": along,
        "cross_geometry": across,
        "full_spacing": full,
        "depth_factor": depth,
        "plate_factor": plate,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Split ring and shear plate connectors (NDS)",
        version="1.0.0",
        summary="Design value of split ring or shear plate connectors in wood at any angle to the grain, in side grain or a cut end, with the factors for edge, end distance and spacing, lag screws and steel side plates.",
        keywords=(
            "split ring",
            "shear plate",
            "timber connector",
            "geometry factor",
            "end grain",
            "load at an angle to grain",
            "truss joint",
            "lag screw penetration",
            "裂环",
            "剪板",
            "连接件",
            "端距",
            "边距",
            "端部木纹",
            "桁架节点",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "connector",
                "Connector: split ring of 2 1/2 in or 4 in, shear plate of 2 5/8 in, or of 4 in with a bolt of 3/4 in or 7/8 in.",
                kind="choice",
                choices=(
                    "split_ring_2_5",
                    "split_ring_4",
                    "shear_plate_2_625",
                    "shear_plate_4_bolt_3_4",
                    "shear_plate_4_bolt_7_8",
                ),
            ),
            Param(
                "parallel_value",
                "Reference design value along the grain for the group, thickness and faces of the member, Table 13.2A or 13.2B.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_value",
                "Reference design value across the grain from the same line of the table.",
                unit="kN",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "species_group",
                "Group of the wood. A: G from 0.60, B: from 0.49, C: from 0.42, D: below.",
                kind="choice",
                choices=("A", "B", "C", "D"),
            ),
            NDS_FACTOR,
            Param(
                "angle",
                "Side grain: angle between the force and the grain. Cut end: angle between the force and the axis of the cut.",
                unit="deg",
                symbol="θ",
                required=False,
                default=0.0,
                default_reason="force along the grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "cut_angle",
                "Angle between the surface and the grain. 0: side grain. 90: square end.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="side grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "side_plate",
                "Side members of wood or steel.",
                kind="choice",
                choices=("wood", "steel"),
                required=False,
                default="wood",
                default_reason="wood on wood",
            ),
            Param(
                "penetration",
                "Lag screws in place of bolts: penetration into the main member in shank diameters.",
                symbol="p/D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unloaded_edge",
                "Side grain: distance to the edge that the force does not push on.",
                unit="mm",
                symbol="a_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loaded_edge",
                "Side grain: distance to the edge that the force pushes on.",
                unit="mm",
                symbol="a_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_distance",
                "Side grain: distance to the end of the member.",
                unit="mm",
                symbol="a_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "member",
                "Member with the end distance in tension or compression.",
                kind="choice",
                choices=("tension", "compression"),
                required=False,
                default="tension",
                default_reason="the stricter one",
            ),
            Param(
                "spacing",
                "Side grain: distance between connectors, centre to centre.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing_angle",
                "Angle between the line of the connectors and the grain.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="connectors in a row along the grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "end_grain_factor",
                "Cut end: geometry factor from 13.3.3.",
                symbol="C_Δe",
                required=False,
                default=1.0,
                default_reason="full distances",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "connectors",
                "Number of connectors.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one connector",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "group_factor",
                "Group action factor for connectors in a row.",
                symbol="C_g",
                required=False,
                default=1.0,
                default_reason="one connector in a row",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "force",
                "Force on the connection.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("design_value", "Design value of all connectors.", "kN", "N_r"),
            Output("unit_value", "Design value of one connector at this angle.", "kN", "N'"),
            Output("parallel_strength", "Design value along the grain.", "kN", "P'"),
            Output("cross_strength", "Design value across the grain.", "kN", "Q'"),
            Output("parallel_geometry", "Geometry factor for the part along the grain.", "1", "C_Δp"),
            Output("cross_geometry", "Geometry factor for the part across the grain.", "1", "C_Δq"),
            Output(
                "full_spacing", "Spacing in this direction for a geometry factor of 1. 0 for a cut end.", "mm", "S_β"
            ),
            Output("depth_factor", "Factor for the penetration of lag screws.", "1", "C_d"),
            Output("plate_factor", "Factor for steel side plates.", "1", "C_st"),
        ),
        formulas=(
            "P' = P·k_a·C_d·C_st·C_Δp, Q' = Q·k_a·C_d·C_Δq",
            "N' = P'·Q'/(P'·sin²θ + Q'·cos²θ)",
            "cut end: Q_90 = 0.6·Q', P_α = P'·Q_90/(P'·sin²α + Q_90·cos²α), Q_α = Q'·Q_90/(Q'·sin²α + Q_90·cos²α)",
            "cut end: N' = P_α·Q_α/(P_α·sin²θ + Q_α·cos²θ)",
            "S_β = S_A·S_B/√(S_A²·sin²β + S_B²·cos²β)",
            "C_Δ: smallest factor for edges, end and spacing, linear between its lowest distance and the full one",
            "shear plates: P' and N' ≤ 2900 lb (2 5/8 in), 4400 lb (3/4 in bolt), 6000 lb (7/8 in bolt)",
            "N_r = n·C_g·N'",
        ),
        assumptions=(
            "Distances that you leave out are large enough for a factor of 1.",
            "The smallest geometry factor of any connector in the group counts for all of them.",
        ),
        limitations=(
            NDS_JOINT_SCOPE,
            "The tables of reference values are not in this calculation. Between the thicknesses of the table, interpolate P and Q.",
            "The limits for shear plates are ASD values for the steel; for LRFD check the bolt and the plate as steel.",
            "For a cut end the geometry factor comes from 13.3.3 by hand, and the shear in the member needs its own check.",
            "The bolt holes, the net section and tear-out of the wood are not checked.",
        ),
        sources=(
            nds2024(
                "13.2, 13.3, Tables 13.2.3, 13.2.4, 13.3, 13.3.2.2",
                "Adjusted design values, load at an angle to the grain, end grain and geometry factors.",
            ),
        ),
        related=(
            "mechanical/J-7501",
            "mechanical/J-7504",
            "mechanical/J-7506",
            "mechanical/J-6707",
        ),
        formula=_formula,
    )
)
