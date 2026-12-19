"""mechanical/G-6310 — GB 50017 least insertion depth of a column in a socket base."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6310"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.7.10, expressions (12.7.10-1) and (12.7.10-2), Table 12.7.10 and its notes",
    note="Least insertion depth of a steel column in a concrete socket: 1.5·h_c or 1.5·D for solid columns; "
    "for two-limb lattice columns the larger of 0.5·h_c and 1.5·b_c (or D), and not less than 500 mm nor "
    "1/20 of the column length at erection. h_c is the section depth, or for lattice columns the overall "
    "distance over the two limbs; b_c is the limb width along the virtual axis. A limb in tension also "
    "needs d ≥ N/(f_t·S), with f_t the design tensile strength of the fine-aggregate concrete cast in the "
    "socket and S the perimeter of the limb outline, π·(D + 100) for a circular tube limb. Method cited; "
    "text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

TYPES = ("solid_h_or_box", "solid_circular_tube", "lattice_two_limb")


def _formula(v, ctx):
    kind = v["column_type"]
    size = v["section_size"]
    out = {}
    lattice_only = (
        "limb_width",
        "limb_tension",
        "grout_tensile_strength",
        "limb_perimeter",
        "limb_tube_diameter",
        "erection_length",
    )
    if kind != "lattice_two_limb":
        extra = [n for n in lattice_only if v[n] is not None]
        if extra:
            raise CalcError(
                "invalid_value",
                f"{extra[0]} applies to lattice columns only.",
                hint="Leave the limb and erection data out for a solid column.",
            )
        out["table_depth"] = 1.5 * size
        out["minimum_depth"] = out["table_depth"]
    else:
        if v["limb_width"] is None:
            raise CalcError(
                "invalid_value",
                "A lattice column needs the limb width.",
                hint="Enter limb_width: the limb width along the virtual axis, or the limb tube diameter.",
            )
        depths = [max(0.5 * size, 1.5 * v["limb_width"]), 500.0]
        out["table_depth"] = depths[0]
        if v["erection_length"] is not None:
            out["erection_depth"] = v["erection_length"] / 20.0
            depths.append(out["erection_depth"])
        tension = [v[n] is not None for n in ("limb_tension", "grout_tensile_strength")]
        if any(tension):
            if not all(tension):
                raise CalcError(
                    "invalid_value",
                    "The pull-out check data are incomplete.",
                    hint="Enter limb_tension and grout_tensile_strength together.",
                )
            if (v["limb_perimeter"] is None) == (v["limb_tube_diameter"] is None):
                raise CalcError(
                    "invalid_value",
                    "The pull-out check needs the limb perimeter or the limb tube diameter, not both.",
                    hint="Enter limb_perimeter for a rolled or welded limb, or limb_tube_diameter for a tube limb.",
                )
            perimeter = v["limb_perimeter"]
            if perimeter is None:
                perimeter = math.pi * (v["limb_tube_diameter"] + 100.0)
            out["perimeter"] = perimeter
            out["pullout_depth"] = v["limb_tension"] * 1e3 / (v["grout_tensile_strength"] * perimeter)
            depths.append(out["pullout_depth"])
        out["minimum_depth"] = max(depths)
    if v["insertion_depth"] is not None:
        out["utilisation"] = out["minimum_depth"] / v["insertion_depth"]
        if out["utilisation"] > 1.0:
            ctx.warn("insertion_too_shallow", "The insertion depth is less than the depth required.")
    return out


def _opt(name, description, unit, symbol):
    return Param(name, description, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Insertion depth of a socket column base (GB 50017)",
        version="1.0.0",
        summary=(
            "Least depth to which a steel column is set into the socket of a concrete foundation per GB 50017 "
            "clause 12.7.10: the table values for solid and two-limb lattice columns, the erection limits, "
            "and the pull-out check of a lattice limb in tension."
        ),
        keywords=(
            "GB 50017 socket column base depth",
            "column insertion depth foundation cup",
            "lattice column limb pull-out socket",
            "pocket base minimum embedment",
            "插入式柱脚",
            "最小插入深度",
            "杯口基础 钢柱",
            "双肢格构柱 柱脚",
        ),
        inputs=(
            Param(
                "column_type",
                "Solid H or box column, solid circular tube, or two-limb lattice column.",
                kind="choice",
                choices=TYPES,
            ),
            Param(
                "section_size",
                "Section depth (long side) of an H or box column, outside diameter of a tube, or for a lattice "
                "column the overall distance over the two limbs across the virtual axis.",
                unit="mm",
                symbol="h_c",
                **_POS,
            ),
            _opt(
                "limb_width", "Lattice column: limb width along the virtual axis, or limb tube diameter.", "mm", "b_c"
            ),
            _opt("limb_tension", "Lattice column: design tension in a limb.", "kN", "N"),
            _opt("grout_tensile_strength", "Design tensile strength of the concrete cast in the socket.", "MPa", "f_t"),
            _opt("limb_perimeter", "Perimeter of the outline of the limb.", "mm", "S"),
            _opt("limb_tube_diameter", "Outside diameter of a circular tube limb, for S = π·(D + 100).", "mm", "D"),
            _opt("erection_length", "Lattice column: length of the column when it is erected.", "mm", "L"),
            _opt("insertion_depth", "Insertion depth to be checked.", "mm", "d"),
        ),
        outputs=(
            Output("minimum_depth", "Least insertion depth.", "mm", "d_min"),
            Output("table_depth", "Depth from Table 12.7.10.", "mm", "d_t"),
            Output("pullout_depth", "Depth for the tension in a lattice limb.", "mm", "d_N"),
            Output("erection_depth", "One twentieth of the erection length.", "mm", "d_L"),
            Output("utilisation", "Least depth divided by the depth entered.", "1", "u_d"),
            Output("perimeter", "Perimeter used in the pull-out check.", "mm", "S_0", intermediate=True),
        ),
        formulas=(
            "solid: d ≥ 1.5·h_c or 1.5·D",
            "lattice: d ≥ max(0.5·h_c, 1.5·b_c), d ≥ 500 mm, d ≥ L/20",
            "d ≥ N/(f_t·S), S = π·(D + 100) for a tube limb",
        ),
        assumptions=("Lengths in the tube limb perimeter expression are in millimetres, as in the standard.",),
        limitations=(
            "Solid columns are also checked for moment and shear by clause 12.7.9 (G-6309).",
            "The socket walls, the foundation below the column and the detailing of clause 12.7.11 are not checked.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6309", "mechanical/G-6311", "mechanical/G-2406"),
        formula=_formula,
    )
)
