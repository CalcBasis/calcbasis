"""mechanical/M-4017 — amount of crowning and end relief of gear teeth (ISO 9083 annex D)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-4017"
ISO_9083 = Source(
    title="ISO 9083:2001, Calculation of load capacity of spur and helical gears — Application to marine gears (as IS 8830:2007)",
    publisher="ISO, 2001; Bureau of Indian Standards, 2007",
    license_status="cite_only",
    section="Annex D, equations D.1 to D.10",
    url="https://law.resource.org/pub/in/bis/S01/is.8830.2007.pdf",
    note="Read in the identical Indian Standard. The annex is informative and calls its values a rule drawn from experience.",
)
HARDENING = ("through_hardened", "surface_hardened")
DUTY = ("constant_load_fast", "variable_load_or_slow")


def _formula(v, ctx):
    slope, width = v["helix_slope_deviation"], v["face_width"]
    bend = 0.0 if v["stiff_or_corrected"] == "yes" else v["mesh_deflection"]
    if bend is None:
        need(CALC_ID, v, "gears that bend under load", "mesh_deflection")
    stiff = v["stiff_or_corrected"] == "yes"
    factor = 0.65 if v["precision"] == "high_speed_precision" else 1.0
    raw = 0.5 * (bend + slope)
    top = 25.0 if stiff else 40.0
    rule = factor * min(raw, top)
    crown = max(rule, 10.0)
    if raw > top or rule < 10.0:
        ctx.warn("crowning_limited", f"The rule gives {factor * raw:.3g} µm. It was limited to {crown:.3g} µm.")
    if stiff:
        relief = crown
    else:
        relief = factor * (bend + 1.5 * slope)
        if v["hardening"] == "surface_hardened":
            relief *= 0.5
    out = {"crowning": crown, "end_relief": relief, "crowning_rule": raw}
    if v["duty"] == "constant_load_fast":
        out["relief_width"] = min(0.1 * width, v["normal_module"])
    else:
        out["relief_width"] = 0.2 * width
    out["unrelieved_width"] = width - 2.0 * out["relief_width"]
    if v["tangential_force"] is not None or v["mesh_stiffness"] is not None:
        need(CALC_ID, v, "the deflection of the teeth", "tangential_force", "mesh_stiffness")
        press = v["tangential_force"] / (width * v["mesh_stiffness"])
        low, high, part = (2.0, 3.0, 0.85) if v["precision"] == "high_speed_precision" else (3.0, 4.0, 0.75)
        out["tooth_deflection"] = press
        out["relief_by_load_min"], out["relief_by_load_max"] = low * press, high * press
        out["unrelieved_by_load"] = part * width
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gear crowning and end relief (ISO 9083 guide values)",
        version="1.0.1",
        summary="How much to crown the teeth of a gear, or how much to relieve their ends and over which width, so that bending and helix "
        "errors do not load one end of the tooth, by the guide values of ISO 9083.",
        keywords=(
            "gear crowning",
            "lead crowning amount",
            "end relief",
            "helix modification",
            "tooth flank modification",
            "edge loading of gear teeth",
            "microgeometry gear",
            "齿向修形",
            "鼓形量",
            "鼓形齿",
            "齿端修薄",
            "齿轮 修形量",
            "齿轮 偏载",
        ),
        inputs=(
            positive("face_width", "Face width.", "mm", "b"),
            positive("normal_module", "Normal module.", "mm", "m_n"),
            positive("helix_slope_deviation", "Helix slope deviation of the gear.", "um", "f_Hβ"),
            optional("mesh_deflection", "Misalignment by bending and twisting of pinion and shaft.", "um", "f_sh"),
            Param(
                "stiff_or_corrected",
                "Yes if the shafts are so stiff that they do not bend, or if the helix is already corrected for it.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="bending counts",
            ),
            Param("hardening", "Heat treatment of the teeth.", kind="choice", choices=HARDENING),
            Param(
                "duty",
                "Load for the width of the end relief.",
                kind="choice",
                choices=DUTY,
                default="variable_load_or_slow",
                default_reason="most drives",
            ),
            Param(
                "precision",
                "Very accurate and reliable gears with a high speed need only 60 to 70 % of the values.",
                kind="choice",
                choices=("usual", "high_speed_precision"),
                default="usual",
                default_reason="most drives",
            ),
            optional("tangential_force", "Tangential force with application and dynamic factor.", "N", "F_m"),
            optional("mesh_stiffness", "Mesh stiffness for each mm of face width.", "N/(mm*um)", "c_γ"),
        ),
        outputs=(
            Output("crowning", "Crowning: how much lower the tooth ends are than the middle.", "um", "C_β"),
            Output("end_relief", "End relief instead of crowning: depth at the end.", "um", "C_I"),
            Output("relief_width", "Width of the end relief at each end.", "mm", "b_I"),
            Output("unrelieved_width", "Width that stays without relief.", "mm", "b_red"),
            Output("relief_by_load_min", "End relief from the tooth deflection, lower value.", "um", "C_min"),
            Output("relief_by_load_max", "End relief from the tooth deflection, upper value.", "um", "C_max"),
            Output("unrelieved_by_load", "Width without relief for this second method.", "mm", "b_red2"),
            Output("tooth_deflection", "Deflection of the teeth under load.", "um", "δ", intermediate=True),
            Output("crowning_rule", "Crowning before the limits.", "um", "C_0", intermediate=True),
        ),
        formulas=(
            "C_0 = 0.5·(f_sh + f_Hβ), C_β = max(k·min(C_0, 40 µm), 10 µm)",
            "stiff: C_0 = 0.5·f_Hβ, C_β = max(k·min(C_0, 25 µm), 10 µm)",
            "C_I = k·(f_sh + 1.5·f_Hβ) through hardened, half of it surface hardened",
            "stiff: C_I = C_β",
            "k = 0.65 for high-speed precision gears, otherwise 1",
            "constant load and fast: b_I = min(0.1·b, m_n); else b_I = 0.2·b; b_red = b − 2·b_I",
            "δ = F_m/(b·c_γ), usual: C = 3·δ to 4·δ, b_red2 = 0.75·b",
            "precise: C = 2·δ to 3·δ, b_red2 = 0.85·b",
        ),
        assumptions=(
            "The width without relief is the middle of the range that the annex gives: 0.6·b of 0.5 to 0.7, 0.75·b of 0.7 to 0.8 and 0.85·b of "
            "0.8 to 0.9. The factor 0.65 is the middle of 60 to 70 %.",
            "The crowning lies in the middle of the face width.",
        ),
        limitations=(
            "Guide values for a first design. Add a manufacturing tolerance of 5 to 10 µm.",
            "Large deformations need a helix correction that follows the calculated bending line.",
            "Crowning makes sense when the load does not reach over the whole width without it. Too much crowning overloads the middle.",
            "Tip and root relief of the tooth profile is not covered.",
        ),
        sources=(ISO_9083,),
        related=("mechanical/M-4014", "mechanical/M-4201", "mechanical/M-4203", "mechanical/M-4306"),
        formula=_formula,
    )
)
