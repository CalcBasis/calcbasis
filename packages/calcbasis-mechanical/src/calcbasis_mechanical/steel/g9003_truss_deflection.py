"""mechanical/G-9003 — deflection of a statically determinate plane truss by virtual work, and camber."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g9001_plane_truss_forces import NODE_FIELDS, joint_loads, read_truss, solve

CALC_ID = "mechanical/G-9003"

VIRTUAL_WORK = Source(
    title="Unit load (virtual work) method for truss deflections (Timoshenko & Young, Theory of Structures; "
    "Hibbeler, Structural Analysis)",
    license_status="public_domain",
    note="δ = Σ N·n·L/(E·A), with N the member forces under the real loads and n those under a unit load "
    "at the joint and in the direction of the wanted displacement.",
)


def displacements(truss: dict, forces: list[float], areas: list[float], modulus: float) -> list[float]:
    """Joint displacements [u1, v1, u2, ...] in mm for member forces in kN, areas in mm² and E in MPa."""
    stretch = [
        n * 1e3 * length * 1e3 / (modulus * a) for n, length, a in zip(forces, truss["lengths"], areas, strict=True)
    ]
    inverse = truss["inverse"]
    return [-sum(inverse[j][k] * e for j, e in enumerate(stretch)) for k in range(len(inverse))]


def _formula(v, ctx):
    truss = read_truss(v["nodes"], v["members"], CALC_ID)
    loads = joint_loads(v["nodes"])
    if all(p == 0.0 for p in loads):
        raise CalcError(
            "invalid_value",
            "No joint carries a load.",
            hint="Give load_x or load_y on at least one joint; a downward load is a negative load_y.",
        )
    n = len(v["nodes"])
    joint = round(v["joint"])
    if not 1 <= joint <= n:
        raise CalcError(
            "invalid_value",
            f"joint is {joint}, but the joints are numbered 1 to {n}.",
            hint="Give the row number of the joint in the nodes table.",
        )
    forces, _ = solve(truss, loads)
    areas = [row["area"] for row in v["members"]]
    modulus = v["elastic_modulus"]
    d = displacements(truss, forces, areas, modulus)
    scale = max(abs(x) for x in d) or 1.0
    d = [0.0 if abs(x) < 1e-9 * scale else x for x in d]
    u, w = d[2 * (joint - 1)], d[2 * (joint - 1) + 1]
    vertical = [d[2 * i + 1] for i in range(n)]
    lowest = min(vertical)
    energy = sum(
        (f * 1e3) ** 2 * length * 1e3 / (2.0 * modulus * a)
        for f, length, a in zip(forces, truss["lengths"], areas, strict=True)
    )
    stress = max(abs(f) * 1e3 / a for f, a in zip(forces, areas, strict=True))
    out = {
        "deflection_x": u,
        "deflection_y": w,
        "deflection": math.hypot(u, w),
        "max_downward_deflection": max(0.0, -lowest),
        "max_deflection_joint": float(vertical.index(lowest) + 1) if lowest < 0.0 else 0.0,
        "camber": max(0.0, -lowest),
        "strain_energy": energy * 1e-3,
        "max_member_stress": stress,
    }
    if v.get("span") is not None and lowest < 0.0:
        out["span_over_deflection"] = v["span"] * 1e3 / -lowest
    if stress > 355.0:
        ctx.warn(
            "high_member_stress",
            f"The largest member stress is {stress:.0f} MPa. The elastic deflection is only meaningful while "
            "every member stays below yield and compression members do not buckle.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Truss deflection by virtual work and camber",
        version="1.0.0",
        summary=(
            "Elastic displacement of any joint of a statically determinate pin-jointed plane truss by the "
            "unit load method, from the axial shortening and lengthening of its members. Returns the "
            "horizontal and vertical displacement of a chosen joint, the largest downward deflection in the "
            "truss and where it occurs, the camber that cancels it, the span-to-deflection ratio and the "
            "strain energy."
        ),
        keywords=(
            "truss deflection",
            "virtual work method",
            "unit load method",
            "truss camber",
            "span to deflection ratio of a truss",
            "桁架挠度",
            "虚功法",
            "单位荷载法",
            "桁架起拱",
            "桁架位移",
        ),
        inputs=(
            Param(
                "nodes",
                "Joints of the truss, one per row, with the loads for which the deflection is wanted. Members "
                "refer to the joints by row number, starting at 1.",
                kind="table",
                min_rows=3,
                fields=NODE_FIELDS,
            ),
            Param(
                "members",
                "Members of the truss, one per row, each joining two joints.",
                kind="table",
                min_rows=2,
                fields=(
                    Param("start", "Row number of the joint at one end.", whole=True, hard_min=1.0),
                    Param("end", "Row number of the joint at the other end.", whole=True, hard_min=1.0),
                    Param(
                        "area",
                        "Cross-sectional area of the member.",
                        unit="mm**2",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the members. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint",
                "Row number of the joint whose displacement is reported.",
                symbol="k",
                whole=True,
                hard_min=1.0,
            ),
            Param(
                "span",
                "Span of the truss, for the span-to-deflection ratio.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("deflection_y", "Vertical displacement of the chosen joint; upward positive.", "mm", "δ_y"),
            Output("deflection_x", "Horizontal displacement of the chosen joint; positive to the right.", "mm", "δ_x"),
            Output("deflection", "Resultant displacement of the chosen joint.", "mm", "δ"),
            Output("max_downward_deflection", "Largest downward deflection of any joint.", "mm", "δ_max"),
            Output("max_deflection_joint", "Row number of the joint that deflects most downward (0 if none)."),
            Output(
                "camber", "Upward camber that cancels the largest downward deflection under these loads.", "mm", "c"
            ),
            Output(
                "span_over_deflection",
                "Span divided by the largest downward deflection (when the span is given).",
                "1",
                "L/δ",
            ),
            Output("strain_energy", "Strain energy stored in the members.", "J", "U", intermediate=True),
            Output("max_member_stress", "Largest axial stress in any member.", "MPa", "σ_max", intermediate=True),
        ),
        formulas=(
            "δ = Σ N_j·n_j·L_j/(E·A_j)",
            "U = Σ N_j²·L_j/(2·E·A_j)",
            "c = δ_max",
        ),
        assumptions=(
            "Members are pin-ended and carry axial force only; N_j are the forces under the loads entered and "
            "n_j those under a unit load at the chosen joint.",
            "Joints are rigid points: slip in bolted connections is not included and can add noticeably to "
            "the deflection of a bolted truss.",
            "The camber is taken equal to the deflection under the loads entered. Enter the loads the camber "
            "is meant to cancel, usually the permanent loads.",
        ),
        limitations=(
            "Statically indeterminate trusses, support settlement and temperature change are not covered.",
            "Second-order effects and buckling of compression members are not considered.",
        ),
        sources=(VIRTUAL_WORK,),
        related=("mechanical/G-9001",),
        formula=_formula,
    )
)
