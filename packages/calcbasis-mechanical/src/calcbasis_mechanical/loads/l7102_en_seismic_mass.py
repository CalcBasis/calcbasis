"""mechanical/L-7102 — seismic weight and mass of a storey, EN 1998-1 3.2.4 and 4.2.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._en_seismic import GRAVITY, en1998_1

CALC_ID = "mechanical/L-7102"

PSI_2 = {"A": 0.3, "B": 0.3, "C": 0.6, "D": 0.6, "E": 0.8, "F": 0.6}  # EN 1990 Table A1.1
OCCUPANCY = {"roof": 1.0, "correlated": 0.8, "independent": 0.5}  # φ for categories A to C
SNOW = {"up_to_1000_m": 0.0, "above_1000_m_or_nordic": 0.2}


def _formula(v, ctx):
    variable, phi, psi = 0.0, None, None
    if v["imposed_load"] is not None:
        if v["category"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: imposed_load needs category.",
                hint="Categories A to F of EN 1991-1-1.",
            )
        phi = OCCUPANCY[v["storey"]] if v["category"] in ("A", "B", "C") else 1.0
        psi = PSI_2[v["category"]]
        variable += phi * psi * v["imposed_load"]
    if v["snow_load"] is not None:
        variable += SNOW[v["snow_site"]] * v["snow_load"]
    weight = v["permanent_load"] + variable
    out = {"seismic_weight": weight, "seismic_mass": weight / GRAVITY, "variable_part": variable}
    if phi is not None:
        out["combination_coefficient"] = phi * psi
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic weight and mass of a storey (EN 1998-1)",
        version="1.0.0",
        summary="Weight and mass of a storey in the seismic design situation, ΣG + Σψ_E Q with ψ_E = φ ψ_2, by EN 1998-1 3.2.4 and 4.2.4 with the recommended φ and the ψ_2 of EN 1990.",
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "seismic mass",
            "seismic weight",
            "combination coefficient psi E",
            "EN 1990",
            "欧标地震质量",
            "欧标地震重量",
            "组合系数 ψE",
        ),
        inputs=(
            Param(
                "permanent_load",
                "Permanent load of the storey.",
                unit="kN",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "imposed_load",
                "Characteristic imposed load of the storey.",
                unit="kN",
                symbol="Q",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "category",
                "Use of the storey: A residential, B offices, C congregation, D shopping, E storage, F traffic up to 30 kN.",
                kind="choice",
                choices=tuple(PSI_2),
                required=False,
            ),
            Param(
                "storey",
                "For categories A to C: roof, storeys with correlated occupancies, or independently occupied storeys.",
                kind="choice",
                choices=tuple(OCCUPANCY),
                default="roof",
                default_reason="Largest φ, on the safe side for the mass.",
            ),
            Param(
                "snow_load",
                "Characteristic snow load on the roof.",
                unit="kN",
                symbol="S",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "snow_site",
                "ψ_2 of snow: 0 up to 1000 m altitude; 0.2 above, and in Finland, Iceland, Norway and Sweden.",
                kind="choice",
                choices=tuple(SNOW),
                default="up_to_1000_m",
                default_reason="Most CEN member states.",
            ),
        ),
        outputs=(
            Output("seismic_mass", "Mass in the seismic design situation.", "t", "m"),
            Output("seismic_weight", "Weight in the seismic design situation.", "kN", "W"),
            Output("variable_part", "Part from imposed load and snow.", "kN", "W_Q"),
            Output("combination_coefficient", "Combination coefficient of the imposed load.", "1", "ψ_E"),
        ),
        formulas=(
            "W = G + ψ_E Q + ψ_2,s S, m = W/g",
            "ψ_E = φ ψ_2",
            "φ = 1.0, 0.8, 0.5 (A to C), 1.0 (D to F and archives)",
        ),
        assumptions=("Snow is taken with φ = 1.0; Table 4.2 does not list it.",),
        limitations=(
            "One imposed-load category per run; add the results of mixed storeys.",
            "A category E store for archives also has φ = 1.0.",
        ),
        sources=(
            en1998_1(
                "3.2.4(2); 4.2.4(2), expression (4.2), Table 4.2",
                "φ = 1.0 roof, 0.8 correlated, 0.5 independent occupancies for categories A to C; 1.0 for D to F and archives.",
            ),
            Source(
                title="EN 1990:2002+A1:2005, Eurocode — Basis of structural design",
                publisher="CEN",
                license_status="method_cited",
                section="Table A1.1",
                note="Recommended ψ_2: 0.3 for A and B, 0.6 for C, D and F, 0.8 for E; snow 0.2 or 0. Read from a public PDF copy.",
            ),
        ),
        related=(
            "mechanical/L-7104",
            "mechanical/L-7105",
            "mechanical/L-8006",
        ),
        formula=_formula,
    )
)
