"""mechanical/G-1211 — warping constant of I, channel and Z sections."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1204_channel_angle_properties import channel_shear_centre, channel_warping

CALC_ID = "mechanical/G-1211"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SHAPES = ("i_section", "mono_i_section", "channel", "z_section")

VLASOV = Source(
    title="Warping constants of thin-walled open sections (Vlasov, Thin-Walled Elastic Beams; Timoshenko & "
    "Gere, Theory of Elastic Stability; Galambos, Structural Members and Frames)",
    license_status="public_domain",
    note="Doubly symmetric I: I_w = t_f·b³·h_0²/24. Singly symmetric I: I_w = h_0²·I_1·I_2/(I_1 + I_2) with "
    "I_1, I_2 the flange second moments about the web axis. Channel: t_f·b_0³·h_0²/12·(3·b_0·t_f + "
    "2·h_0·t_w)/(6·b_0·t_f + h_0·t_w). Z: t_f·b_0³·h_0²/12·(b_0·t_f + 2·h_0·t_w)/(2·b_0·t_f + h_0·t_w).",
)


def z_warping(b0: float, h0: float, tf: float, tw: float) -> float:
    return tf * b0**3 * h0**2 / 12.0 * (b0 * tf + 2.0 * h0 * tw) / (2.0 * b0 * tf + h0 * tw)


def mono_i_warping(h0: float, i1: float, i2: float) -> float:
    return h0**2 * i1 * i2 / (i1 + i2)


def _formula(v, ctx):
    shape = v["shape"]
    if shape not in SHAPES:
        raise CalcError(
            "invalid_value",
            f"shape = {shape!r} is not one of {', '.join(SHAPES)}.",
            hint="Use i_section, mono_i_section, channel or z_section.",
        )
    h, b, tf, tw = v["depth"], v["width"], v["flange_thickness"], v["web_thickness"]
    b2, tf2 = b, tf
    if shape == "mono_i_section":
        b2, tf2 = v["bottom_flange_width"], v["bottom_flange_thickness"]
        if b2 is None or tf2 is None:
            raise CalcError(
                "missing_input",
                "bottom_flange_width and bottom_flange_thickness are needed for mono_i_section.",
                hint="Give the width and the thickness of the bottom flange.",
            )
    if tf + tf2 >= h or tw >= min(b, b2):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the flanges or the web do not fit in the section "
            f"({h:g} mm deep, flanges {b:g} x {tf:g} and {b2:g} x {tf2:g} mm, web {tw:g} mm). "
            "No result is returned.",
            hint="Check the thicknesses against the depth and the flange widths.",
        )
    h0 = h - tf / 2.0 - tf2 / 2.0
    out = {"flange_distance": h0}
    if shape == "i_section":
        iw = tf * b**3 * h0**2 / 24.0
        torsion = (2.0 * b * tf**3 + h0 * tw**3) / 3.0
    elif shape == "mono_i_section":
        i1, i2 = tf * b**3 / 12.0, tf2 * b2**3 / 12.0
        iw = mono_i_warping(h0, i1, i2)
        torsion = (b * tf**3 + b2 * tf2**3 + h0 * tw**3) / 3.0
        out["shear_centre_offset"] = h0 * i2 / (i1 + i2)
    else:
        b0 = b - tw / 2.0
        torsion = (2.0 * b0 * tf**3 + h0 * tw**3) / 3.0
        if shape == "channel":
            iw = channel_warping(b0, h0, tf, tw)
            out["shear_centre_offset"] = channel_shear_centre(b0, h0, tf, tw)
        else:
            iw = z_warping(b0, h0, tf, tw)
    out["warping_constant"] = iw
    out["torsion_constant"] = torsion
    out["torsion_bending_constant"] = math.sqrt(v["modulus_ratio"] * iw / torsion)
    if max(tf, tf2, tw) > min(h, b, b2) / 4.0:
        ctx.warn(
            "thick_wall",
            "A plate is thicker than a quarter of the smallest overall dimension. Thin-wall theory is "
            "approximate here.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Warping constant of I, channel and Z sections",
        version="1.0.0",
        summary=(
            "Warping constant of thin-walled open sections from their dimensions: doubly symmetric I, singly "
            "symmetric I with unequal flanges, channel and Z. Also returns the thin-wall St Venant torsion "
            "constant, the torsion bending constant a = √(E·I_w/(G·I_t)) and, for the channel and the singly "
            "symmetric I, the shear centre position. These are the inputs of lateral-torsional and "
            "torsional buckling checks and of warping torsion analysis."
        ),
        keywords=(
            "warping constant",
            "warping constant Cw",
            "warping constant channel",
            "warping constant Z section",
            "monosymmetric I section",
            "torsion bending constant",
            "翘曲常数",
            "扇性惯性矩",
            "翘曲惯性矩",
            "单轴对称工字形",
            "槽形截面",
            "Z 形截面",
        ),
        inputs=(
            Param("shape", "Section shape.", kind="choice", choices=SHAPES),
            Param("depth", "Overall depth.", unit="mm", symbol="h", **_POS),
            Param(
                "width",
                "Flange width: the full width of an I flange (the top flange of a singly symmetric I), or the "
                "width of a channel or Z flange from the far face of the web.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("flange_thickness", "Flange thickness (top flange).", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "bottom_flange_width",
                "Bottom flange width, for mono_i_section.",
                unit="mm",
                symbol="b_2",
                required=False,
                **_POS,
            ),
            Param(
                "bottom_flange_thickness",
                "Bottom flange thickness, for mono_i_section.",
                unit="mm",
                symbol="t_f2",
                required=False,
                **_POS,
            ),
            Param(
                "modulus_ratio",
                "E/G, for the torsion bending constant.",
                unit="1",
                symbol="E/G",
                default=2.6,
                default_reason="Steel with Poisson's ratio 0.3.",
                **_POS,
            ),
        ),
        outputs=(
            Output("warping_constant", "Warping constant.", "mm**6", "I_w"),
            Output("torsion_constant", "Thin-wall St Venant torsion constant.", "mm**4", "I_t"),
            Output("torsion_bending_constant", "a = √(E·I_w/(G·I_t)).", "mm", "a"),
            Output(
                "shear_centre_offset",
                "Channel: shear centre distance behind the web centre line. Singly symmetric I: shear centre "
                "distance from the top flange centre line.",
                "mm",
                "e",
            ),
            Output("flange_distance", "Distance between the flange centre lines.", "mm", "h_0", intermediate=True),
        ),
        formulas=(
            "I_w = t_f·b³·h_0²/24",
            "I_w = h_0²·I_1·I_2/(I_1 + I_2)",
            "I_w = t_f·b_0³·h_0²/12 · (3·b_0·t_f + 2·h_0·t_w)/(6·b_0·t_f + h_0·t_w)",
            "I_w = t_f·b_0³·h_0²/12 · (b_0·t_f + 2·h_0·t_w)/(2·b_0·t_f + h_0·t_w)",
            "a = √(E·I_w/(G·I_t))",
        ),
        assumptions=(
            "Thin-wall theory on the plate centre lines: h_0 is the distance between flange centre lines and "
            "b_0 = b − t_w/2 for the channel and the Z.",
            "The channel and the Z have two equal flanges.",
            "I_1 = t_f·b³/12 and I_2 = t_f2·b_2³/12 are the second moments of the two flanges about the web axis.",
        ),
        limitations=(
            "Fillets, lips and flange taper are not included.",
            "Angles, tees and cruciform sections have a negligible warping constant and are not covered.",
        ),
        sources=(VLASOV,),
        related=("mechanical/G-1201", "mechanical/G-1204", "mechanical/G-1210", "mechanical/G-3506"),
        formula=_formula,
    )
)
