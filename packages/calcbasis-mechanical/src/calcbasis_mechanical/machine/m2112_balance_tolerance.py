"""mechanical/M-2112 — permissible residual unbalance of a rigid rotor by its balance quality grade (ISO 1940-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive
from ._strength import optional

CALC_ID = "mechanical/M-2112"
ISO_1940 = Source(
    title="ISO 1940-1:2003, Mechanical vibration — Balance quality requirements for rotors in a constant (rigid) state — Part 1",
    publisher="ISO, 2003",
    license_status="cite_only",
    section="6.2, 7 and annexes A and B",
    url="https://www.dcma.mil/Portals/31/Documents/NPP/Forms/ISO_1940-1.pdf",
    note="Read for U_per = 1000·G·m/Ω, the shares of the two bearing planes with their limits, and the turbine rotor of annex A. The table "
    "of grades for machine types is not reproduced. ISO 21940-11:2016 replaced this standard and was not read.",
)
ARRANGEMENTS = ("between_bearings", "overhung")


def _formula(v, ctx):
    omega = math.pi * v["speed"] / 30.0
    eccentricity = 1000.0 * v["quality_grade"] / omega
    whole = eccentricity * v["mass"]
    a, b = v["distance_a"], v["distance_b"]
    force = whole * 1e-6 * omega**2
    out = {
        "permissible_eccentricity": eccentricity,
        "permissible_unbalance": whole,
        "unbalance_force": force,
        "force_ratio": 100.0 * force / (v["mass"] * GRAVITY),
    }
    if (a is None) != (b is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the distances to both bearings are needed to share the unbalance.",
            hint="Give distance_a and distance_b, or neither of them.",
        )
    if a is not None:
        overhung = v["arrangement"] == "overhung"
        span = abs(a - b) if overhung else a + b
        if span < 1e-9 * max(a, b):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: an overhung mass cannot be equally far from both bearings.",
                hint="Both distances count from the centre of mass, so they differ by the bearing distance.",
            )
        top = 1.3 if overhung else 0.7
        shares = [b / span, a / span]
        limited = [min(max(share, 0.3), top) for share in shares]
        if limited != shares:
            ctx.warn(
                "share_limited",
                f"The share of a bearing was set to the limit of the standard, 0.3 or {top:g} of the whole.",
            )
        out["share_a"], out["share_b"] = (100.0 * share for share in limited)
        out["unbalance_a"], out["unbalance_b"] = (share * whole for share in limited)
    limits = {"a": out.get("unbalance_a"), "b": out.get("unbalance_b")}
    found = {side: v[f"residual_{side}"] for side in limits if v[f"residual_{side}"] is not None}
    if found and a is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a residual unbalance can only be judged against the share of its bearing.",
            hint="Give distance_a and distance_b.",
        )
    if found:
        out["utilization"] = max(100.0 * value / limits[side] for side, value in found.items())
        if out["utilization"] > 100.0:
            ctx.warn("not_balanced", "The remaining unbalance is larger than permitted. Balance again.")
    if v["correction_radius"] is not None:
        out["equivalent_mass"] = whole / v["correction_radius"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Permissible residual unbalance and balance quality grade G",
        version="1.0.0",
        summary="How much unbalance may remain in a rigid rotor for a balance quality grade such as G 6.3 or G 2.5 by ISO 1940-1, its share "
        "at each bearing, and the force that it causes.",
        keywords=(
            "permissible residual unbalance",
            "balance quality grade",
            "G 6.3",
            "G 2.5",
            "ISO 1940-1",
            "ISO 21940-11",
            "residual unbalance tolerance",
            "rotor balancing tolerance",
            "eccentricity of a rotor",
            "许用剩余不平衡量",
            "平衡品质等级",
            "平衡精度 G6.3",
            "动平衡 等级",
            "不平衡力",
            "转子 偏心距",
        ),
        inputs=(
            positive("mass", "Mass of the rotor.", "kg", "m"),
            positive("speed", "Highest service speed.", "rpm", "n"),
            positive("quality_grade", "Balance quality grade: the number behind G, a speed.", "mm/s", "G"),
            optional("distance_a", "Distance from the centre of mass to bearing A.", "mm", "L_A"),
            optional("distance_b", "Distance from the centre of mass to bearing B.", "mm", "L_B"),
            Param(
                "arrangement",
                "Centre of mass between the bearings or beside both of them.",
                kind="choice",
                choices=ARRANGEMENTS,
                default="between_bearings",
                default_reason="usual rotor",
            ),
            optional("residual_a", "Measured residual unbalance at bearing A, to check it.", "g*mm", "U_rA"),
            optional("residual_b", "Measured residual unbalance at bearing B, to check it.", "g*mm", "U_rB"),
            optional("correction_radius", "Radius for the mass that equals the permissible unbalance.", "mm", "r"),
        ),
        outputs=(
            Output("permissible_unbalance", "Permissible residual unbalance of the whole rotor.", "g*mm", "U_per"),
            Output("permissible_eccentricity", "Permissible offset of the centre of mass.", "um", "e_per"),
            Output("unbalance_a", "Permissible residual unbalance at bearing A.", "g*mm", "U_A"),
            Output("unbalance_b", "Permissible residual unbalance at bearing B.", "g*mm", "U_B"),
            Output("unbalance_force", "Rotating force of the permissible unbalance.", "N", "F_u"),
            Output("force_ratio", "This force over the weight of the rotor.", "percent", "q"),
            Output("utilization", "Measured over permissible unbalance, the worse bearing.", "percent", "η"),
            Output("equivalent_mass", "Mass at the given radius that equals the permissible unbalance.", "g", "m_u"),
            Output("share_a", "Share of bearing A.", "percent", "k_A", intermediate=True),
            Output("share_b", "Share of bearing B.", "percent", "k_B", intermediate=True),
        ),
        formulas=(
            "Ω = π·n/30, e_per = 1000·G/Ω, U_per = e_per·m",
            "between: L = L_A + L_B, 0.3 ≤ k ≤ 0.7",
            "overhung: L = |L_A − L_B|, 0.3 ≤ k ≤ 1.3",
            "k_A = L_B/L, k_B = L_A/L, U_A = k_A·U_per, U_B = k_B·U_per",
            "F_u = U_per·Ω², q = F_u/(m·g), η = max(U_rA/U_A, U_rB/U_B), m_u = U_per/r",
        ),
        assumptions=(
            "The rotor is rigid: it bends so little up to its highest speed that its balance does not change.",
        ),
        limitations=(
            "The limits apply in the planes of the two bearings. Values measured in other planes have to be carried over first.",
            "Rotors that run near or above a bending critical speed need the methods for flexible rotors.",
            "The limit 1.3 for an overhung rotor assumes that the bearing beside the mass can take the larger force.",
            "The errors of the balancing machine and of the measurement are not taken off.",
        ),
        sources=(ISO_1940,),
        related=("mechanical/M-2113", "mechanical/M-2114", "mechanical/M-6109", "mechanical/L-9011"),
        formula=_formula,
    )
)
