"""mechanical/P-128 — resistance data for pipe fittings and valves: Crane L/D, Hooper 2-K, Darby 3-K."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-128"

# Per fitting: Crane equivalent length in pipe diameters (K = n·f_T), Hooper (K1, K∞), Darby (K1, Ki, Kd).
# None where the source has no entry for that fitting.
FITTINGS: dict[str, tuple[float | None, tuple[float, float] | None, tuple[float, float, float] | None]] = {
    "elbow_90_threaded": (30.0, (800.0, 0.40), (800.0, 0.14, 4.0)),
    "elbow_90_welded_r1d": (20.0, (800.0, 0.25), (800.0, 0.091, 4.0)),
    "elbow_90_long_radius_r1_5d": (14.0, (800.0, 0.20), (800.0, 0.071, 4.2)),
    "bend_90_r2d": (12.0, None, (800.0, 0.056, 3.9)),
    "bend_90_r4d": (14.0, None, (800.0, 0.066, 3.9)),
    "bend_90_r6d": (17.0, None, (800.0, 0.075, 4.2)),
    "miter_90_1_weld": (60.0, (1000.0, 1.15), (1000.0, 0.27, 4.0)),
    "miter_90_2_welds": (None, (800.0, 0.35), (800.0, 0.068, 4.1)),
    "miter_90_3_welds": (None, (800.0, 0.30), (800.0, 0.035, 4.2)),
    "elbow_45": (16.0, (500.0, 0.20), (500.0, 0.071, 4.2)),
    "elbow_45_long_radius": (None, (500.0, 0.15), (500.0, 0.052, 4.0)),
    "miter_45_1_weld": (15.0, (500.0, 0.25), (500.0, 0.086, 4.0)),
    "return_bend_180_threaded": (50.0, (1000.0, 0.60), (1000.0, 0.23, 4.0)),
    "return_bend_180_welded_r1d": (None, (1000.0, 0.35), (1000.0, 0.12, 4.0)),
    "return_bend_180_long_radius": (None, (1000.0, 0.30), (1000.0, 0.10, 4.0)),
    "tee_branch_threaded": (60.0, (500.0, 0.70), (500.0, 0.274, 4.0)),
    "tee_branch_welded": (60.0, (800.0, 0.80), (800.0, 0.28, 4.0)),
    "tee_branch_stub_in": (None, (1000.0, 1.00), (1000.0, 0.34, 4.0)),
    "tee_run_threaded": (20.0, (200.0, 0.10), (200.0, 0.091, 4.0)),
    "tee_run_welded": (20.0, (150.0, 0.05), (150.0, 0.05, 4.0)),
    "tee_run_stub_in": (None, (100.0, 0.0), (100.0, 0.0, 0.0)),
    "gate_valve": (8.0, (300.0, 0.10), (300.0, 0.037, 3.9)),
    "ball_valve": (3.0, (300.0, 0.10), (300.0, 0.017, 3.5)),
    "plug_valve": (18.0, (300.0, 0.10), (300.0, 0.084, 3.9)),
    "globe_valve": (340.0, (1500.0, 4.0), (1500.0, 1.7, 3.6)),
    "angle_valve": (150.0, (1000.0, 2.0), (1000.0, 0.69, 4.0)),
    "y_pattern_globe_valve": (55.0, None, (950.0, 0.25, 4.0)),
    "diaphragm_valve_weir": (149.0, (1000.0, 2.0), (1000.0, 0.69, 4.9)),
    "butterfly_valve": (45.0, (800.0, 0.25), None),
    "swing_check_valve": (100.0, (1500.0, 1.5), (1500.0, 0.46, 4.0)),
    "lift_check_valve": (600.0, (2000.0, 10.0), (2000.0, 2.85, 3.8)),
    "tilting_disc_check_valve": (None, (1000.0, 0.5), None),
}

CRANE = Source(
    title="Crane Co., Flow of Fluids Through Valves, Fittings, and Pipe, Technical Paper No. 410",
    license_status="method_cited",
    note="Resistance of a fitting as K = n·f_T, n being its equivalent length in pipe diameters. The n values "
    "here are the representative ones for fully open, full-bore valves and standard fittings, entered from "
    "memory of the paper's appendix A and compared, where they overlap, with the open-source fluids library; "
    "they were not re-read against the paper. The butterfly value (45) is for sizes up to DN 200; Crane gives "
    "35 for DN 250 to 350 and 25 for DN 400 to 600.",
)
HOOPER = Source(
    title="Hooper, W. B., The two-K method predicts head losses in pipe fittings, Chemical Engineering 88 "
    "(24 Aug 1981) 96–100",
    license_status="method_cited",
    note="K1 and K∞ per fitting. Values checked on 2026-12-15 against two secondary tabulations (the Neutrium "
    "article on the 2-K method and the MIT-licensed fluids library), not against the paper.",
)
DARBY = Source(
    title="Darby, R., Chemical Engineering Fluid Mechanics, 2nd ed., Marcel Dekker (2001), 3-K method table; "
    "also Darby, R., Correlate pressure drops through fittings, Chemical Engineering 106 (July 1999) 101–104",
    license_status="method_cited",
    note="K1, Ki and Kd per fitting, Kd for the nominal size in inches. Values checked on 2026-12-15 against "
    "two secondary tabulations (the Neutrium article on the 3-K method and the MIT-licensed fluids library), "
    "which agree with each other on every row; not checked against the book.",
)


def _formula(v, ctx):
    crane, hooper, darby = FITTINGS[v["fitting"]]
    out = {}
    missing = []
    if crane is None:
        missing.append("Crane L/D")
    else:
        out["crane_l_over_d"] = crane
    if hooper is None:
        missing.append("Hooper 2-K")
    else:
        out["hooper_k1"], out["hooper_k_inf"] = hooper
    if darby is None:
        missing.append("Darby 3-K")
    else:
        out["darby_k1"], out["darby_ki"], out["darby_kd"] = darby
    if missing:
        ctx.warn(
            "no_entry",
            f"No {' or '.join(missing)} entry is held for {v['fitting']}; the corresponding outputs are left out.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fitting and valve resistance data (Crane L/D, 2-K, 3-K)",
        version="1.0.0",
        summary=(
            "Look-up of the resistance data of common pipe fittings and valves in three published forms: the "
            "Crane equivalent length in pipe diameters (K = n·f_T), the Hooper 2-K coefficients K1 and K∞, and "
            "the Darby 3-K coefficients K1, Ki and Kd. The numbers feed mechanical/P-309 and P-310, which turn "
            "them into a resistance coefficient K for a given size and Reynolds number."
        ),
        keywords=(
            "fitting loss coefficient",
            "K factor elbow",
            "equivalent length",
            "L/D",
            "2-K method",
            "3-K method",
            "Hooper",
            "Darby",
            "Crane",
            "valve resistance",
            "管件阻力系数",
            "局部阻力系数",
            "当量长度",
            "弯头阻力",
            "阀门阻力",
        ),
        inputs=(
            Param(
                "fitting",
                "Fitting or valve. Valves are fully open and full bore. 'welded' covers flanged and butt-welded "
                "fittings; r1d, r2d and so on give the bend radius in pipe diameters.",
                kind="choice",
                choices=tuple(FITTINGS),
            ),
        ),
        outputs=(
            Output("crane_l_over_d", "Crane equivalent length in pipe diameters, n in K = n·f_T.", "1", "n"),
            Output("hooper_k1", "Hooper 2-K coefficient K1.", "1", "K_1"),
            Output("hooper_k_inf", "Hooper 2-K coefficient K∞.", "1", "K_∞"),
            Output("darby_k1", "Darby 3-K coefficient K1.", "1"),
            Output("darby_ki", "Darby 3-K coefficient Ki.", "1", "K_i"),
            Output("darby_kd", "Darby 3-K coefficient Kd, for the nominal size in inches.", "1", "K_d"),
        ),
        formulas=(
            "look-up of n, (K_1, K_∞) and (K_1, K_i, K_d) by fitting",
            "K = n·f_T  (Crane, mechanical/P-309)",
            "K = K_1/Re + K_∞·(1 + 1/d_in)  (Hooper, mechanical/P-310)",
            "K = K_1/Re + K_i·(1 + K_d/D_n^0.3)  (Darby, mechanical/P-310)",
        ),
        assumptions=(
            "Standard commercial fittings; valves fully open with a full-size port.",
            "The three sources group fittings slightly differently; each key is matched to the nearest row.",
        ),
        limitations=(
            "Representative values only: real valves vary widely by maker, so use the maker's Cv or Kv "
            "(mechanical/P-314) where it is known.",
            "Not for partly open valves, reduced-port valves, or tees with divided flow.",
            "Data were taken from secondary tabulations or memory as stated under sources.",
        ),
        sources=(CRANE, HOOPER, DARBY),
        related=("mechanical/P-309", "mechanical/P-310", "mechanical/P-320"),
        formula=_formula,
    )
)
