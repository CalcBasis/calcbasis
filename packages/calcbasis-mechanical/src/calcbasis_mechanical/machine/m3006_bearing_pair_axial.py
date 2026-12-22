"""mechanical/M-3006 — axial loads in a pair of angular contact ball or tapered roller bearings."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import optional

CALC_ID = "mechanical/M-3006"
NTN = Source(
    title="NTN: Ball and Roller Bearings, catalogue 2203/E",
    publisher="NTN Corporation",
    license_status="cite_only",
    section="4.3, equation 4.33 and table 4.7 (page A-42)",
    url="https://ntnamericas.com/wp-content/uploads/2020/12/2203E_Web.pdf",
    note="Read for the axial force 0.5·F_r/Y that a radial load induces in a bearing without preload.",
)
STATICS = Source(
    title="Balance of the shaft between two inclined bearings",
    license_status="own_derivation",
    note="Each bearing can only push the shaft away from its cup and needs at least its induced force to keep half of the rolling "
    "elements loaded. The bearing that the outer force presses together takes the sum, unless its own induced force is larger.",
)


def _load(side: str) -> tuple[Param, ...]:
    return (
        Param(
            f"radial_load_{side.lower()}",
            f"Radial load of bearing {side}.",
            unit="kN",
            symbol=f"F_r{side}",
            hard_min=0.0,
        ),
        optional(
            f"thrust_factor_{side.lower()}",
            f"Factor Y of bearing {side} for F_a/F_r > e, from the catalogue; about 0.4·cot α.",
            None,
            f"Y_{side}",
        ),
        optional(
            f"induced_ratio_{side.lower()}",
            f"Induced axial force over radial load of bearing {side}, if the maker states it. Instead of Y.",
            None,
            f"s_{side}",
        ),
    )


def _ratio(v, side: str) -> float:
    factor, ratio = v[f"thrust_factor_{side}"], v[f"induced_ratio_{side}"]
    if (factor is None) == (ratio is None):
        raise CalcError(
            "missing_input" if factor is None else "conflicting_inputs",
            f"{CALC_ID}: give exactly one of thrust_factor_{side} and induced_ratio_{side}.",
            hint="Y stands in the bearing catalogue, next to e and C.",
        )
    return ratio if factor is None else 0.5 / factor


def _formula(v, ctx):
    ratio_a, ratio_b = _ratio(v, "a"), _ratio(v, "b")
    own_a, own_b = ratio_a * v["radial_load_a"], ratio_b * v["radial_load_b"]
    outer = v["axial_force"]
    if own_a == own_b == outer == 0.0:
        raise CalcError(
            "missing_input", f"{CALC_ID}: there is no load.", hint="Give the radial loads and the axial force."
        )
    axial_a = max(own_a, own_b + outer)
    axial_b = max(own_b, own_a - outer)
    out = {
        "induced_force_a": own_a,
        "induced_force_b": own_b,
        "axial_load_a": axial_a,
        "axial_load_b": axial_b,
    }
    for side, axial, own in (("a", axial_a, own_a), ("b", axial_b, own_b)):
        radial, factor = v[f"radial_load_{side}"], v[f"thrust_factor_{side}"]
        if radial > 0.0:
            out[f"load_ratio_{side}"] = axial / radial
        if factor is not None:
            # tapered roller bearings, ISO 281: X = 0.4 above e = 1.5·tan α = 0.6/Y
            out[f"equivalent_load_{side}"] = (
                0.4 * radial + factor * axial if axial * factor > 0.6 * radial * (1.0 + 1e-12) else radial
            )
        if radial == 0.0 and axial == 0.0:
            ctx.warn(
                "unloaded",
                f"Bearing {side.upper()} carries no load at all. Its rolling elements slide; preload the pair.",
            )
        elif radial > 0.0 and axial > 1.0001 * own and own > 0.0 and axial > 3.0 * radial:
            ctx.warn(
                "mostly_axial", f"Bearing {side.upper()} is loaded almost only axially. Check that it is made for that."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial loads in a pair of angular contact bearings",
        version="1.0.0",
        summary="Induced axial forces and resulting axial loads of two angular contact ball or tapered roller bearings, back to back "
        "or face to face, from the radial loads and the outer axial force.",
        keywords=(
            "induced thrust tapered roller bearing",
            "angular contact bearing pair",
            "axial load of tapered bearings",
            "back-to-back face-to-face",
            "internal axial force bearing",
            "derived axial force",
            "派生轴向力",
            "圆锥滚子轴承轴向力",
            "角接触轴承成对安装",
            "背对背 面对面",
            "内部轴向力",
        ),
        inputs=(
            *_load("A"),
            *_load("B"),
            Param(
                "axial_force",
                "Outer axial force on the shaft. Positive if it presses bearing A together, negative for bearing B.",
                unit="kN",
                symbol="K_a",
                default=0.0,
                default_reason="no outer axial force",
            ),
        ),
        outputs=(
            Output("axial_load_a", "Axial load of bearing A.", "kN", "F_aA"),
            Output("axial_load_b", "Axial load of bearing B.", "kN", "F_aB"),
            Output("induced_force_a", "Axial force that the radial load induces in bearing A.", "kN", "S_A"),
            Output("induced_force_b", "The same in bearing B.", "kN", "S_B"),
            Output("load_ratio_a", "Axial over radial load, to compare with e (bearing A).", "1", "F_aA/F_rA"),
            Output("load_ratio_b", "The same for bearing B.", "1", "F_aB/F_rB"),
            Output("equivalent_load_a", "Dynamic equivalent load of bearing A, single-row tapered.", "kN", "P_A"),
            Output("equivalent_load_b", "Dynamic equivalent load of bearing B, single-row tapered.", "kN", "P_B"),
        ),
        formulas=(
            "S_A = 0.5·F_rA/Y_A, S_B = 0.5·F_rB/Y_B, or S = s·F_r",
            "F_aA = max(S_A, S_B + K_a)",
            "F_aB = max(S_B, S_A − K_a)",
            "P = 0.4·F_r + Y·F_a if F_a/F_r > e = 0.6/Y, else P = F_r (tapered roller bearings)",
        ),
        assumptions=(
            "Two single bearings with contact angles in opposite directions, set without play and without preload.",
            "Stiff shaft and housing.",
            "Half of the rolling elements of each bearing are loaded.",
        ),
        limitations=(
            "The equivalent loads hold for single-row tapered roller bearings only. For ball bearings use mechanical/M-3106 with "
            "the axial loads found here.",
            "For ball bearings with 40° makers state an induced force of about 1.1 times the radial load; enter it as the ratio.",
            "With preload the loads change with the stiffness of both bearings.",
        ),
        sources=(NTN, STATICS),
        related=("mechanical/M-3106", "mechanical/M-3101", "mechanical/M-2003"),
        formula=_formula,
    )
)
