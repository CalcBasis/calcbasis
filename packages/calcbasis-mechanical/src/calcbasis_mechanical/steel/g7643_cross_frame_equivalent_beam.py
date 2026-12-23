"""mechanical/G-7643 — equivalent beam and member forces of a truss cross-frame in 2D bridge models, after the FHWA superstructure manual 4.5.3.2.2.5.3."""

from __future__ import annotations

from math import hypot

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7643"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    e, s, h = v["elastic_modulus"], v["length"], v["height"]
    factor = v["stiffness_factor"]
    a1, a2, ad = (factor * v[n] for n in ("chord_area_1", "chord_area_2", "diagonal_area"))
    x_type = v["frame_type"] == "x_frame"
    ld = hypot(h, s if x_type else s / 2.0)
    if x_type:
        # right end free with a stiff girder web: the two corners move down together
        k1, k2, kd = a1 / s, a2 / s, ad / ld
        c, n = s / ld, h / ld
        t1, t2 = k1 + kd * c**2, k2 + kd * c**2
        shear = 1.0 / (kd * n**2 * (k1 / t1 + k2 / t2))
        sigma = 1.0 / t1 + 1.0 / t2
        coupled = kd * c * n
        drop = coupled * sigma / (2.0 * kd * n**2 - coupled**2 * sigma)
        turn = sigma * (1.0 + coupled * drop)
    else:
        turn = s / a1 + s / a2
        shear = (s / h) ** 2 * (s / 2.0) / a1 + (s / (2.0 * h)) ** 2 * s / a2 + 2.0 * (ld / h) ** 2 * ld / ad
    inertia = h**2 * s / turn
    left = shear - s**3 / (3.0 * inertia)
    if left <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no shear area can match this frame. No result is returned.",
            hint="The diagonals are too stiff beside the chords. Model the cross-frame with its members.",
        )
    out = {
        "equivalent_inertia": inertia / 1e4,
        "equivalent_shear_area": 2.6 * s / left,
        "shear_flexibility": shear / e * 1000.0,
        "diagonal_length": ld,
    }
    if v["end_shear"] is not None:
        force, first = v["end_shear"], v["end_moment_1"]
        if first is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the member forces need end_moment_1 with the shear. No result is returned.",
                hint="Take the shear and the moment of the same load case from the 2D model.",
            )
        second = v["end_moment_2"] if v["end_moment_2"] is not None else force * s / 1000.0 - first
        diagonal = force * ld / h / (2.0 if x_type else 1.0)
        part = force * s / (2.0 * h)
        ends = (part - first * 1000.0 / h, second * 1000.0 / h - part)
        out |= {
            "diagonal_force": abs(diagonal),
            "chord_force": max(abs(ends[0]), abs(ends[1])),
            "chord_force_1": ends[0],
            "chord_force_2": ends[1],
            "far_moment": second,
        }
        if not x_type:
            out["split_chord_force"] = max(abs(first), abs(second)) * 1000.0 / h
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Truss cross-frame of a bridge as an equivalent beam: inertia, shear area and member forces",
        version="1.0.0",
        summary="Moment of inertia and shear area of a beam that stands in for an X- or K-type cross-frame in a 2D grid model, and the chord and diagonal forces from the end shear and moments of that beam.",
        keywords=(
            "equivalent beam stiffness truss cross-frame 2D analysis",
            "Timoshenko beam cross-frame equivalent shear area",
            "cross-frame member forces from grid analysis shear and moment",
            "single angle cross-frame stiffness 0.65 AE",
            "横联 等效梁 惯性矩 剪切面积",
            "桁架式横联 梁格模型 刚度",
            "横联 杆件内力 剪力 弯矩 梁格",
        ),
        inputs=(
            Param(
                "frame_type",
                "Shape of the cross-frame, with both chords. In an X-frame both diagonals work. In a K-frame the diagonals meet at the middle of chord 1.",
                kind="choice",
                choices=("x_frame", "k_frame"),
            ),
            Param("length", "Length of the cross-frame between the girder webs.", unit="mm", symbol="S", **_POS),
            Param("height", "Distance between the chords.", unit="mm", symbol="h", **_POS),
            Param(
                "chord_area_1",
                "Area of chord 1. In a K-frame the diagonals meet at its middle.",
                unit="mm^2",
                symbol="A_1",
                **_POS,
            ),
            Param("chord_area_2", "Area of chord 2.", unit="mm^2", symbol="A_2", **_POS),
            Param("diagonal_area", "Area of one diagonal.", unit="mm^2", symbol="A_d", **_POS),
            Param(
                "stiffness_factor",
                "Share of the axial stiffness that is left after bending at eccentric connections.",
                unit="1",
                symbol="k_e",
                default=0.65,
                default_reason="AASHTO LRFD value for single angles and tees bolted through the flange. Use 1 for concentric members.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "end_shear", "Shear of the equivalent beam from the 2D model.", unit="kN", symbol="V", required=False
            ),
            Param(
                "end_moment_1",
                "Moment at end 1 that goes with this shear, turning against V·S.",
                unit="kN*m",
                symbol="M_1",
                required=False,
            ),
            Param(
                "end_moment_2",
                "Moment at end 2. Without it, V·S − M_1 is used.",
                unit="kN*m",
                symbol="M_2",
                required=False,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("equivalent_inertia", "Moment of inertia of the equivalent beam.", "cm^4", "I_eq"),
            Output("equivalent_shear_area", "Shear area of the equivalent beam.", "mm^2", "A_seq"),
            Output(
                "diagonal_force",
                "Largest force in a diagonal, tension in one and compression in the other.",
                "kN",
                "F_d",
            ),
            Output(
                "chord_force",
                "Largest force in the chord without a joint at its middle. Applies to both chords of an X-frame.",
                "kN",
                "F_c",
            ),
            Output("split_chord_force", "Largest force in chord 1 of a K-frame.", "kN", "F_s"),
            Output("chord_force_1", "Chord force from end 1.", "kN", "F_c1", intermediate=True),
            Output("chord_force_2", "Chord force from end 2.", "kN", "F_c2", intermediate=True),
            Output("far_moment", "Moment at end 2.", "kN*m", "M_2u", intermediate=True),
            Output("shear_flexibility", "Drop of the free end for 1 kN.", "mm", "f_v", intermediate=True),
            Output("diagonal_length", "Length of a diagonal.", "mm", "L_d", intermediate=True),
        ),
        formulas=(
            "I_eq = M·S/(E·θ), θ: turn of the frame under a couple M = 1·h",
            "A_seq = 2.6·S/(E·Δ − S³/(3·I_eq)), Δ: drop under a unit shear",
            "K-frame: I_eq = h²/(1/A_1 + 1/A_2)",
            "X-frame: F_d = V·L_d/(2·h); K-frame: F_d = V·L_d/h",
            "F_c = |V·S/(2·h) − M_1/h| or |M_2/h − V·S/(2·h)|",
            "K-frame: F_s = max(|M_1|, |M_2|)/h",
            "M_2 = V·S − M_1",
        ),
        assumptions=(
            "The members are pinned and the girder webs hold the corners at the same height.",
            "The frame is fixed at one end and loaded at the other to find its stiffness.",
            "Shear modulus is E/2.6.",
        ),
        limitations=(
            "The beam cannot match every deformation of the frame. The manual shows a turn under shear that differs.",
            "For live load, take values of the same load position. Largest shear and largest moment need not occur together.",
            "Frames without a chord are not covered. Slender diagonals that buckle need a model with one diagonal.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "4.5.3.2.2.5.3 (pages 4.89 to 4.98)",
                "The K-frame example gives 2,156 in⁴ and 2.008 in². The X-frame example gives 17.2 kip and 4.5 kip.",
            ),
        ),
        related=(
            "mechanical/G-7178",
            "mechanical/G-7636",
        ),
        formula=_formula,
    )
)
