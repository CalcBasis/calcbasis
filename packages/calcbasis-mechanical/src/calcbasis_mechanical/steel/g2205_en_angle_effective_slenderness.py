"""mechanical/G-2205 — effective slenderness of angles used as web members, EN 1993-1-1 annex BB.1.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2205"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_COEFF = {"v": 0.35, "y": 0.50, "z": 0.50}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="Annex BB.1.2",
    note="For angles used as web members with appropriately fixed ends (at least two bolts or welding), the "
    "eccentricities may be neglected and the effective slenderness taken as λ̄_eff,v = 0.35 + 0.7·λ̄_v, "
    "λ̄_eff,y = 0.50 + 0.7·λ̄_y and λ̄_eff,z = 0.50 + 0.7·λ̄_z. Method cited; text not reproduced. Written from "
    "memory.",
)


def effective_slenderness(axis: str, slenderness: float) -> float:
    """λ̄_eff for buckling about axis v, y or z."""
    return _COEFF[axis] + 0.7 * slenderness


def _formula(v, ctx):
    out = {}
    largest = 0.0
    for axis in ("v", "y", "z"):
        value = v[f"slenderness_{axis}"]
        if value is not None:
            out[f"effective_slenderness_{axis}"] = effective_slenderness(axis, value)
            largest = max(largest, out[f"effective_slenderness_{axis}"])
    out["governing_slenderness"] = largest
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective slenderness of angle web members (EN 1993-1-1 BB.1.2)",
        version="1.0.0",
        summary=(
            "Effective non-dimensional slenderness of a single angle used as a web or bracing member of a truss, "
            "by annex BB.1.2 of Eurocode 3. The formulae allow for the end fixity and for the eccentricity of the "
            "connection in one step, so the angle can then be checked as an axially loaded strut with the "
            "ordinary buckling curves."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "BB.1.2",
            "angle strut",
            "effective slenderness",
            "web member",
            "bracing angle",
            "truss diagonal",
            "欧标",
            "角钢受压",
            "有效长细比",
            "腹杆",
            "支撑杆",
        ),
        inputs=(
            Param(
                "slenderness_v",
                "λ̄_v: non-dimensional slenderness for buckling about the minor principal axis v-v, from the "
                "system length.",
                symbol="λ̄_v",
                **_POS,
            ),
            Param(
                "slenderness_y",
                "λ̄_y for buckling about the y-y axis parallel to a leg. Optional.",
                symbol="λ̄_y",
                required=False,
                **_POS,
            ),
            Param(
                "slenderness_z",
                "λ̄_z for buckling about the z-z axis parallel to the other leg. Optional.",
                symbol="λ̄_z",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("governing_slenderness", "Largest of the effective slendernesses given.", "1", "λ̄_eff"),
            Output("effective_slenderness_v", "0.35 + 0.7·λ̄_v.", "1", intermediate=True),
            Output("effective_slenderness_y", "0.50 + 0.7·λ̄_y.", "1", intermediate=True),
            Output("effective_slenderness_z", "0.50 + 0.7·λ̄_z.", "1", intermediate=True),
        ),
        formulas=(
            "λ̄_eff,v = 0.35 + 0.7·λ̄_v",
            "λ̄_eff,y = 0.50 + 0.7·λ̄_y",
            "λ̄_eff,z = 0.50 + 0.7·λ̄_z",
        ),
        assumptions=(
            "Each end is fixed by at least two bolts in line or by welding, and the chords give adequate end "
            "restraint.",
        ),
        limitations=(
            "With a single bolt at each end the eccentricity must be taken into account and the system length "
            "used as the buckling length; these formulae do not apply.",
            "The buckling resistance itself follows from clause 6.3.1 with the effective slenderness (G-2202).",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-2202", "mechanical/G-2203", "mechanical/G-2103"),
        formula=_formula,
    )
)
