"""mechanical/R-7207 — Fatigue of a prestressed beam (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ..foundations.c1418_concrete_fatigue import _PRESSED, _PULLED, _limit, _step
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
    modulus_of_concrete,
)
from ._prestress import (
    MODULUS,
    interpolate,
    signed,
)

RATIOS = (0.7, 0.8, 0.9)
RANGES = {"strand": (144.0, 118.0, 70.0), "wire": (240.0, 168.0, 88.0)}  # MPa, Table 4.2.6-2, f_ptk = 1570 MPa
CALC_ID = "mechanical/R-7207"


def _formula(v, ctx):
    low, high = v["min_moment"], v["max_moment"]
    if low > high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the smallest moment is above the largest.",
            hint="Swap max_moment and min_moment.",
        )
    if modulus_of_concrete(v["concrete"]) < 3.0e4 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a prestressed member needs concrete C30 or better.",
            hint="Pick a higher grade.",
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    inertia, modulus = v["inertia"], modulus_of_concrete(v["concrete"])

    def edge(press, lever):
        """Stresses at one edge, tension positive, the worse stress and its limit"""
        pair = [-press + m * 1e6 * lever / inertia for m in (low, high)]
        least, most = min(pair), max(pair)
        if most <= 0.0:
            return pair, 0.0 if least == 0.0 else -least / (_step(most / least, _PRESSED) * fc)
        if least >= 0.0:
            return pair, most / (_step(least / most, _PULLED) * ft)
        return pair, max(most / (0.6 * ft), -least / (0.6 * fc))

    near, near_use = edge(v["near_prestress"], v["near_distance"])
    far, far_use = edge(v["far_prestress"], -v["far_distance"])
    ratio = v["tendon_modulus"] / modulus
    strand = [v["tendon_stress"] + ratio * m * 1e6 * v["tendon_distance"] / inertia for m in (low, high)]
    swing = strand[0] / strand[1]
    result = {
        "near_low": near[0],
        "near_high": near[1],
        "far_low": far[0],
        "far_high": far[1],
        "near_use": 100.0 * near_use,
        "far_use": 100.0 * far_use,
        "tendon_range": strand[1] - strand[0],
        "tendon_ratio": swing,
    }
    uses = [near_use, far_use]
    if swing < 0.7 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the stress of the tendon swings too much for Table 4.2.6-2.",
            hint="Its ratio must be 0.7 or more. Check tendon_stress and the moments.",
        )
    if swing < 0.9 * (1.0 - 1e-9):
        limit = interpolate(tuple(zip(RATIOS, RANGES[v["tendon_kind"]], strict=True)), swing)
        result |= {"tendon_limit": limit, "tendon_use": 100.0 * (strand[1] - strand[0]) / limit}
        uses.append((strand[1] - strand[0]) / limit)
    if v["bar_distance"] is not None:
        bars = [-v["bar_prestress"] + 2.0e5 / modulus * m * 1e6 * v["bar_distance"] / inertia for m in (low, high)]
        if bars[1] > 0.0:
            limit = _limit(max(bars[0], 0.0) / bars[1])
            result |= {"bar_limit": limit, "bar_use": 100.0 * (bars[1] - bars[0]) / limit}
            uses.append((bars[1] - bars[0]) / limit)
        result["bar_range"] = bars[1] - bars[0]
    if v["principal_high"] is not None:
        if v["principal_low"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: principal_high needs principal_low.",
                hint="Give 0 if the tension goes away.",
            )
        if v["principal_low"] > v["principal_high"]:
            raise CalcError("invalid_value", f"{CALC_ID}: principal_low is above principal_high.", hint="Swap them.")
        limit = _step(v["principal_low"] / v["principal_high"], _PULLED) * ft
        result["principal_use"] = 100.0 * v["principal_high"] / limit
        uses.append(v["principal_high"] / limit)
    result["utilization"] = 100.0 * max(uses)
    if max(uses) > 1.0 + 1e-9:
        ctx.warn("fatigue", "A stress or a stress range is above its fatigue limit.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of a prestressed beam (GB/T 50010)",
        version="1.0.0",
        summary="Lowest and highest stresses of the concrete edges, tendons and bars of a prestressed beam without cracks under a changing moment, against their fatigue limits, to GB/T 50010, 6.7.11.",
        keywords=(
            "prestressed fatigue",
            "fatigue",
            "stress range",
            "crane girder",
            "strand",
            "tendon",
            "GB/T 50010",
            "预应力",
            "疲劳验算",
            "疲劳应力幅",
            "钢绞线",
            "吊车梁",
        ),
        inputs=(
            signed("min_moment", "Smallest moment at the section with characteristic loads.", "kN*m", "M_min"),
            positive("max_moment", "Largest moment there, with the dynamic factor of the crane.", "kN*m", "M_max"),
            CONCRETE_GRADE,
            positive("inertia", "Second moment of area of the transformed section.", "mm**4", "I_0"),
            positive("near_distance", "Distance from its centroid to the edge that the moment pulls.", "mm", "y_1"),
            positive("far_distance", "Distance to the other edge.", "mm", "y_2"),
            signed(
                "near_prestress",
                "Stress of the concrete from the prestress at the edge that the moment pulls, compression positive.",
                "MPa",
                "σ_pc1",
            ),
            signed(
                "far_prestress",
                "The same at the other edge, compression positive.",
                "MPa",
                "σ_pc2",
                0.0,
                "no stress there",
            ),
            positive("tendon_stress", "Stress of the outer tendons after all losses.", "MPa", "σ_pe"),
            positive("tendon_distance", "Distance from the centroid to the outer tendons.", "mm", "y_p"),
            Param(
                "tendon_kind",
                "strand, or wire: stress-relieved wire.",
                kind="choice",
                choices=("strand", "wire"),
                default="strand",
                default_reason="the usual tendon",
            ),
            MODULUS,
            positive(
                "bar_distance",
                "Distance from the centroid to the outer bars that are not stressed.",
                "mm",
                "y_s",
                False,
            ),
            Param(
                "bar_prestress",
                "Compression of these bars at the moment that brings the concrete beside them to zero stress.",
                unit="MPa",
                symbol="σ_s0",
                default=0.0,
                default_reason="on the safe side",
                hard_min=0.0,
            ),
            positive(
                "principal_high",
                "Largest principal tension of the concrete at the centroid or where the width changes, from R-7203.",
                "MPa",
                "σ_tp",
                False,
            ),
            not_negative("principal_low", "Smallest principal tension there.", "MPa", "σ_t1", False),
        ),
        outputs=(
            Output("utilization", "Worst use of all checks.", "percent", "η"),
            Output(
                "near_low",
                "Stress at the edge that the moment pulls, smallest moment, tension positive.",
                "MPa",
                "σ_1a",
            ),
            Output("near_high", "The same for the largest moment.", "MPa", "σ_1b"),
            Output("near_use", "Use at this edge.", "percent", "η_1"),
            Output("far_low", "Stress at the other edge, smallest moment.", "MPa", "σ_2a"),
            Output("far_high", "The same for the largest moment.", "MPa", "σ_2b"),
            Output("far_use", "Use at the other edge.", "percent", "η_2"),
            Output("tendon_range", "Stress range of the tendons.", "MPa", "Δ σ_p"),
            Output(
                "tendon_ratio",
                "Smallest over largest stress of the tendons. From 0.9 on they need no check.",
                "1",
                "ρ_p",
            ),
            Output("tendon_limit", "Limit of the stress range.", "MPa", "Δ f_p"),
            Output("tendon_use", "Use of the tendons.", "percent", "η_p"),
            Output("bar_range", "Stress range of the bars.", "MPa", "Δ σ_s"),
            Output("bar_limit", "Its limit for HRB400 bars.", "MPa", "Δ f_s"),
            Output("bar_use", "Use of the bars.", "percent", "η_s"),
            Output("principal_use", "Use of the principal tension.", "percent", "η_t"),
        ),
        formulas=(
            "σ_1 = −σ_pc1 + M·y_1/I_0, σ_2 = −σ_pc2 − M·y_2/I_0, for M_min and M_max",
            "Pressed all the time: limit γ_ρ·f_c; pulled all the time: γ_ρ·f_t; both in turn: 0.6·f_c and 0.6·f_t",
            "γ_ρ from Tables 4.1.6-1 and 4.1.6-2",
            "α_p = E_p/E_c, σ_p = σ_pe + α_p·M·y_p/I_0",
            "Δσ_p = α_p·(M_max − M_min)·y_p/I_0, ρ_p = σ_p,min/σ_p,max",
            "σ_s = −σ_s0 + (E_s/E_c)·M·y_s/I_0, Δσ_s = σ_s,max − σ_s,min",
            "η_p = Δσ_p/Δf_p, η_s = Δσ_s/Δf_s, limits from Tables 4.2.6-1 and 4.2.6-2",
            "η_t = σ_tp/(γ_ρ·f_t)",
        ),
        assumptions=(
            "The section has no cracks, so the whole transformed section counts.",
            "If the bars are pressed at the smallest moment, their whole range counts and the limit is that for a ratio of zero.",
        ),
        limitations=(
            SCOPE,
            "Table 4.2.6-2 gives the limits of the tendons for a strength of 1570 MPa. For stronger strands ask for test data.",
            "The limits of the bars are for HRB400 bars without welds.",
            "For prestressed members that may not be pulled at all (crack grade one) the tendons and bars need no fatigue check.",
            "The code gives no fatigue limits for bars that are not in tension.",
        ),
        sources=(
            gb50010("6.7.10 to 6.7.12", "Stresses of a section without cracks."),
            gb50010("4.1.6, 4.2.6", "Fatigue limits of concrete, bars and tendons."),
        ),
        related=(
            "mechanical/C-1418",
            "mechanical/R-7203",
            "mechanical/R-7201",
        ),
        formula=_formula,
    )
)
