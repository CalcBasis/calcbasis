"""mechanical/P-110 — modulus of elasticity of piping materials against temperature."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-110"

MODULUS_TABLE = Source(
    title="Modulus of elasticity of piping materials against temperature, as tabulated in ASME B31.1 (1995 "
    "edition) and reproduced by The Engineering ToolBox, 'Metals and Alloys - Young's Modulus of Elasticity'",
    license_status="method_cited",
    note="The numbers were read from the Engineering ToolBox page, which attributes them to ASME B31.1-1995; two "
    "separate readings of the page agreed. The code itself was not read, and later editions of the B31 codes "
    "may differ by a few tenths of a percent. Values are stored here per material in this project's own layout "
    "and interpolated linearly between the tabulated temperatures.",
    url="https://www.engineeringtoolbox.com/young-modulus-d_773.html",
)

MSI_TO_GPA = 6.894757293  # 10^6 psi to GPa
REFERENCE_F = 70.0
TEMPERATURES_F = (-325, -200, -100, 70, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200)

# Modulus in 10^6 psi at TEMPERATURES_F; None where the source gives no value.
N = None
MODULUS_MSI = {
    "carbon_steel_c_up_to_0_3": (31.4, 30.8, 30.2, 29.5, 28.8, 28.3, 27.7, 27.3, 26.7, 25.5, 24.2, 22.4, 20.4, 18.0, N),
    "carbon_steel_c_above_0_3": (31.2, 30.6, 30.0, 29.3, 28.6, 28.1, 27.5, 27.1, 26.5, 25.3, 24.0, 22.2, 20.2, 17.9, 15.4),
    "carbon_moly_steel": (31.1, 30.5, 29.9, 29.2, 28.5, 28.0, 27.4, 27.0, 26.4, 25.3, 23.9, 22.2, 20.1, 17.8, 15.3),
    "nickel_steel_2_to_9_ni": (29.6, 29.1, 28.5, 27.8, 27.1, 26.7, 26.1, 25.7, 25.2, 24.6, 23.0, N, N, N, N),
    "cr_mo_steel_half_to_2_cr": (31.6, 31.0, 30.4, 29.7, 29.0, 28.5, 27.9, 27.5, 26.9, 26.3, 25.5, 24.8, 23.9, 23.0, 21.8),
    "cr_mo_steel_2_25_to_3_cr": (32.6, 32.0, 31.4, 30.6, 29.8, 29.4, 28.8, 28.3, 27.7, 27.1, 26.3, 25.6, 24.6, 23.7, 22.5),
    "cr_mo_steel_5_to_9_cr": (32.9, 32.3, 31.7, 30.9, 30.1, 29.7, 29.0, 28.6, 28.0, 27.3, 26.1, 24.7, 22.7, 20.4, 18.2),
    "chromium_steel_12_to_27_cr": (31.2, 30.7, 30.1, 29.2, 28.5, 27.9, 27.3, 26.7, 26.1, 25.6, 24.7, 23.2, 21.5, 19.1, 16.6),
    "austenitic_stainless_steel": (30.3, 29.7, 29.1, 28.3, 27.6, 27.0, 26.5, 25.8, 25.3, 24.8, 24.1, 23.5, 22.8, 22.1, 21.2),
    "gray_cast_iron": (N, N, N, 13.4, 13.2, 12.9, 12.6, 12.2, 11.7, 11.0, 10.2, N, N, N, N),
    "copper_c11000": (16.9, 16.6, 16.5, 16.0, 15.6, 15.4, 15.0, 14.7, 14.2, 13.7, N, N, N, N, N),
    "monel_400": (27.8, 27.3, 26.8, 26.0, 25.4, 25.0, 24.7, 24.3, 24.1, 23.7, 23.1, 22.6, 22.1, 21.7, 21.2),
    "titanium_unalloyed": (N, N, N, 15.5, 15.0, 14.6, 14.0, 13.3, 12.6, 11.9, 11.2, N, N, N, N),
    "aluminium_alloys": (11.1, 10.8, 10.5, 10.0, 9.6, 9.2, 8.7, N, N, N, N, N, N, N, N),
}  # fmt: skip


# Table ends are whole °F; the same end quoted as a rounded °C value (21 °C for 70 °F) must be accepted.
END_TOLERANCE_F = 1.0


def points_f(material: str) -> list[tuple[float, float]]:
    return [(float(t), e) for t, e in zip(TEMPERATURES_F, MODULUS_MSI[material], strict=True) if e is not None]


def modulus_msi(material: str, temp_f: float, calc_id: str) -> float:
    points = points_f(material)
    low, high = points[0][0], points[-1][0]
    if not low - END_TOLERANCE_F <= temp_f <= high + END_TOLERANCE_F:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: {(temp_f - 32) / 1.8:.0f} °C is outside the tabulated "
            f"range for {material}, {(low - 32) / 1.8:.0f} to {(high - 32) / 1.8:.0f} °C. No result is returned.",
            hint="Use the material maker's data or the governing code table for this temperature.",
        )
    temp_f = min(max(temp_f, low), high)
    for (t0, e0), (t1, e1) in zip(points, points[1:], strict=False):
        if temp_f <= t1:
            return e0 + (e1 - e0) * (temp_f - t0) / (t1 - t0)
    return points[-1][1]


def _formula(v, ctx):
    temp_f = v["temperature"] * 1.8 + 32.0
    value = modulus_msi(v["material"], temp_f, CALC_ID)
    ambient = modulus_msi(v["material"], REFERENCE_F, CALC_ID)
    return {
        "elastic_modulus": value * MSI_TO_GPA,
        "ambient_modulus": ambient * MSI_TO_GPA,
        "modulus_ratio": value / ambient,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Modulus of elasticity of piping materials by temperature",
        version="1.1.0",
        summary=(
            "Young's modulus of common piping material groups at a given temperature, interpolated from the "
            "values tabulated in the ASME B31 piping codes, with the ambient value and their ratio. Covers "
            "carbon, low-alloy and stainless steels, cast iron, copper, Monel 400, titanium and aluminium."
        ),
        keywords=(
            "modulus of elasticity temperature",
            "Young's modulus hot",
            "E hot E cold",
            "piping material modulus",
            "弹性模量随温度",
            "热态弹性模量",
            "管道材料弹性模量",
        ),
        inputs=(
            Param(
                "material",
                "Material group: carbon steel with carbon up to or above 0.3 %, carbon-molybdenum steel, nickel "
                "steel, chromium-molybdenum steels by chromium content, 12 to 27 % chromium steel, austenitic "
                "stainless steel (304, 310, 316, 321, 347), gray cast iron, copper C11000, Monel 400, unalloyed "
                "titanium, or aluminium alloys (1060, 1100, 3003, 3004, 6063).",
                kind="choice",
                choices=tuple(MODULUS_MSI),
            ),
            Param(
                "temperature",
                "Metal temperature.",
                unit="degC",
                symbol="T",
                hard_min=-273.15,
            ),
        ),
        outputs=(
            Output("elastic_modulus", "Modulus of elasticity at the given temperature.", "GPa", "E"),
            Output("ambient_modulus", "Modulus of elasticity at 21 °C (70 °F).", "GPa", "E_a"),
            Output("modulus_ratio", "Modulus at temperature over the ambient value.", "1"),
        ),
        formulas=("E(T): linear interpolation between tabulated temperatures", "ratio = E(T)/E(21 °C)"),
        assumptions=(
            "The value is typical for the material group, not for a particular heat or product form.",
            "Linear interpolation between tabulated points, which are 100 °F (56 K) apart above ambient.",
        ),
        limitations=(
            "No extrapolation: temperatures outside the tabulated range of a material are refused.",
            "The table is from the 1995 edition of ASME B31.1 as reproduced on a public web page; check the "
            "edition of the code that governs the job.",
            "Plastics and duplex stainless steels are not included.",
        ),
        sources=(MODULUS_TABLE,),
        related=("mechanical/P-111", "mechanical/P-602", "mechanical/P-605", "mechanical/P-613"),
        formula=_formula,
    )
)
