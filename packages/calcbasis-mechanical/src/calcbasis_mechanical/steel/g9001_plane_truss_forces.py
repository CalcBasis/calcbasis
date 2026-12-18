"""mechanical/G-9001 — member forces of a statically determinate plane truss by joint equilibrium."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9001"

STATICS = Source(
    title="Method of joints for statically determinate pin-jointed plane trusses (Timoshenko & Young, Theory of "
    "Structures; Hibbeler, Structural Analysis)",
    license_status="public_domain",
    note="Two equilibrium equations at every joint, ΣF_x = 0 and ΣF_y = 0, with the member forces and the "
    "support reactions as unknowns; the truss is determinate when members + reactions = 2 × joints and the "
    "equations are independent.",
)

MAX_NODES = 40

NODE_FIELDS = (
    Param("x", "Horizontal coordinate of the joint, from any datum.", unit="m"),
    Param("y", "Vertical coordinate of the joint, from any datum, positive upward.", unit="m"),
    Param(
        "load_x",
        "Horizontal load on the joint, positive to the right.",
        unit="kN",
        default=0.0,
        default_reason="A joint with no entry carries no horizontal load.",
    ),
    Param(
        "load_y",
        "Vertical load on the joint, positive upward (a downward load is negative).",
        unit="kN",
        default=0.0,
        default_reason="A joint with no entry carries no vertical load.",
    ),
    Param(
        "restraint_x",
        "1 if the joint is held horizontally by a support, otherwise 0.",
        whole=True,
        hard_min=0.0,
        hard_max=1.0,
        default=0.0,
        default_reason="A joint with no entry is free horizontally.",
    ),
    Param(
        "restraint_y",
        "1 if the joint is held vertically by a support, otherwise 0.",
        whole=True,
        hard_min=0.0,
        hard_max=1.0,
        default=0.0,
        default_reason="A joint with no entry is free vertically.",
    ),
)


def _invert(matrix: list[list[float]]) -> list[list[float]] | None:
    """Inverse by Gauss-Jordan elimination with partial pivoting; None when the matrix is singular."""
    n = len(matrix)
    work = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(matrix)]
    scale = max(max(abs(x) for x in row) for row in matrix)
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(work[r][col]))
        if abs(work[pivot][col]) < 1e-9 * scale:
            return None
        work[col], work[pivot] = work[pivot], work[col]
        head = work[col][col]
        work[col] = [x / head for x in work[col]]
        for r in range(n):
            if r != col and work[r][col] != 0.0:
                factor = work[r][col]
                work[r] = [x - factor * y for x, y in zip(work[r], work[col], strict=True)]
    return [row[n:] for row in work]


def read_truss(node_rows: list[dict], member_rows: list[dict], calc_id: str) -> dict:
    """Check the geometry of a truss and return its inverse equilibrium matrix and member lengths."""
    n = len(node_rows)
    if n > MAX_NODES:
        raise CalcError(
            "out_of_scope",
            f"{n} joints given; {calc_id} takes at most {MAX_NODES}.",
            hint="Analyse a larger truss with a frame analysis program.",
        )
    coords = [(row["x"], row["y"]) for row in node_rows]
    members: list[tuple[int, int]] = []
    seen: set[tuple[int, int]] = set()
    for k, row in enumerate(member_rows, start=1):
        a, b = round(row["start"]), round(row["end"])
        if not (1 <= a <= n and 1 <= b <= n):
            raise CalcError(
                "invalid_value",
                f"Member {k} joins joints {a} and {b}, but the joints are numbered 1 to {n}.",
                hint="Number the joints by their row in the nodes table, starting at 1.",
            )
        if a == b or math.dist(coords[a - 1], coords[b - 1]) <= 1e-9:
            raise CalcError(
                "invalid_value",
                f"Member {k} has zero length: its two ends are at the same point.",
                hint="Give two different joints with different coordinates.",
            )
        key = (min(a, b), max(a, b))
        if key in seen:
            raise CalcError(
                "invalid_value",
                f"Member {k} repeats an earlier member between joints {key[0]} and {key[1]}.",
                hint="Enter each member once.",
            )
        seen.add(key)
        members.append((a - 1, b - 1))
    supports = [
        (i, axis)
        for i, row in enumerate(node_rows)
        for axis, name in enumerate(("restraint_x", "restraint_y"))
        if round(row[name]) == 1
    ]
    m, r = len(members), len(supports)
    if m + r != 2 * n:
        kind = "a mechanism (too few members or supports)" if m + r < 2 * n else "statically indeterminate"
        raise CalcError(
            "out_of_scope",
            f"{m} members + {r} reaction components = {m + r}, but 2 × {n} joints = {2 * n}: the truss is {kind}.",
            hint="A truss that joint equilibrium alone can solve has members + reactions = 2 × joints. "
            "A simply supported truss has 3 reaction components.",
        )
    lengths = [math.dist(coords[a], coords[b]) for a, b in members]
    matrix = [[0.0] * (2 * n) for _ in range(2 * n)]
    for j, (a, b) in enumerate(members):
        cx = (coords[b][0] - coords[a][0]) / lengths[j]
        cy = (coords[b][1] - coords[a][1]) / lengths[j]
        matrix[2 * a][j], matrix[2 * a + 1][j] = cx, cy
        matrix[2 * b][j], matrix[2 * b + 1][j] = -cx, -cy
    for j, (i, axis) in enumerate(supports, start=m):
        matrix[2 * i + axis][j] = 1.0
    inverse = _invert(matrix)
    if inverse is None:
        raise CalcError(
            "invalid_value",
            "The joint equilibrium equations are not independent: the truss is unstable (a mechanism) even "
            "though the member count is right.",
            hint="Check for a panel without a diagonal, supports that are all parallel or concurrent, or a "
            "part of the truss with too many members while another part has too few.",
        )
    return {"members": members, "supports": supports, "lengths": lengths, "inverse": inverse}


def solve(truss: dict, loads: list[float]) -> tuple[list[float], list[float]]:
    """Member forces (tension positive) and reaction components for joint loads [Px1, Py1, Px2, ...]."""
    unknowns = [-sum(c * p for c, p in zip(row, loads, strict=True)) for row in truss["inverse"]]
    m = len(truss["members"])
    return unknowns[:m], unknowns[m:]


def joint_loads(node_rows: list[dict]) -> list[float]:
    return [row[name] for row in node_rows for name in ("load_x", "load_y")]


def _first(values: list[float], target: float) -> int:
    """Index of the first value equal to the target within rounding."""
    return next(i for i, x in enumerate(values) if abs(x - target) <= 1e-9 * abs(target))


def _formula(v, ctx):
    truss = read_truss(v["nodes"], v["members"], CALC_ID)
    loads = joint_loads(v["nodes"])
    if all(p == 0.0 for p in loads):
        raise CalcError(
            "invalid_value",
            "No joint carries a load.",
            hint="Give load_x or load_y on at least one joint; a downward load is a negative load_y.",
        )
    forces, reactions = solve(truss, loads)
    m = len(forces)
    report = round(v["report_member"])
    if not 1 <= report <= m:
        raise CalcError(
            "invalid_value",
            f"report_member is {report}, but the members are numbered 1 to {m}.",
            hint="Give the row number of the member in the members table.",
        )
    biggest = max(abs(x) for x in forces + reactions) or 1.0
    forces = [0.0 if abs(f) < 1e-9 * biggest else f for f in forces]
    tension = max(forces)
    compression = min(forces)
    rx = sum(val for val, (_, axis) in zip(reactions, truss["supports"], strict=True) if axis == 0)
    ry = sum(val for val, (_, axis) in zip(reactions, truss["supports"], strict=True) if axis == 1)
    vertical = [
        0.0 if abs(val) < 1e-9 * biggest else val
        for val, (_, axis) in zip(reactions, truss["supports"], strict=True)
        if axis == 1
    ]
    if any(val < -1e-9 * biggest for val in vertical):
        ctx.warn(
            "uplift_at_support",
            "A vertical reaction is negative: the support must hold the truss down.",
        )
    return {
        "member_force": forces[report - 1],
        "member_length": truss["lengths"][report - 1],
        "max_tension": max(tension, 0.0),
        "max_tension_member": float(_first(forces, tension) + 1) if tension > 0.0 else 0.0,
        "max_compression": max(0.0, -compression),
        "max_compression_member": float(_first(forces, compression) + 1) if compression < 0.0 else 0.0,
        "zero_force_members": float(sum(1 for f in forces if f == 0.0)),
        "max_vertical_reaction": max(vertical) if vertical else 0.0,
        "min_vertical_reaction": min(vertical) if vertical else 0.0,
        "total_horizontal_reaction": 0.0 if abs(rx) < 1e-9 * biggest else rx,
        "total_vertical_reaction": 0.0 if abs(ry) < 1e-9 * biggest else ry,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Member forces of a statically determinate plane truss",
        version="1.0.0",
        summary=(
            "Axial forces in every member of a pin-jointed plane truss of any shape, with its support "
            "reactions, from the equilibrium of the joints. The joints are given with their coordinates, "
            "loads and supports, and the members by the joints they connect. Returns the force in a chosen "
            "member, the largest tension and compression and the members they occur in, the number of "
            "zero-force members and the reactions. Rejects mechanisms and statically indeterminate trusses."
        ),
        keywords=(
            "truss member forces",
            "method of joints",
            "method of sections",
            "pin-jointed truss analysis",
            "statically determinate truss",
            "zero force members",
            "桁架内力",
            "节点法",
            "截面法",
            "静定桁架",
            "零杆",
        ),
        inputs=(
            Param(
                "nodes",
                "Joints of the truss, one per row. Members refer to the joints by row number, starting at 1.",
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
                ),
            ),
            Param(
                "report_member",
                "Row number of the member whose force is reported.",
                symbol="j",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="The first member in the table is reported when none is chosen.",
            ),
        ),
        outputs=(
            Output("member_force", "Axial force in the chosen member; tension positive.", "kN", "N_j"),
            Output("max_tension", "Largest tension in any member.", "kN", "N_t"),
            Output("max_tension_member", "Row number of the member with the largest tension (0 if none)."),
            Output("max_compression", "Largest compression in any member, as a magnitude.", "kN", "N_c"),
            Output("max_compression_member", "Row number of the member with the largest compression (0 if none)."),
            Output("max_vertical_reaction", "Largest vertical reaction component, upward positive.", "kN", "R_max"),
            Output("zero_force_members", "Number of members with no force under this loading."),
            Output("member_length", "Length of the chosen member.", "m", "L_j", intermediate=True),
            Output(
                "min_vertical_reaction",
                "Smallest vertical reaction component; negative means uplift.",
                "kN",
                intermediate=True,
            ),
            Output("total_horizontal_reaction", "Sum of the horizontal reactions.", "kN", intermediate=True),
            Output("total_vertical_reaction", "Sum of the vertical reactions.", "kN", intermediate=True),
        ),
        formulas=(
            "m + r = 2·n",
            "Σ N_j·cos α_j + R_x + P_x = 0",
            "Σ N_j·sin α_j + R_y + P_y = 0",
        ),
        assumptions=(
            "Members are straight, pin-ended and loaded only at the joints, so each carries axial force only.",
            "n is the number of joints, m the number of members and r the number of reaction components; "
            "α_j is the direction of member j leaving the joint.",
            "Loads on a member between joints (self-weight, purlins off the panel points) are shared to its "
            "two end joints before entry; the local bending they cause is checked separately.",
        ),
        limitations=(
            "Statically indeterminate trusses (redundant members or supports) and inclined roller supports "
            "are not covered.",
            f"At most {MAX_NODES} joints.",
            "Member design is not included: check tension members with the tension calculations and "
            "compression members for buckling over their own length.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9003", "mechanical/G-2101", "mechanical/G-2201"),
        formula=_formula,
    )
)
