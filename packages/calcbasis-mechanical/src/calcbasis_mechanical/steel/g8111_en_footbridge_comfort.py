"""mechanical/G-8111 — footbridge comfort screening: frequencies and deck acceleration limits, EN 1990 A2.4.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8111"
VERTICAL_SCREEN = 5.0  # Hz, A2.4.3.2(2)
LATERAL_SCREEN = 2.5  # Hz, A2.4.3.2(2), horizontal and torsional
LIMIT_VERTICAL = 0.7  # m/s², A2.4.3.2(1) note
LIMIT_LATERAL = {"normal": 0.2, "crowd": 0.4}
WALK_VERTICAL = (1.0, 3.0)  # Hz, EN 1991-2 5.7(2) note
WALK_LATERAL = (0.5, 1.5)
JOGGING = 3.0

EN_1990 = Source(
    title="EN 1990:2002+A1:2005, Eurocode: Basis of structural design, annex A2",
    publisher="CEN",
    license_status="method_cited",
    section="A2.4.3.1 and A2.4.3.2",
    note="Comfort criteria as maximum deck accelerations, recommended values 0.7 m/s² vertical, 0.2 m/s² horizontal "
    "for normal use and 0.4 m/s² for exceptional crowd conditions (national annex or project may change them); a "
    "verification is needed when the fundamental frequency is below 5 Hz vertical or 2.5 Hz horizontal (lateral) "
    "and torsional. Persistent design situation: a group of about 8 to 15 persons walking normally. Method cited; "
    "text not reproduced. Checked against a public copy of BS EN 1990:2002+A1:2005 (printed pages 77 and 78) on "
    "2026-12-21.",
)
EN_1991_2 = Source(
    title="EN 1991-2:2003, Eurocode 1: Actions on structures, part 2: Traffic loads on bridges",
    publisher="CEN",
    license_status="method_cited",
    section="5.7(2) note",
    note="A pedestrian walking normally exerts vertical periodic forces at 1 to 3 Hz and horizontal ones at 0.5 to "
    "1.5 Hz; groups of joggers may cross at 3 Hz. The dynamic load models are left to the national annex or the "
    "project. Method cited; text not reproduced. Checked against a public copy of EN 1991-2:2003 (printed page 65) "
    "on 2026-12-21.",
)


def _in(f: float, band: tuple[float, float]) -> bool:
    return band[0] <= f <= band[1]


def _formula(v, ctx):
    fv, fh, ft = v["vertical_frequency"], v["lateral_frequency"], v["torsional_frequency"]
    lateral_limit = LIMIT_LATERAL[v["traffic"]]
    v_limit = v["vertical_limit"] if v["vertical_limit"] is not None else LIMIT_VERTICAL
    h_limit = v["lateral_limit"] if v["lateral_limit"] is not None else lateral_limit
    out = {
        "vertical_check_needed": 1.0 if fv < VERTICAL_SCREEN else 0.0,
        "vertical_acceleration_limit": v_limit,
        "lateral_acceleration_limit": h_limit,
    }
    if fh is not None:
        out["lateral_check_needed"] = 1.0 if fh < LATERAL_SCREEN else 0.0
    if ft is not None:
        out["torsional_check_needed"] = 1.0 if ft < LATERAL_SCREEN else 0.0
    if _in(fv, WALK_VERTICAL):
        ctx.warn(
            "vertical_walking_range",
            f"The vertical frequency {fv:.2f} Hz lies in the 1 to 3 Hz range of normal walking (EN 1991-2 5.7): "
            "resonance with pedestrians is likely.",
        )
    elif JOGGING < fv <= JOGGING + 0.5:
        ctx.warn(
            "jogging_range", f"The vertical frequency {fv:.2f} Hz is just above 3 Hz, close to the pace of joggers."
        )
    if fh is not None and _in(fh, WALK_LATERAL):
        ctx.warn(
            "lateral_walking_range",
            f"The lateral frequency {fh:.2f} Hz lies in the 0.5 to 1.5 Hz range of the horizontal walking force.",
        )
    if v["vertical_acceleration"] is not None:
        out["vertical_ratio"] = v["vertical_acceleration"] / v_limit
    if v["lateral_acceleration"] is not None:
        out["lateral_ratio"] = v["lateral_acceleration"] / h_limit
    worst = max(out.get("vertical_ratio", 0.0), out.get("lateral_ratio", 0.0))
    if worst > 1.0:
        ctx.warn("comfort_exceeded", f"A deck acceleration exceeds its comfort limit ({worst:.2f} times).")
    needs = out["vertical_check_needed"] + out.get("lateral_check_needed", 0.0) + out.get("torsional_check_needed", 0.0)
    if needs > 0 and v["vertical_acceleration"] is None and v["lateral_acceleration"] is None:
        ctx.warn(
            "acceleration_needed",
            "A frequency is below the A2.4.3.2(2) threshold: compute the deck acceleration under the pedestrian model "
            "agreed for the project and enter it to compare with the limit.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Footbridge pedestrian comfort: frequency screening and acceleration limits (EN 1990 A2)",
        version="1.0.0",
        summary=(
            "Screens a footbridge for pedestrian-induced vibration by EN 1990 annex A2.4.3: a comfort check is "
            "needed when the fundamental frequency is below 5 Hz vertically or 2.5 Hz laterally or in torsion. It "
            "flags frequencies in the walking ranges of EN 1991-2 5.7 (1 to 3 Hz vertical, 0.5 to 1.5 Hz lateral, "
            "joggers near 3 Hz) and compares deck accelerations from your own dynamic analysis with the recommended "
            "limits of 0.7 m/s² vertical and 0.2 or 0.4 m/s² lateral."
        ),
        keywords=(
            "footbridge",
            "pedestrian bridge",
            "pedestrian comfort",
            "footbridge vibration",
            "deck acceleration",
            "EN 1990 annex A2",
            "人行天桥",
            "人行桥振动",
            "行人舒适度",
            "天桥加速度限值",
        ),
        inputs=(
            Param(
                "vertical_frequency",
                "Fundamental vertical frequency of the deck.",
                unit="Hz",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lateral_frequency",
                "Fundamental horizontal (lateral) frequency of the deck.",
                unit="Hz",
                symbol="f_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torsional_frequency",
                "Fundamental torsional frequency of the deck.",
                unit="Hz",
                symbol="f_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "traffic",
                "Lateral comfort case: normal use or exceptional crowd conditions.",
                kind="choice",
                choices=("normal", "crowd"),
                default="normal",
                default_reason="normal use, the stricter recommended lateral limit",
            ),
            Param(
                "vertical_acceleration",
                "Peak vertical deck acceleration from your own dynamic analysis.",
                unit="m/s**2",
                symbol="a_v",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "lateral_acceleration",
                "Peak lateral deck acceleration from your own dynamic analysis.",
                unit="m/s**2",
                symbol="a_h",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "vertical_limit",
                "Vertical acceleration limit set by the national annex or the project.",
                unit="m/s**2",
                symbol="a_v,max",
                required=False,
                default=None,
                default_reason="0.7 m/s², the value recommended in the A2.4.3.2(1) note",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lateral_limit",
                "Lateral acceleration limit set by the national annex or the project.",
                unit="m/s**2",
                symbol="a_h,max",
                required=False,
                default=None,
                default_reason="0.2 m/s² for normal use or 0.4 m/s² for crowds, as recommended",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("vertical_check_needed", "1 if f_v < 5 Hz.", "1"),
            Output("lateral_check_needed", "1 if f_h < 2.5 Hz.", "1"),
            Output("torsional_check_needed", "1 if f_t < 2.5 Hz.", "1"),
            Output("vertical_ratio", "a_v over the vertical limit.", "1"),
            Output("lateral_ratio", "a_h over the lateral limit.", "1"),
            Output("vertical_acceleration_limit", "Vertical limit used.", "m/s**2", "a_v,max"),
            Output("lateral_acceleration_limit", "Lateral limit used.", "m/s**2", "a_h,max"),
        ),  # fmt: skip
        formulas=(
            "check needed if  f_v < 5 Hz;   f_h < 2.5 Hz;   f_t < 2.5 Hz",
            "a_v ≤ 0.7 m/s²",
            "a_h ≤ 0.2 m/s² (normal use),   0.4 m/s² (exceptional crowd)",
            "walking:  1 to 3 Hz vertical,  0.5 to 1.5 Hz lateral;  joggers about 3 Hz",
        ),
        assumptions=(
            "The limits are the recommended values; enter national annex or project values where they differ.",
            "Accelerations come from your own analysis under the pedestrian model agreed for the project.",
        ),
        limitations=(
            "No pedestrian load model or response calculation: EN 1991-2 5.7 leaves the model to the national annex "
            "or the project, and the Sétra guide and AISC Design Guide 11 are not covered.",
            "Festive or choreographic events and wind-induced vibration need special studies.",
        ),
        sources=(EN_1990, EN_1991_2),
        related=("mechanical/G-8101", "mechanical/G-9403"),
        formula=_formula,
    )
)
