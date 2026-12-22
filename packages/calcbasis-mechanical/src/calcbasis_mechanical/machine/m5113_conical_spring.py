"""mechanical/M-5113 — conical compression spring with its curved characteristic."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive
from ._spring import SHEAR_MODULUS, active, index, shear, wahl, wire

CALC_ID = "mechanical/M-5113"

CONE = Source(
    title="Conical coil spring with constant pitch",
    license_status="own_derivation",
    note="Each piece of wire twists by F·r/(G·I_p) and lets the axis sink by r times that. The coil radius grows evenly along "
    "the wire. A coil lies down as soon as its own share of the deflection has used up the gap to the next coil; the widest "
    "coil does so first. Checked by adding up the deflection of thin slices of wire.",
)


def _formula(v, ctx):
    d, small, large, count = v["wire_diameter"], v["small_diameter"], v["large_diameter"], v["active_coils"]
    if large <= small:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the large end is not wider than the small end.",
            hint="Give large_diameter larger than small_diameter; for a cylindrical spring use mechanical/M-5101.",
        )
    index(CALC_ID, ctx, d, small)
    side = (large - small) / (2.0 * count)
    drop = math.sqrt(d**2 - side**2) if side < d else 0.0
    gap = v["pitch"] - drop
    if gap <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: with a pitch of {v['pitch']:g} mm the coils already touch.",
            hint=f"The pitch has to be larger than {drop:.4g} mm, the height by which one coil rests on the next.",
        )
    stiff = v["shear_modulus"] * d**4

    def lower(diameter):
        """Active coils between the small end and the coil with this mean diameter."""
        return count * (diameter - small) / (large - small)

    def sink(force):
        edge = min(large, max(small, (gap * stiff / (8.0 * force)) ** (1.0 / 3.0)))  # widest coil that is still free
        free = lower(edge)
        return gap * (count - free) + 2.0 * force * free * (small + edge) * (small**2 + edge**2) / stiff, edge

    first, last = gap * stiff / (8.0 * large**3), gap * stiff / (8.0 * small**3)
    rate = stiff / (2.0 * count * (small + large) * (small**2 + large**2))
    out = {
        "initial_rate": rate,
        "transition_force": first,
        "transition_deflection": first / rate,
        "block_force": last,
        "total_travel": gap * count,
        "block_height": drop * count + d,
        "free_height": v["pitch"] * count + d,
    }
    if v["force"] is not None and v["deflection"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: force and deflection are both given.",
            hint="Give only one of them; the other one is calculated.",
        )
    force = v["force"]
    if v["deflection"] is not None:
        if v["deflection"] >= gap * count:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the spring can be pressed by {gap * count:.4g} mm only.",
                hint="Give a smaller deflection, more coils or a larger pitch.",
            )
        low, high = 0.0, last
        for _ in range(200):
            force = 0.5 * (low + high)
            if force in (low, high):
                break
            low, high = (force, high) if sink(force)[0] < v["deflection"] else (low, force)
    if force is not None:
        way, edge = sink(force)
        out["deflection_reached"] = way
        out["force_reached"] = force
        if force >= last * (1.0 - 1e-12):
            ctx.warn("fully_compressed", "The force presses the spring down to its block height.")
        else:
            out["free_coils"] = lower(edge)
            out["rate_reached"] = stiff / (2.0 * out["free_coils"] * (small + edge) * (small**2 + edge**2))
        out["working_diameter"] = edge
        capped = min(force, last)
        out["shear_stress"] = wahl(edge / d) * shear(capped, d, edge)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conical compression spring",
        version="1.0.0",
        summary="Spring rate, force, deflection and shear stress of a conical compression spring with constant pitch, whose rate "
        "rises as the wide coils lie down.",
        keywords=(
            "conical spring",
            "tapered spring",
            "cone spring",
            "telescoping spring",
            "progressive spring",
            "圆锥弹簧",
            "锥形弹簧",
            "圆锥压缩弹簧",
            "变刚度弹簧",
        ),
        inputs=(
            wire(),
            positive("small_diameter", "Mean diameter of the coil at the small end.", "mm", "D_1"),
            positive("large_diameter", "Mean diameter of the coil at the large end.", "mm", "D_2"),
            active(),
            positive("pitch", "Pitch of the free spring: rise per coil along the axis.", "mm", "p"),
            positive("force", "Force on the spring. Give either force or deflection.", "N", "F", required=False),
            positive("deflection", "Wanted deflection.", "mm", "s", required=False),
            SHEAR_MODULUS,
        ),
        outputs=(
            Output("initial_rate", "Spring rate while all coils are free.", "N/mm", "R_0"),
            Output("transition_force", "Force at which the widest coil lies down.", "N", "F_T"),
            Output("transition_deflection", "Deflection at this force.", "mm", "s_T"),
            Output("block_force", "Force at which all coils lie down.", "N", "F_B"),
            Output("total_travel", "Deflection down to the block.", "mm", "s_B"),
            Output("free_height", "Height of the free active coils.", "mm", "L_0"),
            Output("block_height", "Height of the active coils at the block.", "mm", "L_B"),
            Output("force_reached", "Force at the deflection.", "N", "F_s"),
            Output("deflection_reached", "Deflection.", "mm", "s_F"),
            Output("rate_reached", "Spring rate at this point.", "N/mm", "R"),
            Output("free_coils", "Coils that are still free.", "1", "n_F"),
            Output("working_diameter", "Diameter of the widest free coil.", "mm", "D_F"),
            Output("shear_stress", "Largest shear stress, with the correction for the curved wire.", "MPa", "τ_k"),
        ),
        formulas=(
            "R_0 = G·d⁴/(2·n·(D_1 + D_2)·(D_1² + D_2²))",
            "h_c = √(d² − c²), c = (D_2 − D_1)/(2·n), h_c = 0 for c ≥ d",
            "a = p − h_c, s_B = n·a, L_0 = n·p + d, L_B = n·h_c + d",
            "F_T = a·G·d⁴/(8·D_2³), s_T = F_T/R_0, F_B = a·G·d⁴/(8·D_1³)",
            "F_T < F < F_B: D_F = (a·G·d⁴/(8·F))^(1/3), F ≤ F_T: D_F = D_2",
            "n_F = n·(D_F − D_1)/(D_2 − D_1)",
            "s_F = a·(n − n_F) + 2·F·n_F·(D_1 + D_F)·(D_1² + D_F²)/(G·d⁴)",
            "R = G·d⁴/(2·n_F·(D_1 + D_F)·(D_1² + D_F²))",
            "τ_k = k·8·F·D_F/(π·d³), k = (4·w − 1)/(4·w − 4) + 0.615/w, w = D_F/d",
        ),
        assumptions=(
            "The pitch and the taper are constant, and only the twist of the wire is counted.",
            "The coils lie down one after the other from the wide end.",
        ),
        limitations=(
            "Closed end coils are not counted in the heights; add their wire.",
            "Springs wound with a constant helix angle in place of a constant pitch behave differently.",
        ),
        sources=(CONE,),
        related=("mechanical/M-5101", "mechanical/M-5104", "mechanical/M-5009"),
        formula=_formula,
    )
)
