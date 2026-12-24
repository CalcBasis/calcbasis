"""mechanical/M-2303 — dimensions of involute splines in the inch system (ANSI B92.1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole

CALC_ID = "mechanical/M-2303"
AUTODESK = Source(
    title="Involute Spline Names, Symbols, and Relations for ANSI Standard (Autodesk Inventor 2026 help)",
    publisher="Autodesk, 2026",
    license_status="method_cited",
    section="Table of relations for 30, 37.5 and 45 degrees",
    url="https://help.autodesk.com/cloudhelp/2026/ENU/Inventor-Help/files/GUID-2B1FCB58-ECF9-45BE-BC33-FB150C76356C.htm",
    note="The relations are those of ANSI B92.1, which itself was not read. For the flat root side fit the page prints the form "
    "diameters with c_F once. All other columns, and the metric and ISO pages, have 2·c_F, which follows from a radial "
    "clearance, so 2·c_F is used.",
)
POLARIS = Source(
    title="Clutch Spline Data (19 teeth, 24/48 pitch, 45 degrees, fillet root side fit, ANSI B92.1)",
    publisher="Polaris",
    license_status="method_cited",
    url="https://cdn1.polaris.com/globalassets/crp/careers/sae-sponsorship-program/04-technical-information/Clutch_Spline_Data.pdf",
    note="Used to check the pitch, major and minor diameter of the hub and the space width.",
)
# pressure angle; finest and coarsest pitch; space width (0.5·π + a)/P; hub major N + b; hub minor and shaft form N − c;
# shaft minor N − e
TYPES = {
    "flat_root_side_fit_30": (30.0, 2.5, 32.0, 0.0, 1.35, 1.0, 1.35),
    "flat_root_major_fit_30": (30.0, 3.0, 16.0, 0.0, 1.0, 1.0, 1.35),
    "fillet_root_side_fit_30": (30.0, 2.5, 48.0, 0.0, 1.8, 1.0, 1.8),
    "fillet_root_side_fit_37_5": (37.5, 2.5, 48.0, 0.1, 1.6, 0.8, 1.3),
    "fillet_root_side_fit_45": (45.0, 10.0, 128.0, 0.2, 1.4, 0.6, 1.0),
}


def _formula(v, ctx):
    pitch, kind = v["diametral_pitch"], v["spline_type"]
    n = whole(CALC_ID, v["teeth"], "the number of teeth", 5)
    angle, coarse, fine, a, b, c, e = TYPES[kind]
    if not coarse * (1.0 - 1e-6) <= pitch <= fine * (1.0 + 1e-6):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: this type of spline has diametral pitches from {coarse:g} to {fine:g} per inch, not {pitch:.4g}.",
            hint="Give the first number of the pitch: 12 for a 12/24 pitch spline. Or take another type of spline.",
        )
    if kind == "fillet_root_side_fit_30" and pitch > 12.0 * (1.0 + 1e-6):
        e = 2.0
    d = n / pitch
    base = d * math.cos(math.radians(angle))
    clearance = min(max(0.001 * d, 0.002), 0.010)
    hub_major, hub_minor, tip = (n + b) / pitch, (n - c) / pitch, (n + 1.0) / pitch
    shaft_form = hub_minor - 2.0 * clearance
    out = {
        "pitch_diameter": d,
        "base_diameter": base,
        "circular_pitch": math.pi / pitch,
        "space_width": (0.5 * math.pi + a) / pitch,
        "hub_major_diameter": hub_major,
        "hub_minor_diameter": hub_minor,
        "shaft_major_diameter": tip,
        "shaft_minor_diameter": (n - e) / pitch,
        "shaft_form_diameter": shaft_form,
        "contact_height": (tip - hub_minor) / 2.0,
        "form_clearance": clearance,
    }
    tight = False
    if kind != "flat_root_major_fit_30":
        out["hub_form_diameter"] = tip + 2.0 * clearance
        tight = out["hub_form_diameter"] > hub_major
    if tight or shaft_form < out["shaft_minor_diameter"]:
        ctx.warn(
            "form_clearance_too_large",
            "At this fine pitch the least form clearance of 0.002 in is more than the gap at the root. Agree on a smaller one.",
        )
    if shaft_form < base:
        ctx.warn(
            "few_teeth",
            "The base circle is larger than the form diameter of the shaft. With so few teeth the involute does not reach "
            "down to the tips of the hub.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Involute spline dimensions in inches, 30°, 37.5° and 45° (ANSI B92.1)",
        version="1.0.0",
        summary="Pitch, base, major, minor and form diameters and the space width of an inch involute spline, from the number of "
        "teeth and the diametral pitch, for flat and fillet roots.",
        keywords=(
            "ANSI B92.1",
            "SAE spline",
            "inch involute spline",
            "spline 12/24 pitch",
            "spline 16/32 pitch",
            "diametral pitch spline",
            "flat root side fit",
            "fillet root side fit",
            "major diameter fit",
            "spline form diameter",
            "45 degree spline",
            "英制渐开线花键",
            "英制花键尺寸",
            "美标花键",
            "径节花键",
            "花键 12/24",
        ),
        inputs=(
            Param("spline_type", "Root form, fit and pressure angle.", kind="choice", choices=tuple(TYPES)),
            positive("teeth", "Number of teeth.", None, "N"),
            positive(
                "diametral_pitch",
                "Diametral pitch: teeth per inch of pitch diameter, the first number of the pitch (12 for 12/24).",
                "1/inch",
                "P",
            ),
        ),
        outputs=(
            Output("pitch_diameter", "Pitch diameter.", "inch", "D"),
            Output("base_diameter", "Base circle diameter.", "inch", "D_b"),
            Output("circular_pitch", "Circular pitch.", "inch", "p"),
            Output(
                "space_width",
                "Least effective space width of the hub on the pitch circle.",
                "inch",
                "s_v",
            ),
            Output("hub_major_diameter", "Major diameter of the hub.", "inch", "D_ri"),
            Output("hub_minor_diameter", "Minor diameter of the hub.", "inch", "D_i"),
            Output("shaft_major_diameter", "Major diameter of the shaft.", "inch", "D_o"),
            Output("shaft_minor_diameter", "Minor diameter of the shaft.", "inch", "D_re"),
            Output(
                "hub_form_diameter",
                "Form diameter of the hub: the involute has to reach out to here. Not given for a major diameter fit.",
                "inch",
                "D_Fi",
            ),
            Output(
                "shaft_form_diameter",
                "Form diameter of the shaft: the involute has to reach in to here.",
                "inch",
                "D_Fe",
            ),
            Output("contact_height", "Height over which the flanks overlap.", "inch", "h"),
            Output("form_clearance", "Radial form clearance.", "inch", "c_F", intermediate=True),
        ),
        formulas=(
            "D = N/P, D_b = D·cos φ, p = π/P",
            "s_v = (0.5·π + a)/P with a = 0 (30°), 0.1 (37.5°), 0.2 (45°)",
            "D_ri = (N + b)/P with b = 1.35 (flat root), 1 (major diameter fit), 1.8, 1.6, 1.4 (fillet root 30°, 37.5°, 45°)",
            "D_i = (N − c)/P with c = 1 (30°), 0.8 (37.5°), 0.6 (45°), D_o = (N + 1)/P",
            "D_re = (N − e)/P with e = 1.35 (flat root), 1.8 up to P = 12 and 2 above (fillet root 30°), 1.3 (37.5°), 1 (45°)",
            "c_F = 0.001·D, at least 0.002 in, at most 0.010 in",
            "D_Fi = D_o + 2·c_F, D_Fe = D_i − 2·c_F, h = (D_o − D_i)/2",
        ),
        assumptions=(
            "Basic sizes without tolerances.",
            "The hub minor diameter is a least size, the shaft major diameter a largest size.",
        ),
        limitations=(
            "ANSI B92.1 itself was not read. Take tolerances, fits and pin sizes from the standard.",
            "Pump and gearbox makers often turn the shaft tips smaller than this, for example after SAE J498.",
            "Not for metric splines. Those follow ISO 4156, ANSI B92.2M or DIN 5480.",
            "For a major diameter fit the source prints a form diameter of the hub that can lie outside its major diameter. It is "
            "left out here.",
        ),
        sources=(AUTODESK, POLARIS),
        related=("mechanical/M-2301", "mechanical/M-2307", "mechanical/M-2312"),
        formula=_formula,
    )
)
