"""mechanical/M-2206 — parallel key by the simple method C of DIN 6892: pressure on key, shaft and hub."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._drive import positive
from ._notch_factors import choice
from ._strength import optional

CALC_ID = "mechanical/M-2206"
EXERCISES = Source(
    title="Aufgaben zur Berechnung von Welle-Nabe-Verbindungen: Passfedern (Maschinenelemente)",
    publisher="Bildungsportal Sachsen (learning platform of the universities of Saxony)",
    license_status="method_cited",
    section="Slides 3, 4 and 7",
    url="https://bildungsportal.sachsen.de/opal/auth/RepositoryEntry/21750611971/CourseNode/100583932903846/WNV_Aufgaben_1.pdf",
    note="Read on 2026-12-23 on the page images for the mean pressure, the bearing height 0.45·h, the share of two keys and the "
    "usual safeties. DIN 6892 itself was not read.",
)
ANHALT = Source(
    title="Übung Maschinenelemente — Formschlüssige Verbindungen (S. Voigt)",
    publisher="Hochschule Anhalt",
    license_status="method_cited",
    section="Slide 23",
    url="https://www.hs-anhalt.de/fileadmin/Dateien/FB6/personen/voigt_st/Lehrunterlagen/01_ME/03_Formschluessige_Verbindungen.pdf",
    note="Read for a second statement of the same pressure formula, with at most two keys and the share 0.75.",
)
# key ends -> how many key widths of the length do not bear on a straight flank
END_LOSS = {"square": 0.0, "one_round": 0.5, "both_round": 1.0}
PARTS = ("shaft", "key", "hub")


def _formula(v, ctx):
    d, b, h, length = v["shaft_diameter"], v["key_width"], v["key_height"], v["key_length"]
    count = v["key_count"]
    share = 0.75 if count > 1 else 1.0
    lost = END_LOSS[v["key_ends"]] * b
    bearing = length - lost
    if bearing <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a key of {length:g} mm with these ends has no straight flank ({lost:g} mm is lost).",
            hint="key_length is the overall length of the key, including the rounded ends.",
        )
    height = v["contact_height"]
    if height is None:
        height = 0.45 * h
        ctx.default_used("contact_height", height, "mm", "0.45 of the key height")
    elif height >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the contact height ({height:g} mm) must be below the key height ({h:g} mm).",
            hint="It is the height of the key flank inside the hub or inside the shaft, whichever is smaller.",
        )
    torque = v["torque"] * v["application_factor"]
    grip = height * bearing * count * share / v["distribution_factor"]
    pressure = 2e3 * torque / (d * grip)
    out = {"pressure": pressure, "bearing_length": bearing, "design_torque": torque}
    limits = {}
    for part in PARTS:
        strength = v[f"{part}_strength"]
        if strength is None:
            continue
        brittle = part == "hub" and v["hub_material"] == "brittle"
        limits[part] = strength / (v["fracture_safety"] if brittle else v["yield_safety"])
        out[f"{part}_allowable"] = limits[part]
    if limits:
        weak = min(limits, key=limits.get)
        least = limits[weak]
        out |= {
            "utilization": pressure / least,
            "torque_capacity": least * d * grip / 2e3 / v["application_factor"],
            "required_key_length": bearing * pressure / least + lost,
        }
        if v["peak_torque"] is not None:
            peak = 2e3 * v["peak_torque"] / (d * grip)
            out["peak_pressure"] = peak
            out["peak_utilization"] = peak / least
        worst = max(out["utilization"], out.get("peak_utilization", 0.0))
        if worst > 1.0 + 1e-9:
            ctx.warn("key_overloaded", f"The {weak} is overloaded: {worst * 100:.4g} % of its allowable pressure.")
    elif v["peak_torque"] is not None:
        out["peak_pressure"] = 2e3 * v["peak_torque"] / (d * grip)
    if bearing > 1.5 * d:
        ctx.warn(
            "long_key",
            f"The bearing length is {bearing / d:.3g} times the shaft diameter. The far end of such a long key carries little, "
            "so the mean pressure is too favourable.",
        )
    return out


def _strength(part: str, text: str, symbol: str) -> Param:
    return optional(f"{part}_strength", text, "MPa", symbol)


register(
    Calculation(
        id=CALC_ID,
        name="Parallel key by method C of DIN 6892",
        version="1.0.0",
        summary="Mean pressure on a parallel key with the simple method C of DIN 6892, the allowable pressure of shaft, key and hub "
        "from their strengths, the torque the key carries and the length it needs, for one or two keys.",
        keywords=(
            "DIN 6892",
            "parallel key method C",
            "key DIN 6885 strength",
            "Passfeder Berechnung",
            "allowable surface pressure key",
            "two keys load share",
            "key hub cast iron",
            "平键强度 DIN 6892",
            "平键承载能力",
            "键连接许用挤压应力",
            "双键",
            "平键方法 C",
        ),
        inputs=(
            Param("torque", "Nominal torque of the shaft.", unit="N*m", symbol="T_n", hard_min=0.0),
            positive(
                "application_factor",
                "Application factor for shocks in normal running.",
                None,
                "K_A",
                default=1.0,
                default_reason="smooth running, or the torque already holds the shocks",
            ),
            Param(
                "peak_torque",
                "Largest torque that occurs a few times.",
                unit="N*m",
                symbol="T_p",
                required=False,
                hard_min=0.0,
            ),
            positive("shaft_diameter", "Shaft diameter at the key.", "mm", "d"),
            positive("key_width", "Width of the key.", "mm", "b"),
            positive("key_height", "Height of the key.", "mm", "h"),
            positive(
                "key_length", "Overall length of the key, rounded ends included; not longer than the hub.", "mm", "l"
            ),
            choice(
                "key_ends",
                "Shape of the key ends: both_round (form A), one_round or square (form B).",
                tuple(END_LOSS),
                "both_round",
                "usual key in an end-milled keyway",
            ),
            optional(
                "contact_height",
                "Height of key flank that bears, the smaller of the parts in shaft and hub. Left out: 0.45 of the key height.",
                "mm",
                "h'",
            ),
            Param(
                "key_count",
                "Number of keys, 1 or 2. Two keys count as 1.5.",
                symbol="n",
                default=1.0,
                default_reason="one key",
                hard_min=1.0,
                hard_max=2.0,
                whole=True,
            ),
            Param(
                "distribution_factor",
                "Load distribution factor along the key.",
                symbol="K_λ",
                default=1.0,
                default_reason="value of method C",
                hard_min=1.0,
                hard_max=3.0,
            ),
            _strength("shaft", "Yield strength of the shaft at its real size.", "R_eW"),
            _strength("key", "Yield strength of the key.", "R_eP"),
            _strength("hub", "Yield strength of the hub; tensile strength for a brittle hub of grey iron.", "R_N"),
            choice(
                "hub_material",
                "ductile: steel, cast steel; brittle: grey iron.",
                ("ductile", "brittle"),
                "ductile",
                "hub of steel",
            ),
            positive(
                "yield_safety",
                "Safety against yielding, usual 1.1 to 1.5 for a torque in one direction; 3 to 4 for a sliding key.",
                None,
                "S_F",
                default=1.5,
                default_reason="upper end of the usual range, on the safe side",
            ),
            positive(
                "fracture_safety",
                "Safety against fracture of a brittle hub, usual 1.5 to 2.0; 3 to 4 for a sliding key.",
                None,
                "S_B",
                default=2.0,
                default_reason="upper end of the usual range, on the safe side",
            ),
        ),
        outputs=(
            Output("pressure", "Mean pressure on the key flank.", "MPa", "p"),
            Output("utilization", "Pressure over the smallest allowable one.", "1", "u"),
            Output("torque_capacity", "Nominal torque the key carries.", "N*m", "T_max"),
            Output("required_key_length", "Overall key length for the torque.", "mm", "l_req"),
            Output("shaft_allowable", "Allowable pressure of the shaft.", "MPa", "p_W"),
            Output("key_allowable", "Allowable pressure of the key.", "MPa", "p_P"),
            Output("hub_allowable", "Allowable pressure of the hub.", "MPa", "p_N"),
            Output("peak_pressure", "Pressure under the peak torque.", "MPa", "p_peak"),
            Output("peak_utilization", "Peak pressure over the smallest allowable one.", "1", "u_peak"),
            Output("design_torque", "Torque with the application factor.", "N*m", "T", intermediate=True),
            Output("bearing_length", "Length of straight flank.", "mm", "l'", intermediate=True),
        ),
        formulas=(
            "T = K_A·T_n, h' = 0.45·h",
            "l' = l − b (both ends round), l − b/2 (one), l (square)",
            "p = 2·T·K_λ/(d·h'·l'·n·φ), φ = 1 for one key, 0.75 for two",
            "ductile: p_all = R_e/S_F; brittle: p_all = R_m/S_B",
            "u = p/min(p_all), T_max = T_n/u",
            "l_req = l'·u + (l − l')",
            "p_peak = 2·T_p·K_λ/(d·h'·l'·n·φ), u_peak = p_peak/min(p_all)",
        ),
        assumptions=(
            "The pressure is even along the key and over the flank; friction between shaft and hub carries nothing.",
            "The peak torque is compared with the same allowable pressure, which is on the safe side.",
        ),
        limitations=(
            "Method C is an estimate. Methods A and B of DIN 6892 also count the change of direction, the number of load peaks, the "
            "chamfers and the way the torque enters the hub.",
            "Does not choose the key size; take b and h from DIN 6885 or another key standard.",
            "The keyway also weakens the shaft; check its fatigue strength separately.",
        ),
        checks=(
            Check(
                "key_narrower_than_shaft",
                "hard",
                "The key must be narrower than the shaft (b < d).",
                lambda v: v["key_width"] < v["shaft_diameter"],
            ),
            Check(
                "usual_key_width",
                "soft",
                "Standard keys are between 0.2 and 0.4 of the shaft diameter wide.",
                lambda v: 0.2 <= v["key_width"] / v["shaft_diameter"] <= 0.4,
                hint="Check that the width, the height and the shaft diameter are not mixed up.",
            ),
        ),
        sources=(EXERCISES, ANHALT),
        related=("mechanical/M-2205", "mechanical/M-2208", "mechanical/M-2005"),
        formula=_formula,
    )
)
