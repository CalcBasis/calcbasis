"""mechanical/K-8108 — lifting beam with several magnets."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-8108"


def _formula(v, ctx):
    long, half, own = v["beam_length"], v["sling_distance"] / 2.0, v["beam_mass"]
    rise = v["sling_height"]
    if half * 2.0 > long:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the slings are farther apart than the beam is long.",
            hint="sling_distance must not be larger than beam_length.",
        )
    hung = sorted((r["position"], (r["magnet_mass"] + r["load_mass"]) * GRAVITY) for r in v["magnets"])
    if max(abs(x) for x, _ in hung) > long / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a magnet hangs beyond the end of the beam.",
            hint="Positions count from the middle of the beam, to the right positive.",
        )
    weight = own * GRAVITY
    total = weight + sum(p for _, p in hung)
    centre = sum(x * p for x, p in hung) / total
    right = total * (centre + half) / (2.0 * half)
    left = total - right
    line = weight / long

    def moment(x):
        """sagging positive"""
        value = -line * (x + long / 2.0) ** 2 / 2.0 - sum(p * (x - a) for a, p in hung if a < x)
        if x > -half:
            value += left * (x + half)
        if x > half:
            value += right * (x - half)
        return value

    spots = {-half, half, *(a for a, _ in hung)}
    ends = sorted({-long / 2.0, long / 2.0, *spots})
    for a, b in zip(ends, ends[1:], strict=False):  # shear passes zero inside a stretch
        middle = (a + b) / 2.0
        shear = -line * (middle + long / 2.0) - sum(p for x, p in hung if x < middle)
        shear += (left if middle > -half else 0.0) + (right if middle > half else 0.0)
        root = middle + shear / line if line > 0.0 else None
        if root is not None and a < root < b:
            spots.add(root)
    values = [moment(x) for x in sorted(spots)]
    out = {
        "total_load": total,
        "centre": centre,
        "left_vertical": left,
        "right_vertical": right,
        "largest_sagging": max(0.0, *values),
        "largest_hogging": max(0.0, *(-m for m in values)),
    }
    if min(left, right) < 0.0:
        ctx.warn("not_balanced", "The centre of mass is outside the slings. One sling goes slack and the beam tips.")
    squeeze = 0.0
    if rise is not None:
        squeeze = max(left, right) * half / rise
        out["sling_pull"] = math.hypot(max(left, right), squeeze)
        out["compression"] = squeeze
        out["tilt"] = math.degrees(math.atan(centre / rise))
        if abs(out["tilt"]) > 3.0:
            ctx.warn("tilts", "The beam hangs at more than 3 degrees. Move the magnets or the slings.")
    most = max(out["largest_sagging"], out["largest_hogging"])
    if v["section_modulus"] is not None:
        stress = most * 1000.0 / v["section_modulus"]
        if v["section_area"] is not None:
            stress += squeeze * 10.0 / v["section_area"]
        out["stress"] = stress
    grips = [r["holding_force"] / (r["load_mass"] * GRAVITY) for r in v["magnets"] if r["load_mass"] > 0.0]
    if grips:
        out["holding_safety"] = min(grips)
        if min(grips) < v["wanted_safety"]:
            ctx.warn("weak_magnet", "A magnet holds less than the safety that you ask for.")
        if len(v["magnets"]) > 1:
            lost = max(r["holding_force"] for r in v["magnets"])
            rest = sum(r["holding_force"] for r in v["magnets"]) - lost
            out["one_lost"] = rest / (sum(r["load_mass"] for r in v["magnets"]) * GRAVITY)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lifting beam with magnets: sling and beam forces",
        version="1.0.0",
        summary="Sling forces, tilt, bending moments and stress of a lifting beam that carries several magnets with uneven loads, and the holding safety of the magnets, also with one magnet lost.",
        keywords=(
            "magnet lifting beam forces",
            "electromagnet spreader beam",
            "lifting beam several magnets sling force",
            "电磁吊 横梁 受力",
            "电磁铁 吊梁 悬挂",
            "电磁吸盘 横梁吊具 弯矩",
        ),
        inputs=(
            Param(
                "magnets",
                "Magnets or other grips below the beam.",
                kind="table",
                min_rows=1,
                max_rows=24,
                fields=(
                    Param(
                        "position", "Place on the beam from its middle, to the right positive.", unit="m", symbol="x_i"
                    ),
                    positive("magnet_mass", "Mass of the magnet with its chains.", "t", "m_i"),
                    Param("load_mass", "Load that hangs on this magnet.", unit="t", symbol="q_i", hard_min=0.0),
                    positive("holding_force", "Pull at which the magnet lets go of this load.", "kN", "F_i"),
                ),
            ),
            positive("beam_length", "Length of the beam.", "m", "L"),
            positive("beam_mass", "Mass of the beam.", "t", "m_b"),
            positive("sling_distance", "Distance between the two slings or hooks at the beam.", "m", "s"),
            positive(
                "sling_height",
                "Height of the crane hook above the beam, for two slings that meet there. Empty: two upright ropes.",
                "m",
                "h",
                required=False,
            ),
            positive("section_modulus", "Section modulus of the beam.", "cm**3", "W", required=False),
            positive("section_area", "Section area of the beam.", "cm**2", "A", required=False),
            positive(
                "wanted_safety",
                "Holding safety that you ask for.",
                None,
                "ν_0",
                default=2.0,
                default_reason="an example, set the value of your rules",
            ),
        ),
        outputs=(
            Output("total_load", "Weight on the crane hook.", "kN", "G"),
            Output("centre", "Centre of all weights from the middle of the beam.", "m", "x_G"),
            Output("left_vertical", "Vertical force at the left sling.", "kN", "V_l"),
            Output("right_vertical", "Vertical force at the right sling.", "kN", "V_r"),
            Output("sling_pull", "Larger pull in a slanted sling.", "kN", "S"),
            Output("compression", "Push along the beam from this sling.", "kN", "N"),
            Output("tilt", "Angle at which the beam comes to rest. Positive: right end down.", "deg", "ε"),
            Output("largest_sagging", "Largest moment with tension at the bottom.", "kN*m", "M_1"),
            Output("largest_hogging", "Largest moment with tension at the top.", "kN*m", "M_2"),
            Output("stress", "Largest stress in the beam.", "MPa", "σ"),
            Output("holding_safety", "Smallest holding force over load of a magnet.", "1", "ν"),
            Output("one_lost", "Holding force without the strongest magnet over the whole load.", "1", "ν_1"),
        ),
        formulas=(
            "P_i = (m_i + q_i)·g, G = m_b·g + Σ P_i, x_G = Σ P_i·x_i/G",
            "V_r = G·(x_G + s/2)/s, V_l = G − V_r",
            "N = max(V_l, V_r)·s/(2·h), S = √[max(V_l, V_r)² + N²], tan ε = x_G/h",
            "M(x) = V_l·⟨x + s/2⟩ + V_r·⟨x − s/2⟩ − Σ P_i·⟨x − x_i⟩ − m_b·g·(x + L/2)²/(2·L)",
            "M_1 = max M(x), M_2 = max[−M(x)]",
            "σ = max(M_1, M_2)/W + N/A",
            "ν = min[F_i/(q_i·g)], ν_1 = (Σ F_i − max F_i)/(g·Σ q_i)",
        ),
        assumptions=(
            "The beam hangs level when its forces are found. The tilt is small.",
            "The load on each magnet is known. The weights act straight down.",
            "⟨u⟩ is u if u is positive, and 0 if not. Moments are taken in the beam axis.",
        ),
        limitations=(
            "Long plates bend and lie unevenly on the magnets. The outer or the middle magnets can carry much more than an equal share.",
            "The holding force falls with an air gap, scale, rough or thin plates, alloy steel and heat. Take it from a test with your load, not from the data sheet.",
            "Never lift over people. A magnet without a battery drops its load when the power fails.",
            "Multiply the masses by the dynamic factor of the crane if your rules ask for it.",
            "Sideways buckling of the beam, its lugs and the chains are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9301", "mechanical/K-8107", "mechanical/K-1110", "mechanical/M-6314"),
        formula=_formula,
    )
)
