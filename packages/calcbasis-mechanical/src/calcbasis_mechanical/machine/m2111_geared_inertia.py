"""mechanical/M-2111 — inertia and torsional stiffness of geared shafts referred to one shaft."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/M-2111"

ENERGY = Source(
    title="Inertia and stiffness of geared shafts referred to one speed",
    license_status="own_derivation",
    note="Equal kinetic energy ½·J·ω² gives J' = J·(n_i/n_ref)²; equal strain energy ½·T²/k with T' = T·n_i/n_ref "
    "gives k' = k·(n_i/n_ref)². Shafts in series then add their flexibilities 1/k'.",
)


def _formula(v, ctx):
    reference = v["reference_speed"]
    inertias, flexibilities = [], []
    for row in v["elements"]:
        square = (row["speed"] / reference) ** 2
        inertias.append(row["inertia"] * square)
        flexibilities.append(1.0 / (row["stiffness"] * square) if row["stiffness"] > 0.0 else 0.0)
    total, soft = sum(inertias), sum(flexibilities)
    if total == 0.0 and soft == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no row has an inertia or a stiffness.",
            hint="Give the inertia, the stiffness or both for at least one row.",
        )
    out = {}
    if total > 0.0:
        speed = reference * 0.10471975511965977  # rpm to rad/s
        out["total_inertia"] = total
        out["kinetic_energy"] = 0.5 * total * speed**2 / 1e3
        out["largest_inertia_share"] = max(inertias) / total * 100.0
        out["largest_inertia_row"] = float(inertias.index(max(inertias)) + 1)
    if soft > 0.0:
        out["series_stiffness"] = 1.0 / soft
        out["largest_twist_share"] = max(flexibilities) / soft * 100.0
        out["softest_row"] = float(flexibilities.index(max(flexibilities)) + 1)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Geared shafts: inertia and torsional stiffness referred to one shaft",
        version="1.0.0",
        summary=(
            "Moments of inertia and torsional stiffnesses of shafts that run at different speeds, referred to one "
            "reference shaft with the square of the speed ratio, their total inertia, their stiffness in series, the "
            "stored energy and the part that counts most."
        ),
        keywords=(
            "referred inertia",
            "reflected inertia",
            "equivalent inertia",
            "gear ratio squared",
            "geared system",
            "equivalent stiffness",
            "gearbox inertia",
            "折算惯量",
            "转动惯量折算",
            "刚度折算",
            "等效惯量",
            "齿轮传动系统",
            "传动比平方",
        ),
        inputs=(
            Param(
                "elements",
                "Shafts, gears and rotors, one row each. Leave out what a row does not have.",
                kind="table",
                fields=(
                    Param("speed", "Speed at which the part turns.", unit="rpm", symbol="n_i", hard_min=0.0),
                    Param(
                        "inertia",
                        "Moment of inertia of the part.",
                        unit="kg*m**2",
                        symbol="J_i",
                        default=0.0,
                        default_reason="inertia neglected",
                        hard_min=0.0,
                    ),
                    Param(
                        "stiffness",
                        "Torsional stiffness of the part, in series with the others; 0 for a rigid part.",
                        unit="N*m/rad",
                        symbol="k_i",
                        default=0.0,
                        default_reason="rigid part",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
            ),
            Param(
                "reference_speed",
                "Speed of the shaft to which everything is referred.",
                unit="rpm",
                symbol="n_ref",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_inertia", "Sum of the inertias on the reference shaft.", "kg*m**2", "J_ref"),
            Output("series_stiffness", "Stiffness of all parts in series on the reference shaft.", "N*m/rad", "k_ref"),
            Output("kinetic_energy", "Energy stored at the reference speed.", "kJ", "W"),
            Output("largest_inertia_share", "Share of the row with the largest referred inertia.", "percent"),
            Output("largest_inertia_row", "Row with the largest referred inertia.", "1"),
            Output("largest_twist_share", "Share of the softest row in the twist.", "percent"),
            Output("softest_row", "Row with the smallest referred stiffness.", "1"),
        ),
        formulas=(
            "J_i' = J_i·(n_i/n_ref)²",
            "k_i' = k_i·(n_i/n_ref)²",
            "J_ref = Σ J_i'",
            "1/k_ref = Σ 1/k_i'",
            "W = J_ref·(2π·n_ref/60)²/2",
        ),
        assumptions=("Fixed speed ratios, no slip, no backlash and rigid teeth.",),
        limitations=(
            "Adding all inertias is right for run-up and braking. For a vibration model add only parts that are "
            "rigidly joined, and keep the shafts between them as springs.",
            "Masses that move in a straight line, such as a table on a screw, are not covered.",
            "Gear losses are not included.",
        ),
        sources=(ENERGY,),
        related=("mechanical/M-2110", "mechanical/M-2109", "mechanical/M-2001"),
        formula=_formula,
    )
)
