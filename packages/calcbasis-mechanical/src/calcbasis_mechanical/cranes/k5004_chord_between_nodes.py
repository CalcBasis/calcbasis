"""mechanical/K-5004 — buckling of one mast or jib chord between two nodes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-5004"


def _section(shape, size, wall):
    """Area, smallest second moment of area and section modulus, in mm."""
    if shape == "round_tube":
        bore = size - 2.0 * wall
        return (
            math.pi * (size**2 - bore**2) / 4.0,
            math.pi * (size**4 - bore**4) / 64.0,
            math.pi * (size**4 - bore**4) / 32.0 / size,
        )
    if shape == "angle":
        area = wall * (2.0 * size - wall)
        centre = (size**2 + size * wall - wall**2) / (2.0 * (2.0 * size - wall))
        about = (wall * size**3 + (size - wall) * wall**3) / 3.0 - area * centre**2
        mixed = (size**2 * wall**2 + wall**2 * (size**2 - wall**2)) / 4.0 - area * centre**2
        heel = centre * math.sqrt(2.0)
        toe = (size + wall) / math.sqrt(2.0) - heel
        least = about - abs(mixed)
        return area, least, least / max(heel, toe)
    if shape == "two_angles":  # the outer square without two opposite corners
        side = size + wall
        about = (side**4 - (size - wall) ** 4) / 12.0 - wall**4 / 6.0 - (wall * size) ** 2 / 2.0
        return 2.0 * wall * (2.0 * size - wall), about - (wall * size) ** 2 / 2.0, 2.0 * about / side
    bore = size - 2.0 * wall
    return size**2 - bore**2, (size**4 - bore**4) / 12.0, (size**4 - bore**4) / 6.0 / size


def _formula(v, ctx):
    size, wall = v["size"], v["wall"]
    if wall >= (size if v["shape"] == "angle" else size / 2.0):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the wall is too thick for this size.", hint="Check size and wall."
        )
    area, inertia, modulus = _section(v["shape"], size, wall)
    radius = math.sqrt(inertia / area)
    reach = v["length_factor"] * v["node_distance"] * 1000.0
    euler = math.pi**2 * v["elastic_modulus"] * 1000.0 * inertia / reach**2  # N
    limit = v["permissible_stress"]
    load, moment = v["axial_force"] * 1000.0, v["local_moment"] * 1e6
    if load >= euler:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the force is above the buckling load.",
            hint="Use a larger chord or shorter panels.",
        )
    bow = reach / v["bow_ratio"]
    grow = 1.0 / (1.0 - load / euler)
    stress = load / area + grow * (load * bow + moment) / modulus
    out = {
        "stress": stress,
        "utilization": 100.0 * stress / limit,
        "buckling_load": euler / 1000.0,
        "slenderness": reach / radius,
        "area": area / 100.0,
        "gyration_radius": radius / 10.0,
        "section_modulus": modulus / 1000.0,
        "amplification": grow,
    }
    if moment / modulus < limit:
        b = 1.0 / area + limit / euler + bow / modulus
        c = limit - moment / modulus
        out["capacity"] = 2.0 * c / (b + math.sqrt(b * b - 4.0 * c / (area * euler))) / 1000.0
    if out["slenderness"] > v["slenderness_limit"] * (1.0 + 1e-9):
        ctx.warn("too_slender", "The chord is more slender than the limit.")
    if stress > limit * (1.0 + 1e-9):
        ctx.warn("overloaded", "The stress is above the permissible stress.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mast or jib chord between two nodes",
        version="1.0.0",
        summary="Buckling of one chord of a crane mast or jib between two nodes, for angles, two angles welded to a box, square tubes and round tubes, with a small bow and a local moment, and the force that the chord can carry.",
        keywords=(
            "tower crane mast chord buckling between nodes",
            "single chord stability lattice mast",
            "two angles welded box chord crane mast",
            "leg of tower crane mast local buckling length",
            "塔身 主弦杆 单肢稳定",
            "塔吊 主弦杆 两个节点之间 失稳",
            "角钢拼方 主弦杆",
            "起重臂 弦杆 节间 稳定",
        ),
        inputs=(
            Param(
                "shape",
                "angle: one equal angle. two_angles: two equal angles welded toe to toe to a square box.",
                kind="choice",
                choices=("square_tube", "round_tube", "two_angles", "angle"),
            ),
            positive("size", "Outer side, outer diameter, or leg of the angle.", "mm", "b"),
            positive("wall", "Wall or leg thickness.", "mm", "t"),
            positive("node_distance", "Distance between two nodes.", "m", "l_1"),
            positive(
                "length_factor",
                "Buckling length over node distance.",
                "1",
                "μ",
                default=1.0,
                default_reason="hinges at the nodes",
                hard_max=2.0,
            ),
            Param("axial_force", "Compression in the chord.", unit="kN", symbol="N", hard_min=0.0),
            optional_zero(
                "local_moment",
                "Moment in the chord between the nodes, for example below a trolley.",
                "kN*m",
                "M_1",
                "no local load",
            ),
            Param(
                "bow_ratio",
                "Buckling length over the bow of the chord.",
                unit="1",
                symbol="k_e",
                default=500.0,
                default_reason="example, bow of 1/500",
                hard_min=100.0,
            ),
            positive("permissible_stress", "Permissible stress.", "MPa", "σ_a"),
            positive(
                "slenderness_limit",
                "Largest slenderness.",
                "1",
                "λ_a",
                default=150.0,
                default_reason="main members, IS 807 table 28",
            ),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E", default=206.0, default_reason="steel"),
        ),
        outputs=(
            Output("stress", "Largest stress with the growing bow.", "MPa", "σ"),
            Output("utilization", "It in percent of the permissible stress.", "percent", "η"),
            Output("capacity", "Compression at which the permissible stress is reached.", "kN", "N_a"),
            Output("buckling_load", "Euler load between the nodes.", "kN", "N_E"),
            Output("slenderness", "Slenderness of the chord.", "1", "λ_1"),
            Output("area", "Area.", "cm**2", "A"),
            Output("gyration_radius", "Smallest radius of gyration.", "cm", "i_1"),
            Output(
                "section_modulus",
                "Section modulus. For boxes and square tubes the bending is along a side.",
                "cm**3",
                "W",
            ),
            Output("amplification", "Growth of the bow.", "1", "φ"),
        ),
        formulas=(
            "tube: A = b² − (b − 2·t)², I = [b⁴ − (b − 2·t)⁴]/12, W = 2·I/b",
            "two angles: A = 2·t·(2·b − t), I_s = [(b + t)⁴ − (b − t)⁴]/12 − t⁴/6 − t²·b²/2, I = I_s − t²·b²/2, W = 2·I_s/(b + t)",
            "round: A = π·[b² − (b − 2·t)²]/4, I = π·[b⁴ − (b − 2·t)⁴]/64",
            "angle: A = t·(2·b − t), I = smallest second moment of area",
            "i_1 = √(I/A), λ_1 = μ·l_1/i_1, N_E = π²·E·I/(μ·l_1)²",
            "e_0 = μ·l_1/k_e, φ = 1/(1 − N/N_E)",
            "σ = N/A + φ·(N·e_0 + M_1)/W, η = σ/σ_a, N_a = N for σ = σ_a",
        ),
        assumptions=(
            "The nodes do not move sideways, and the chord bends like a half sine wave.",
            "Corners are sharp. Rolled tubes with round corners have a little less area.",
        ),
        limitations=(
            INDIAN,
            "The force in the chord must already contain the growing deflection of the whole mast.",
            "An angle can also twist when it buckles. Thin angles need that check too.",
            "A chord that is joined on one side only gets an extra moment. Add it to the local moment.",
            "Thin walls can buckle on their own before the chord does.",
        ),
        sources=(
            STATICS,
            is807("clause 17.3, table 28", "Largest slenderness of main members."),
        ),
        related=(
            "mechanical/K-5005",
            "mechanical/K-5003",
            "mechanical/K-5104",
            "mechanical/K-2401",
        ),
        formula=_formula,
    )
)
