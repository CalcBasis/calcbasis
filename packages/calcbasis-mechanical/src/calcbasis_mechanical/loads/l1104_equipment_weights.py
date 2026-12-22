"""mechanical/L-1104 — empty, operating and test weight of equipment."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1104"

G = 9.80665


def _formula(v, ctx):
    rows = v["equipment"]
    empty = sum(r["empty_mass"] for r in rows)
    extra = sum(r["insulation_mass"] for r in rows)
    contents = sum(r["volume"] * r["fill_fraction"] * r["operating_density"] for r in rows)
    test = sum(r["volume"] * v["test_density"] for r in rows)
    out = {
        "operating_weight": (empty + extra + contents) * G / 1000.0,
        "test_weight": (empty + extra * v["insulation_share_in_test"] + test) * G / 1000.0,
        "empty_weight": (empty + extra) * G / 1000.0,
        "erection_weight": empty * G / 1000.0,
        "operating_contents": contents,
        "test_contents": test,
    }
    if out["operating_weight"] > out["test_weight"]:
        ctx.warn("operating_governs", "The operating weight is larger than the test weight.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Empty, operating and test weight of equipment",
        version="1.0.0",
        summary="Erection, empty, operating and hydrostatic test weight of one or more vessels, tanks or pipes from their mass, insulation, volume, filling and density of the contents.",
        keywords=(
            "equipment weight",
            "operating weight",
            "test weight",
            "empty weight",
            "erection weight",
            "hydrotest load",
            "foundation load",
            "设备操作重",
            "设备空重",
            "试水重",
            "设备荷载",
            "充水重量",
        ),
        inputs=(
            Param(
                "equipment",
                "One row for each vessel, tank or pipe run on the support.",
                kind="table",
                fields=(
                    Param(
                        "empty_mass", "Mass of steel, internals and fixed parts.", unit="kg", symbol="m_e", hard_min=0.0
                    ),
                    Param(
                        "insulation_mass", "Mass of insulation and fireproofing.", unit="kg", symbol="m_i", hard_min=0.0
                    ),
                    Param("volume", "Internal volume.", unit="m^3", symbol="V", hard_min=0.0),
                    Param(
                        "fill_fraction",
                        "Share of the volume that is filled in operation.",
                        symbol="f",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param(
                        "operating_density",
                        "Density of the contents in operation.",
                        unit="kg/m^3",
                        symbol="ρ",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=100,
            ),
            Param(
                "test_density",
                "Density of the test liquid.",
                unit="kg/m^3",
                symbol="ρ_t",
                default=1000.0,
                default_reason="Water.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "insulation_share_in_test",
                "Share of the insulation in place during the test: 0 when it is fitted after the test.",
                symbol="s_i",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="On the safe side.",
            ),
        ),
        outputs=(
            Output("operating_weight", "Weight in operation.", "kN", "G_o"),
            Output("test_weight", "Weight during the hydrostatic test, all items full.", "kN", "G_t"),
            Output("empty_weight", "Empty weight with insulation.", "kN", "G_e"),
            Output("erection_weight", "Weight without insulation and contents.", "kN", "G_er"),
            Output("operating_contents", "Mass of the contents in operation.", "kg", "m_o"),
            Output("test_contents", "Mass of the test liquid.", "kg", "m_t"),
        ),
        formulas=(
            "m_o = Σ f V ρ, m_t = ρ_t Σ V",
            "G_o = g (Σ m_e + Σ m_i + m_o)",
            "G_t = g (Σ m_e + s_i Σ m_i + m_t)",
            "G_e = g (Σ m_e + Σ m_i), G_er = g Σ m_e",
        ),
        assumptions=("All items are tested at the same time, which gives the largest test weight.",),
        limitations=(
            "Platforms, piping, snow, ice and people come on top.",
            "Uplift from wind or earthquake is governed by the empty or erection weight, not by the operating weight.",
        ),
        sources=(
            Source(
                title="Weight of equipment from its masses",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Sum of masses",
                note="Own derivation: mass times standard gravity, 9.80665 m/s².",
            ),
        ),
        related=(
            "mechanical/L-1108",
            "mechanical/L-1102",
        ),
        formula=_formula,
    )
)
