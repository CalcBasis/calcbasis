"""mechanical/A-7106 — permissible fatigue stress (IS 8147:1976)."""

from __future__ import annotations

from math import log

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, load, need, outside, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-7106"


def _formula(v, ctx):
    low, high = v["cycles_low"], v["cycles_high"]
    cycles = v["cycles"]
    if not low < high:
        raise bad("cycles_low must be below cycles_high.", "Enter the two neighbouring cycle numbers of the table.")
    if cycles < 1.0e5 * (1.0 - EPS):
        raise outside(
            CALC_ID, "the code has no values below 100 000 cycles.", "Get expert advice on low-cycle fatigue."
        )
    if v["stress_low"] < v["stress_high"] * (1.0 - EPS):
        raise bad(
            "The permissible stress must not rise with the number of cycles.", "Check stress_low and stress_high."
        )
    counted = min(cycles, 1.0e8)
    if not low * (1.0 - EPS) <= counted <= high * (1.0 + EPS):
        raise bad(
            "The number of cycles lies outside the two table values.", "Enter the neighbouring values of the table."
        )
    place = log(counted / low) / log(high / low)
    base = v["stress_low"] * (v["stress_high"] / v["stress_low"]) ** place
    ratio = v["stress_ratio"]
    factor = 1.0
    if v["table_ratio"] == "half":
        if ratio < 0.5 - EPS:
            raise bad("Table values for a stress ratio of 0.5 fit ratios from 0.5 to 1 only.", "Use table_ratio same.")
        if ratio >= 1.0 - EPS:
            raise bad("A stress ratio of 1 means a constant stress.", "No fatigue check is needed.")
        factor = 1.0 / (2.0 * (1.0 - ratio))
    allowed = base * factor
    if v["static_permissible"] is not None and allowed > v["static_permissible"]:
        allowed = v["static_permissible"]
        ctx.warn("static_governs", "The permissible static stress governs.")
    out = {"allowable_stress": allowed, "table_stress": base, "ratio_factor": factor}
    if v["eccentricity"] is not None:
        out["eccentricity_factor"] = 1.0 + 3.0 * v["eccentricity"] / need(
            v, "thickness", "The eccentricity of a butt weld"
        )
    if v["maximum_stress"] is not None:
        out["design_stress"] = v["maximum_stress"] * out.get("eccentricity_factor", 1.0)
        out["utilization"] = out["design_stress"] / allowed
        if out["utilization"] > 1.0 + EPS:
            ctx.warn("limit_exceeded", "The largest stress of the cycle is above the permissible value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Permissible fatigue stress of aluminium members (IS 8147)",
        version="1.0.0",
        summary=(
            "Permissible maximum stress of an aluminium member under repeated load between two values of "
            "the fatigue tables, for its class, stress ratio and number of cycles, by IS 8147."
        ),
        keywords=(
            "IS 8147 fatigue nine classes permissible stress",
            "aluminium fatigue maximum stress stress ratio cycles",
            "aluminium weld fatigue eccentricity 1+3e/t",
            "铝合金 印标 疲劳 许用应力",
            "铝合金 IS 8147 应力比 循环次数",
        ),
        inputs=(
            positive("cycles", "Number of stress cycles in the life of the structure.", "1", "N"),
            Param(
                "stress_ratio",
                "Smallest over largest stress of the cycle, tension positive.",
                unit="1",
                symbol="R",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            positive(
                "cycles_low",
                "Next lower cycle number in the tables: 100 000, 600 000, 2 million or 10 million.",
                "1",
                "N_1",
            ),
            positive(
                "stress_low",
                (
                    "Permissible maximum stress there for your class (tables 39 to 47 of the code), as a positive "
                    "number."
                ),
                "MPa",
                "f_1",
            ),
            positive("cycles_high", "Next higher cycle number in the tables, up to 100 million.", "1", "N_2"),
            positive("stress_high", "Permissible maximum stress there.", "MPa", "f_2"),
            choice(
                "table_ratio",
                (
                    "same if the two stresses belong to your stress ratio; half if they are the tensile values for "
                    "0.5 and your ratio is higher."
                ),
                "same",
                "half",
                default="same",
                default_reason="The tables cover most stress ratios.",
            ),
            positive("static_permissible", "Permissible static stress, as upper limit.", "MPa", "p", required=False),
            load("maximum_stress", "Numerically largest stress of the cycle.", "MPa", "f_max", required=False),
            load(
                "eccentricity",
                "Offset between the middles of two plates joined by a butt weld without side support.",
                "mm",
                "e",
                required=False,
            ),
            positive("thickness", "Thickness of the thinner plate at this weld.", "mm", "t", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Permissible stress.", "MPa", "p"),
            Output("table_stress", "Value between the two table stresses.", "MPa", "f_t"),
            Output("ratio_factor", "Factor for stress ratios above 0.5.", "1", "k_R"),
            Output("eccentricity_factor", "Factor on the stress for the offset.", "1", "k_e"),
            Output("design_stress", "Largest stress with this factor.", "MPa", "f_d"),
            Output("utilization", "Stress over permissible stress; at most 1.", "1", "U"),
        ),
        formulas=(
            "f_t = f_1·(f_2/f_1)^x, x = log(N/N_1)/log(N_2/N_1)",
            "more than 10⁸ cycles count as 10⁸",
            "table_ratio half: k_R = 1/(2·(1 − R)), otherwise 1",
            "p = k_R·f_t",
            "k_e = 1 + 3·e/t, f_d = k_e·f_max",
            "U = f_d/p",
        ),
        assumptions=(
            (
                "The stresses are principal stresses with all secondary stresses. The table values need no "
                "further safety factor."
            ),
        ),
        limitations=(
            IS_NOTE,
            ("The code gives its fatigue values as curves and tables; read the two values for your class yourself."),
            (
                "Class 1 is plain metal, 2 to 4 good continuous welds and close-fitting bolts, 5 to 7 one-sided "
                "and crosswise welds and T-joints, 8 and 9 interrupted welds. The weakest detail governs."
            ),
            "Tension and compression have separate tables.",
        ),
        sources=(is8147("10.2 to 10.4 and appendix Q", "Fatigue."),),
        related=(
            "mechanical/A-7107",
            "mechanical/A-7001",
            "mechanical/A-7108",
        ),
        formula=_formula,
    )
)
