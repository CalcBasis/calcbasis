"""mechanical/C-6707 — Settlement of a pile group in clay (IS 8009)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is8009_2, not_negative, positive

CALC_ID = "mechanical/C-6707"
SCOPE = "Follows IS 8009 (Part 2):1980. Other codes use other depths and slopes for the equivalent raft."


def _formula(v, ctx):
    b, length, load, deep = v["group_width"], v["group_length"], v["group_load"], v["pile_length"]
    if length < b:
        b, length = length, b
    by_volume, by_index = v["layers_mv"], v["layers_cc"]
    if (by_volume is None) == (by_index is None):
        raise CalcError(
            "missing_input" if by_volume is None else "invalid_value",
            f"{CALC_ID}: give either layers_mv or layers_cc.",
            hint="layers_mv has the modulus m_v, layers_cc the compression index. Both start at the equivalent raft.",
        )
    raised = deep / 3.0 if v["support"] == "friction" else 0.0
    depth, squeezed, largest = 0.0, 0.0, 0.0
    for r in by_volume or by_index:
        t = r["thickness"]
        middle = depth + t / 2.0
        more = load / ((b + middle) * (length + middle))
        if by_volume:
            squeezed += r["volume_compressibility"] / 1000.0 * more * t
        else:
            squeezed += (
                r["compression_index"] * t / (1.0 + r["void_ratio"]) * math.log10(1.0 + more / r["effective_stress"])
            )
        largest = max(largest, more)
        depth += t
    settled = 1000.0 * squeezed * v["pore_pressure_factor"]
    result = {
        "consolidation_settlement": settled,
        "oedometer_settlement": 1000.0 * squeezed,
        "raft_pressure": load / (b * length),
        "raft_depth": deep - raised,
        "first_stress": load
        / (
            (b + (by_volume or by_index)[0]["thickness"] / 2.0)
            * (length + (by_volume or by_index)[0]["thickness"] / 2.0)
        ),
        "layer_depth": depth,
    }
    total = settled
    if v["undrained_modulus"] is not None:
        m = length / b
        root = math.hypot(1.0, m)
        influence = 2.0 / math.pi * (m * math.log((1.0 + root) / m) + math.log(m + root))
        now = load / (b * length) * b * 0.75 * influence / v["undrained_modulus"]
        result |= {"immediate_settlement": now, "influence_factor": influence}
        total += now
    given = [v[n] for n in ("pile_load", "axial_rigidity")]
    if any(x is not None for x in given):
        if None in given:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the shortening of the piles needs pile_load and axial_rigidity.",
                hint="tip_load is optional. Without it the whole load reaches the tip.",
            )
        tip = v["pile_load"] if v["tip_load"] is None else v["tip_load"]
        short = 1000.0 * (v["pile_load"] + tip) / 2.0 * deep / (v["axial_rigidity"] * 1000.0)
        result["pile_shortening"] = short
        total += short
    if largest > 0.0 and load / ((b + depth) * (length + depth)) > 0.2 * load / (b * length):
        ctx.warn(
            "layers_too_shallow",
            "At the bottom of the layers more than 20 % of the pressure is left. Add deeper layers unless rock lies there.",
        )
    return {"settlement": total, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a pile group in clay (IS 8009)",
        version="1.0.0",
        summary="Settlement of a pile group from an equivalent raft with a load that spreads 2 to 1, with the consolidation of each clay layer, the immediate settlement and the shortening of the piles, to IS 8009 (Part 2):1980.",
        keywords=(
            "pile group settlement",
            "equivalent raft",
            "consolidation settlement",
            "IS 8009",
            "2:1 spread",
            "friction piles in clay",
            "compression index",
            "coefficient of volume compressibility",
            "群桩沉降",
            "等代墩基",
            "等效筏板",
            "固结沉降",
            "印度规范桩沉降",
            "压缩指数",
        ),
        inputs=(
            positive("group_load", "Lasting load of the group, without load factors.", "kN", "P"),
            positive("group_width", "Width of the group between the outer faces of the piles.", "m", "B"),
            positive("group_length", "Length of the group in the same way.", "m", "L"),
            positive("pile_length", "Length of the piles.", "m", "D_p"),
            Param(
                "support",
                "friction: the equivalent raft lies a third of the pile length above the tips. end_bearing: it lies at the tips, on top of the bearing layer.",
                kind="choice",
                choices=("friction", "end_bearing"),
            ),
            Param(
                "layers_mv",
                "Clay layers from the equivalent raft down, with m_v.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=40,
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "H_i"),
                    positive("volume_compressibility", "Coefficient of volume compressibility m_v.", "1/MPa", "m_vi"),
                ),
            ),
            Param(
                "layers_cc",
                "Clay layers from the equivalent raft down, with the compression index.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=40,
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "H_i"),
                    positive("compression_index", "Compression index C_c.", "1", "C_ci"),
                    positive("void_ratio", "Void ratio e_0.", "1", "e_0i"),
                    positive(
                        "effective_stress",
                        "Effective stress in the middle of the layer before the load.",
                        "kPa",
                        "p_0i",
                    ),
                ),
            ),
            Param(
                "pore_pressure_factor",
                "Factor λ of Skempton and Bjerrum for the consolidation (IS 8009 Part 1, Table 1).",
                unit="1",
                symbol="λ",
                default=1.0,
                default_reason="1 for normally consolidated clay; stiff clay has less",
                hard_min=0.2,
                hard_max=1.2,
            ),
            positive(
                "undrained_modulus", "Undrained modulus of the clay, for the immediate settlement.", "MPa", "E", False
            ),
            positive("pile_load", "Load of one pile, for its shortening.", "kN", "P_1", False),
            not_negative("tip_load", "Part of it that reaches the tip.", "kN", "P_b", False),
            positive("axial_rigidity", "Axial stiffness A·E of one pile.", "MN", "EA", False),
        ),
        outputs=(
            Output("settlement", "Sum of all parts that were calculated.", "mm", "S"),
            Output("consolidation_settlement", "Settlement from consolidation.", "mm", "S_c"),
            Output("oedometer_settlement", "The same without the factor λ.", "mm", "S_oed"),
            Output("immediate_settlement", "Immediate settlement in the middle.", "mm", "S_i"),
            Output("pile_shortening", "Shortening of the pile.", "mm", "S_s"),
            Output("raft_pressure", "Pressure on the equivalent raft.", "kPa", "p"),
            Output("raft_depth", "Depth of the equivalent raft below the pile head.", "m", "z_r"),
            Output("first_stress", "Added stress in the middle of the first layer.", "kPa", "Δp_1"),
            Output("influence_factor", "Influence factor of the immediate settlement.", "1", "I"),
            Output("layer_depth", "Depth of the layers below the equivalent raft.", "m", "H"),
        ),
        formulas=(
            "z_r = 2/3·D_p for friction, D_p for end bearing",
            "Δp = P/((B + z)·(L + z)), z: middle of the layer below the raft",
            "S_oed = Σ m_vi·Δp·H_i",
            "S_oed = Σ C_ci·H_i/(1 + e_0i)·log₁₀((p_0i + Δp)/p_0i)",
            "S_c = λ·S_oed",
            "S_i = p·B·(1 − 0.5²)·I/E",
            "I = 2/π·(m·ln((1 + √(1 + m²))/m) + ln(m + √(1 + m²))), m = L/B",
            "S_s = (P_1 + P_b)/2·D_p/(A·E)",
        ),
        assumptions=(
            "The load spreads two down to one out on every side.",
            "The clay is normally consolidated when the compression index is used.",
            "The immediate settlement is that in the middle of a flexible area on deep clay.",
        ),
        limitations=(
            SCOPE,
            "Split thick layers. The stress is taken in the middle of each one.",
            "The depth correction of the immediate settlement is left out. That is on the safe side.",
            "For sand below the piles the code uses charts (Figure 2) that are not included. See mechanical/C-6706.",
            "Negative skin friction adds load (8.4). Add it before you start.",
        ),
        sources=(
            is8009_2(
                "8.3, 9.1, 9.3.3 and 9.4, equations 2, 3, 6, 7 and 11",
                "Equivalent raft, spread of the load and parts of the settlement.",
            ),
        ),
        related=(
            "mechanical/C-6701",
            "mechanical/C-6706",
            "mechanical/C-6705",
            "mechanical/C-3101",
        ),
        formula=_formula,
    )
)
