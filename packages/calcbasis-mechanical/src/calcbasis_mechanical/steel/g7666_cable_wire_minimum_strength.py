"""mechanical/G-7666 — probable minimum strength of a cable wire in a panel from test specimens, after FHWA-IF-11-045, 3.2."""

from __future__ import annotations

from math import pi, sqrt
from statistics import NormalDist

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7666"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_NORMAL = NormalDist()


def _formula(v, ctx):
    values = [row["strength"] for row in v["specimens"]]
    count = len(values)
    mean = sum(values) / count
    deviation = sqrt(sum((x - mean) ** 2 for x in values) / (count - 1))
    ratio = v["panel_length"] / v["test_length"]
    if ratio < 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the panel is shorter than two test lengths. No result is returned.",
            hint="panel_length is the distance between cable bands, test_length the free length in the testing machine.",
        )
    factor = _NORMAL.inv_cdf(1.0 / ratio)
    out = {"mean_strength": mean, "deviation": deviation, "variation": deviation / mean, "length_factor": factor}
    if v["cracked"] == "yes":
        least = min(values)
        ctx.warn(
            "cracked_wire",
            "One specimen has an old crack: the lowest test value counts and the wire belongs to group 5.",
        )
    else:
        least = max(0.0, mean + factor * deviation)
    out["minimum_strength"] = least
    if v["wire_diameter"] is not None:
        out["minimum_force"] = least * pi * v["wire_diameter"] ** 2 / 4.0 / 1000.0
    if count < 10:
        ctx.warn("few_specimens", "The primer cuts every sample wire into 11 specimens.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Probable minimum strength of a suspension cable wire in a panel",
        version="1.0.0",
        summary="Mean, standard deviation and probable lowest tensile strength of a sample wire over the length between two cable bands, from its test specimens.",
        keywords=(
            "suspension cable wire tensile test minimum strength",
            "weakest link wire strength panel length",
            "inverse normal distribution L0/L",
            "wire sample mean standard deviation tensile strength",
            "主缆 钢丝 抗拉强度 试验 最小值",
            "悬索桥 钢丝 试样 统计",
            "索夹间距 钢丝 最弱强度",
        ),
        inputs=(
            Param(
                "specimens",
                "Tensile strength of each specimen of one wire.",
                kind="table",
                symbol="x_i",
                fields=(Param("strength", "Tensile strength.", unit="MPa", symbol="x_i", **_POS),),
                min_rows=3,
                max_rows=60,
            ),
            Param("panel_length", "Distance between the cable bands.", unit="m", symbol="L", **_POS),
            Param(
                "test_length",
                "Free length of the specimen in the testing machine.",
                unit="m",
                symbol="L_0",
                default=0.3048,
                default_reason="12 in, the length in the primer.",
                **_POS,
            ),
            Param(
                "cracked",
                "Whether a specimen shows a crack from before the test.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Sound wire.",
            ),
            Param("wire_diameter", "Wire diameter, for the force.", unit="mm", symbol="d_w", required=False, **_POS),
        ),
        outputs=(
            Output("minimum_strength", "Probable lowest strength in the panel.", "MPa", "x_1"),
            Output("mean_strength", "Mean strength.", "MPa", "μ_s"),
            Output("deviation", "Standard deviation of the sample.", "MPa", "σ_s"),
            Output("minimum_force", "Lowest breaking force of the wire.", "kN", "F_1"),
            Output("variation", "Coefficient of variation.", "1", "c_v", intermediate=True),
            Output("length_factor", "Factor for the length of the panel.", "1", "k_L", intermediate=True),
        ),
        formulas=(
            "μ_s = Σ x_i/n",
            "σ_s = √(Σ (x_i − μ_s)²/(n − 1))",
            "k_L = Φ⁻¹(L_0/L)",
            "x_1 = μ_s + k_L·σ_s ≥ 0",
            "x_1 = min(x_i) for a cracked wire",
            "F_1 = x_1·π·d_w²/4",
        ),
        assumptions=("The strength along the wire follows a normal distribution.",),
        limitations=(
            "One wire says little about the cable: sample all corrosion stages.",
            "Combine the lowest values of all wires of a group into the mean and deviation for the strength of the cable.",
            "The primer summarizes NCHRP Report 534 (2004). Use the full report and an experienced team for a real cable.",
        ),
        sources=(
            fhwa(
                "suspension_cables",
                "3.2.2 and 7.3",
                "Equations 4.4.3.1-1 to 4.4.3.2-1 with the tests of wires 609 and 613.",
            ),
        ),
        related=(
            "mechanical/G-7665",
            "mechanical/G-7667",
        ),
        formula=_formula,
    )
)
