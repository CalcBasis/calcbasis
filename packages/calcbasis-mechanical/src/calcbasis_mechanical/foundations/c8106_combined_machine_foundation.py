"""mechanical/C-8106 — Two or three machines on one base slab: is the foundation rigid? (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive
from ._mass import between

CALC_ID = "mechanical/C-8106"
SCOPE = "Follows GB 50040-2020, 5.2.6 and 5.2.7: two or three reciprocating machines of the same kind."
# Table 5.2.6: smallest thickness over gap against the compression coefficient C_z in kN/m³
C_Z = (18000.0, 20000.0, 30000.0, 40000.0, 50000.0, 60000.0, 70000.0, 80000.0)
RATIO = {
    "vertical": (0.236, 0.242, 0.268, 0.288, 0.303, 0.311, 0.323, 0.330),
    "horizontal_in_line": (0.198, 0.201, 0.222, 0.238, 0.251, 0.262, 0.270, 0.278),
    "horizontal_side_by_side": (0.175, 0.177, 0.186, 0.192, 0.196, 0.198, 0.199, 0.200),
}


def _formula(v, ctx):
    c, slab, gap, high = v["ground_coefficient"], v["slab_thickness"], v["gap"], v["total_height"]
    if slab > high * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the slab is thicker than the whole foundation.",
            hint="total_height goes from the underside of the slab to the top of the blocks.",
        )
    if c > C_Z[-1] * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the table ends at 80000 kN/m³.", hint="Calculate the slab as a flexible one."
        )
    if c < C_Z[0] * (1.0 - 1e-9):
        ctx.warn("soft_ground", "The table starts at 18000 kN/m³. Its first value is used, which is on the safe side.")
    need = between(c, C_Z, RATIO[v["arrangement"]])
    least = max(need * gap, 0.6, 0.15 * high)
    omega = 2.0 * math.pi * v["speed"] / 60.0
    limit = 1.3 * 2.0 * math.pi * v["single_frequency"]
    result = {
        "needed_thickness": least,
        "needed_ratio": need,
        "ratio": slab / gap,
        "height_ratio": slab / high,
        "thickness_utilization": 100.0 * least / slab,
        "highest_speed": 60.0 * limit / (2.0 * math.pi),
        "speed_utilization": 100.0 * omega / limit,
    }
    if slab < least * (1.0 - 1e-9):
        ctx.warn(
            "slab_too_thin",
            f"The slab needs {least:.4g} m to count as rigid. With {slab:.4g} m the foundation is not one rigid block.",
        )
    if omega > limit * (1.0 + 1e-9):
        ctx.warn(
            "speed_too_high",
            f"The machine runs at {v['speed']:.4g} r/min. Up to {result['highest_speed']:.4g} r/min the foundation counts as rigid.",
        )
    rows = v["vibrations"]
    if rows:
        result["total_displacement"] = math.sqrt(sum(r["displacement"] ** 2 for r in rows))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Two or three machines on one base slab: is the foundation rigid? (GB 50040)",
        version="1.0.0",
        summary="Checks if a combined foundation for two or three reciprocating machines of the same kind may be calculated as one rigid block, from the thickness of the base slab, the gap and the frequency, and adds up the vibration of the machines, to GB 50040-2020, 5.2.6 and 5.2.7.",
        keywords=(
            "两台压缩机放在一块底板上",
            "two compressors on one slab",
            "combined foundation",
            "several machines",
            "common base slab",
            "compressor foundation",
            "rigid block",
            "reciprocating machine",
            "slab thickness",
            "联合基础",
            "多台机器",
            "共用底板",
            "往复式机器基础",
            "压缩机基础",
            "刚性基础",
            "底板厚度",
            "刚度界限",
            "振动位移叠加",
            "GB 50040",
        ),
        inputs=(
            Param(
                "arrangement",
                "Direction of the main forces. vertical: vertical forces. horizontal_in_line: horizontal forces along the line from one machine to the next. horizontal_side_by_side: horizontal forces at right angles to that line.",
                kind="choice",
                choices=("vertical", "horizontal_in_line", "horizontal_side_by_side"),
            ),
            positive("ground_coefficient", "Compression coefficient of the ground (GB 50040, 3.4).", "kN/m**3", "C_z"),
            positive("slab_thickness", "Thickness of the common base slab.", "m", "h_d"),
            positive("gap", "Clear distance between two neighbouring blocks.", "m", "L_1"),
            positive(
                "total_height",
                "Height of the foundation from the underside of the slab to the top of the blocks.",
                "m",
                "H_0",
            ),
            positive("speed", "Speed of the machine.", "rpm", "n"),
            positive(
                "single_frequency",
                "Natural frequency of the part of the foundation below one machine: the vertical one for vertical, the first one of the coupled movement for the horizontal kinds.",
                "Hz",
                "f_n",
            ),
            Param(
                "vibrations",
                "Displacements at the checked point, one row for each machine and each harmonic.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(Param("displacement", "Displacement from this force.", unit="um", symbol="u_i", hard_min=0.0),),
            ),
        ),
        outputs=(
            Output("needed_thickness", "Thickness that the slab needs.", "m", "h_min"),
            Output("needed_ratio", "Smallest thickness over gap.", "1", "r_min"),
            Output("ratio", "Thickness over gap.", "1", "r_d"),
            Output("height_ratio", "Thickness over total height, 0.15 or more.", "1", "r_H"),
            Output("thickness_utilization", "Needed over given thickness.", "percent", "η_h"),
            Output("highest_speed", "Highest speed for a rigid block.", "rpm", "n_max"),
            Output("speed_utilization", "Speed over highest speed.", "percent", "η_n"),
            Output("total_displacement", "Displacement of all machines together.", "um", "u"),
        ),
        formulas=(
            "h_min = max(r_min·L_1, 0.6 m, 0.15·H_0)",
            "n_max = 1.3·60·f_n",
            "u = √(Σ u_i²)",
        ),
        assumptions=(
            "The machines are of the same kind and stand on one slab.",
            "L_1 is the gap in Figure 5.2.6, which shows it from face to face of the blocks. Values of the table between two coefficients are on a straight line.",
        ),
        limitations=(
            SCOPE,
            "If one check fails, the foundation bends between the blocks and needs a model with a flexible slab.",
            "The natural frequency of the single part comes from C-8101 or C-8103.",
            "The square root of the sum of the squares assumes that the machines are not in step.",
        ),
        sources=(
            gb50040("5.2.6 and Table 5.2.6, 5.2.7", "Limits for a rigid combined foundation, sum of the vibrations."),
        ),
        related=(
            "mechanical/C-8101",
            "mechanical/C-8103",
            "mechanical/C-8104",
        ),
        formula=_formula,
    )
)
