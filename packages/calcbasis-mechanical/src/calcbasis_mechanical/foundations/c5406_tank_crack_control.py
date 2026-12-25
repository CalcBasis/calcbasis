"""mechanical/C-5406 — Crack control of tank walls and floors (IS 3370, GB 50069)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50069, is3370_2, not_negative, positive, zero

CALC_ID = "mechanical/C-5406"
SCOPE = "Follows IS 3370 (Part 2):2009 or GB 50069-2002. Look up whether newer editions apply to your project."
_TENSION = {25.0: 1.15, 30.0: 1.3, 35.0: 1.45, 40.0: 1.6, 45.0: 1.7, 50.0: 1.8}


def _formula(v, ctx):
    method, h = v["method"], v["thickness"]

    def need(*names: str) -> list[float]:
        for name in names:
            if v[name] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: {method} needs {name}.",
                    hint="Each method lists its inputs in the descriptions.",
                )
        return [v[name] for name in names]

    def check(use: float, text: str) -> None:
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "limit_exceeded", f"{text} is {use:.4g} % of the limit: use more or thinner bars, or a thicker wall."
            )

    if method == "gb50069_no_crack":
        force, strength = need("axial_force", "tension_strength")
        ratio = v["modular_ratio"] or 1.0
        area = 1000.0 * h + (ratio - 1.0) * (v["steel_area"] or 0.0)
        modulus = 1000.0 * h * h / 6.0
        moment = v["moment"] or 0.0
        stress = force * 1e3 / area + moment * 1e6 / (1.75 * modulus)
        limit = 0.87 * strength
        check(100.0 * stress / limit, "The tension in the concrete")
        return {"utilization": 100.0 * stress / limit, "concrete_tension": stress, "allowed_tension": limit}
    size, spacing = need("bar_diameter", "bar_spacing")
    face = math.pi * size**2 / 4.0 * 1000.0 / spacing
    allowed = 0.2 if v["crack_limit"] == "w0_2" else 0.1
    if method == "is3370_cooling":
        grade, fy, drop = need("concrete_grade", "yield_strength", "temperature_fall")
        if grade not in _TENSION:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: Annex A gives strengths for M25, M30, M35, M40, M45 and M50.",
                hint="Give the cube strength of one of these grades.",
            )
        zone = min(h / 2.0, 250.0)
        ratio = face / (1000.0 * zone)
        least = _TENSION[grade] / fy
        gap = (1.0 if v["bar_surface"] == "plain" else 2.0 / 3.0) * size / (2.0 * ratio)
        width = gap * v["expansion"] * 1e-6 / 2.0 * (drop + v["seasonal_fall"])
        if ratio < least * (1.0 - 1e-9):
            ctx.warn(
                "too_little_steel",
                f"The surface zone has {100.0 * ratio:.3g} % of steel and needs {100.0 * least:.3g} %. Then a few wide cracks open and the crack width here does not hold.",
            )
        check(100.0 * width / allowed, "The crack width")
        return {
            "utilization": 100.0 * width / allowed,
            "crack_width": width,
            "crack_spacing": gap,
            "steel_ratio": 100.0 * ratio,
            "critical_steel_ratio": 100.0 * least,
            "surface_zone": zone,
            "steel_per_face": face,
        }
    cover, fy = need("cover", "yield_strength")
    modulus = 2.0e5
    away = math.hypot(spacing / 2.0, cover + size / 2.0) - size / 2.0
    result = {"steel_per_face": face, "corner_distance": away}
    if method == "is3370_tension":
        (force,) = need("axial_force")
        if 2.0 * (cover + size) > h:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the two layers of bars do not fit into the wall.",
                hint="The method counts the same bars at both faces.",
            )
        first = force * 1e3 / (2.0 * face * modulus)
        held = (2.0 / 3.0 if allowed > 0.15 else 1.0) * 1000.0 * h / (modulus * 2.0 * face)
        steel = first * modulus
        mean = max(first - held, 0.0)
        width = 3.0 * away * mean
    else:
        moment, ratio, cube = need("moment", "modular_ratio", "concrete_grade")
        d = h - cover - size / 2.0
        if d <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the cover is larger than the wall.",
                hint="Give cover and thickness in mm.",
            )
        part = ratio * face / (1000.0 * d)
        x = d * (math.sqrt(part * part + 2.0 * part) - part)
        steel = moment * 1e6 / (face * (d - x / 3.0))
        concrete = 2.0 * moment * 1e6 / (1000.0 * x * (d - x / 3.0))
        first = steel / modulus * (h - x) / (d - x)
        held = (1.0 if allowed > 0.15 else 1.5) * 1000.0 * (h - x) ** 2 / (3.0 * modulus * face * (d - x))
        mean = max(first - held, 0.0)
        width = 3.0 * away * mean / (1.0 + 2.0 * (away - cover) / (h - x))
        result |= {"neutral_axis": x, "concrete_stress": concrete}
        if concrete > 0.45 * cube * (1.0 + 1e-9):
            ctx.warn(
                "concrete_stress_high",
                f"The concrete stress is above {0.45 * cube:.4g} MPa, where the method ends (B-1).",
            )
    if steel > 0.8 * fy * (1.0 + 1e-9):
        ctx.warn("steel_stress_high", f"The steel stress is above {0.8 * fy:.4g} MPa, where the method ends (B-1).")
    check(100.0 * width / allowed, "The crack width")
    return {
        "utilization": 100.0 * width / allowed,
        "crack_width": width,
        "steel_stress": steel,
        "surface_strain": first,
        "stiffening_strain": held,
        "mean_strain": mean,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crack control of tank walls and floors (IS 3370, GB 50069)",
        version="1.0.0",
        summary="Crack width of water tanks and channels in bending, in tension and from cooling of the young concrete to IS 3370-2:2009, and the no-crack check of GB 50069-2002.",
        keywords=(
            "water tank crack width",
            "liquid retaining structure",
            "IS 3370",
            "GB 50069",
            "early thermal cracking",
            "direct tension",
            "crack spacing",
            "水池裂缝",
            "水池壁裂缝宽度",
            "抗裂验算",
            "轴心受拉",
            "温度裂缝",
            "水沟",
        ),
        inputs=(
            Param(
                "method",
                "is3370_bending: moment, modular_ratio, concrete_grade, cover, yield_strength and bars. is3370_tension: axial_force, cover, yield_strength and bars. is3370_cooling: concrete_grade, yield_strength, temperature_fall and bars. gb50069_no_crack: axial_force and tension_strength.",
                kind="choice",
                choices=("is3370_bending", "is3370_tension", "is3370_cooling", "gb50069_no_crack"),
            ),
            positive("thickness", "Thickness of the wall or floor.", "mm", "D"),
            not_negative("moment", "Service moment per metre.", "kN*m/m", "M", False),
            not_negative("axial_force", "Service tension per metre.", "kN/m", "N", False),
            positive("bar_diameter", "Diameter of the bars.", "mm", "φ", False),
            positive("bar_spacing", "Distance between the bars of one face.", "mm", "s", False),
            positive("cover", "Smallest cover to these bars.", "mm", "c", False),
            positive("concrete_grade", "Cube strength of the concrete, 30 MPa for M30.", "MPa", "f_cu", False),
            positive("yield_strength", "Yield strength of the bars.", "MPa", "f_y", False),
            positive("modular_ratio", "Modular ratio of steel to concrete, for IS 456 280/(3·σ_cbc).", "1", "m", False),
            Param(
                "crack_limit",
                "Crack width that is allowed: 0.2 mm or 0.1 mm.",
                kind="choice",
                choices=("w0_2", "w0_1"),
                default="w0_1",
                default_reason="0.1 mm is on the safe side; IS 3370 takes 0.2 mm for most tanks",
            ),
            Param(
                "bar_surface",
                "Surface of the bars, for cooling.",
                kind="choice",
                choices=("deformed", "plain"),
                default="plain",
                default_reason="plain bars give the wider crack",
            ),
            positive(
                "temperature_fall",
                "Fall from the peak of hydration to the air. Guide with steel shutters: 30 K for concrete placed in summer, 20 K in winter.",
                "K",
                "T_1",
                False,
            ),
            zero(
                "seasonal_fall",
                "Further fall over the seasons. It may be left out when movement joints are at most 15 m apart.",
                "K",
                "T_2",
                "movement joints at most 15 m apart (A-1.4)",
            ),
            Param(
                "expansion",
                "Thermal expansion of the concrete in 10⁻⁶ per kelvin.",
                unit="1",
                symbol="α_6",
                default=12.0,
                default_reason="high value for concrete, on the safe side",
                hard_min=5.0,
                hard_max=15.0,
            ),
            positive(
                "tension_strength",
                "Characteristic tension strength of the concrete, for GB 50069.",
                "MPa",
                "f_tk",
                False,
            ),
            not_negative(
                "steel_area",
                "Steel of both faces per metre, for GB 50069. Without it the bars are not counted.",
                "mm**2/m",
                "A_s",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Crack width or tension over its limit.", "percent", "η"),
            Output("crack_width", "Crack width at the surface.", "mm", "w"),
            Output("steel_stress", "Stress of the bars at the crack.", "MPa", "σ_s"),
            Output("surface_strain", "Strain at the surface without the help of the concrete.", "1", "ε_1"),
            Output("stiffening_strain", "Strain that the concrete between the cracks takes away.", "1", "ε_2"),
            Output("mean_strain", "Mean strain at the surface.", "1", "ε_m"),
            Output("corner_distance", "From the nearest bar to the farthest point of the surface.", "mm", "a_cr"),
            Output("neutral_axis", "Depth of the compression zone.", "mm", "x"),
            Output("concrete_stress", "Stress at the compressed face.", "MPa", "σ_c"),
            Output("steel_per_face", "Steel of one face per metre.", "mm**2/m", "A_f"),
            Output("crack_spacing", "Largest likely distance between cracks from cooling.", "mm", "S_max"),
            Output("steel_ratio", "Steel ratio of the surface zone.", "percent", "ρ"),
            Output("critical_steel_ratio", "Least ratio that spreads the cracks.", "percent", "ρ_cr"),
            Output("surface_zone", "Thickness of the surface zone.", "mm", "h_s"),
            Output("concrete_tension", "Tension in the concrete.", "MPa", "σ_ct"),
            Output("allowed_tension", "Allowed tension.", "MPa", "σ_a"),
        ),
        formulas=(
            "a_cr = √((s/2)² + (c + φ/2)²) − φ/2, A_f = π·φ²/4·1000/s",
            "bending: w = 3·a_cr·ε_m/(1 + 2·(a_cr − c)/(D − x))",
            "ε_1 = M/(A_f·(d − x/3)·E_s)·(D − x)/(d − x)",
            "0.2 mm: ε_2 = 1000·(D − x)²/(3·E_s·A_f·(d − x)); 0.1 mm: 1.5 times",
            "tension: w = 3·a_cr·ε_m, ε_1 = N/(2·A_f·E_s)",
            "0.2 mm: ε_2 = 2·1000·D/(3·E_s·2·A_f); 0.1 mm: 1.5 times",
            "ε_m = ε_1 − ε_2 ≥ 0",
            "cooling: S_max = r·φ/(2·ρ), r = 1 plain, 2/3 deformed",
            "w = S_max·α/2·(T_1 + T_2), ρ ≥ ρ_cr = f_ct/f_y",
            "GB 50069: N/A_0 + M/(1.75·W) ≤ 0.87·f_tk",
        ),
        assumptions=(
            "The wall is one metre wide and has the same bars at both faces in tension.",
            "The bending stresses follow from a cracked section with elastic materials.",
            "For cooling, the surface zone is half of the wall, at most 250 mm (Annex A, Figure 1).",
        ),
        limitations=(
            SCOPE,
            "The crack width formula of GB 50069, Annex A, is not included: its picture is cut off in the readable copy.",
            "Clauses 5.3.1 to 5.3.4 of GB 50069 were replaced by GB 55026-2022.",
            "Bending with tension at once is only covered by the no-crack check. For that, the uncracked section ignores the bars in W.",
        ),
        sources=(
            is3370_2("Annexes A and B", "Crack widths from cooling, bending and direct tension."),
            gb50069("5.3.7", "Tension in the concrete of members that must not crack."),
        ),
        related=(
            "mechanical/C-1415",
            "mechanical/C-9505",
            "mechanical/C-5401",
            "mechanical/C-1418",
        ),
        formula=_formula,
    )
)
