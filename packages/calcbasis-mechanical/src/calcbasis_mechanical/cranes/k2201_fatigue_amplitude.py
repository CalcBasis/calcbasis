"""mechanical/K-2201 — fatigue check of crane details by the stress range (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, is807, positive

CALC_ID = "mechanical/K-2201"
JOINT = {"a": 1.5, "b": 1.3, "c": 1.0, "d": 0.7}
SMOOTH = (1.3, 1.2, 1.2, 1.1, 1.1, 1.0, 1.0, 1.0)
NOTCHED = (1.7, 1.4, 1.4, 1.2, 1.2, 1.0, 1.0, 1.0)
GROUPS = tuple(f"M{k}" for k in range(1, 9))


def _formula(v, ctx):
    k = GROUPS.index(v["group"])
    notch = v["notch"]
    joint, life = JOINT[notch], (SMOOTH if notch in "ab" else NOTCHED)[k]
    basic = v["fatigue_stress"]
    direct = joint * life * basic
    welded = v["shear_in"] == "weld"
    shear = JOINT["a"] * SMOOTH[k] * basic / math.sqrt(2.0) if welded else direct / math.sqrt(3.0)
    range_direct = abs(v["stress_max"] - v["stress_min"])
    range_shear = abs(v["shear_max"] - v["shear_min"])
    if range_direct == 0.0 and range_shear == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stress does not change.",
            hint="Enter the largest and the smallest stress.",
        )
    use_direct, use_shear = range_direct / direct, range_shear / shear
    result = {
        "utilization": 100.0 * max(use_direct, use_shear),
        "stress_range": range_direct,
        "allowable_range": direct,
        "shear_range": range_shear,
        "allowable_shear_range": shear,
        "direct_utilization": 100.0 * use_direct,
        "shear_utilization": 100.0 * use_shear,
        "joint_factor": joint,
        "life_factor": life,
    }
    ends = sorted((v["stress_max"], v["stress_min"]), key=abs)
    if ends[1] != 0.0:
        result["stress_ratio"] = ends[0] / ends[1]
    if max(use_direct, use_shear) > 1.0 + 1e-9:
        ctx.warn("fatigue", "The stress range is above the allowable range.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of a crane detail by its stress range",
        version="1.0.0",
        summary="Compares the range of the direct and shear stress in a crane detail with the allowable range from its notch class and the crane group, by the amplitude method of IS 807.",
        keywords=(
            "crane fatigue check",
            "stress range crane weld",
            "notch class a b c d",
            "joint factor life factor",
            "crane group M1 to M8 fatigue",
            "IS 807 9.4",
            "起重机疲劳强度",
            "应力幅 缺口等级",
            "焊接接头 疲劳 许用应力",
        ),
        inputs=(
            Param(
                "group",
                "Group of the crane mechanism or structure, M1 light to M8 heavy.",
                kind="choice",
                choices=GROUPS,
            ),
            Param(
                "notch",
                "Notch class of table 18: a plain steel or a ground butt weld, b weld along the force, c butt weld across the force, d fillet weld across the force.",
                kind="choice",
                choices=tuple(JOINT),
            ),
            Param("stress_max", "Largest direct stress. Tension is positive.", unit="MPa", symbol="σ_max"),
            Param("stress_min", "Smallest direct stress. Compression is negative.", unit="MPa", symbol="σ_min"),
            Param(
                "shear_max", "Largest shear stress.", unit="MPa", symbol="τ_max", default=0.0, default_reason="no shear"
            ),
            Param(
                "shear_min",
                "Smallest shear stress, negative if it changes direction.",
                unit="MPa",
                symbol="τ_min",
                default=0.0,
                default_reason="no shear",
            ),
            Param(
                "shear_in",
                "Shear stress in the plate or in the throat of the weld.",
                kind="choice",
                choices=("plate", "weld"),
                default="plate",
                default_reason="parent metal",
            ),
            positive(
                "fatigue_stress",
                "Basic fatigue stress.",
                "MPa",
                "σ_d",
                required=False,
                default=100.0,
                default_reason="value of IS 807",
            ),
        ),
        outputs=(
            Output("utilization", "Worse one of direct stress and shear.", "percent", "η"),
            Output("stress_range", "Range of the direct stress.", "MPa", "Δσ"),
            Output("allowable_range", "Allowable range of the direct stress.", "MPa", "Δσ_a"),
            Output("shear_range", "Range of the shear stress.", "MPa", "Δτ"),
            Output("allowable_shear_range", "Allowable range of the shear stress.", "MPa", "Δτ_a"),
            Output("direct_utilization", "Direct stress range over allowable range.", "percent", "η_σ"),
            Output("shear_utilization", "Shear range over allowable range.", "percent", "η_τ"),
            Output("joint_factor", "Joint factor of the notch class.", "1", "F_J"),
            Output("life_factor", "Life factor of the crane group.", "1", "F_L"),
            Output("stress_ratio", "Smaller over larger stress, with sign.", "1", "K"),
        ),
        formulas=(
            "Δσ = σ_max − σ_min, Δτ = τ_max − τ_min, K = smaller stress over larger stress by size",
            "F_J = 1.5, 1.3, 1.0, 0.7 for class a, b, c, d; F_L = table 20 (group, class)",
            "Δσ_a = F_J·F_L·σ_d",
            "Δτ_a = F_J·F_L·σ_d/√3 in the plate, Δτ_a = F_J·F_L·σ_d/√2 with the factors of class a in the weld",
            "η = max(Δσ/Δσ_a, Δτ/Δτ_a)",
        ),
        assumptions=("The stresses come from the regular loads, without the duty factor.",),
        limitations=(
            INDIAN,
            "The method is simple: it counts the crane group, not the number of cycles or the load spectrum. Newer codes such as EN 13001-3-1 give more detail.",
            "The largest stress must also stay below the allowable static stress.",
            "The four class names here are a summary. Table 18 of IS 807 shows each joint in a picture and can give another class.",
            "A backing strip, a lack of fusion or a poor weld lowers the class.",
        ),
        sources=(
            is807(
                "9.4.2 to 9.4.6, tables 18, 19 and 20",
                "Notch classes, joint factors, life factors and the amplitude method.",
            ),
        ),
        related=(
            "mechanical/K-1001",
            "mechanical/K-2002",
            "mechanical/K-2101",
        ),
        formula=_formula,
    )
)
