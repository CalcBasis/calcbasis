"""mechanical/V-9011 — fouling resistance, cleanliness factor and excess area of a heat exchanger."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9011"

MARGINS = Source(
    title="Relations between clean and fouled overall coefficient, fouling resistance, cleanliness factor "
    "and excess area (standard heat exchanger design practice)",
    license_status="own_derivation",
    note="From 1/U_d = 1/U_c + R_f and Q = U·A·ΔT_m at the same duty and temperature difference: the area "
    "needed fouled over the area needed clean is U_c/U_d = 1 + U_c·R_f, and the cleanliness factor is "
    "CF = U_d/U_c. The three ways of stating a fouling allowance are described in heat exchanger design "
    "texts (e.g. Shah and Sekulić, Fundamentals of Heat Exchanger Design, chapter 13; Kakaç and Liu), which "
    "were not read for this entry; the relations follow directly from the two equations.",
)

_GIVEN = ("fouling_resistance", "service_coefficient", "cleanliness_factor", "excess_area")


def _formula(v, ctx):
    u_clean = v["clean_coefficient"]
    given = [name for name in _GIVEN if v[name] is not None]
    if len(given) != 1:
        raise CalcError(
            "missing_input" if not given else "invalid_value",
            f"{CALC_ID}: give exactly one of {', '.join(_GIVEN)}; {len(given)} were given.",
            hint="The other three are calculated from the one given and the clean coefficient.",
        )
    name = given[0]
    if name == "fouling_resistance":
        u_dirty = 1.0 / (1.0 / u_clean + v[name])
    elif name == "service_coefficient":
        u_dirty = v[name]
        if u_dirty > u_clean * (1.0 + 1e-12):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the service coefficient ({u_dirty:g}) is higher than the clean coefficient "
                f"({u_clean:g} W/(m²·K)).",
                hint="The fouled coefficient cannot exceed the clean one; check that they are not exchanged.",
            )
    elif name == "cleanliness_factor":
        u_dirty = v[name] * u_clean
    else:
        u_dirty = u_clean / (1.0 + v[name])
    fouling = max(1.0 / u_dirty - 1.0 / u_clean, 0.0)
    excess = u_clean / u_dirty - 1.0
    if excess > 0.5:
        ctx.warn(
            "large_fouling_allowance",
            f"The fouling allowance adds {excess:.0%} to the clean area. An exchanger this oversized runs "
            "at low velocity or with a throttled utility when clean, which itself promotes fouling; review "
            "the allowance.",
        )
    out = {
        "service_coefficient_result": u_dirty,
        "fouling_resistance_result": fouling,
        "cleanliness_factor_result": u_dirty / u_clean,
        "excess_area_result": excess,
    }
    if v["required_coefficient"] is not None:
        out["overdesign"] = u_dirty / v["required_coefficient"] - 1.0
        if out["overdesign"] < 0.0:
            ctx.warn(
                "underdesigned",
                f"The fouled coefficient is {-out['overdesign']:.1%} below the coefficient the duty requires: "
                "the exchanger does not reach its duty when fouled.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fouling allowance: fouling resistance, cleanliness factor and excess area",
        version="1.0.0",
        summary=(
            "Converts between the ways a fouling allowance is stated for a heat exchanger: total fouling "
            "resistance R_f, fouled (service) coefficient U_d, cleanliness factor CF = U_d/U_c and excess "
            "area over the clean exchanger, U_c/U_d − 1. With the coefficient the duty requires it also "
            "gives the overdesign."
        ),
        keywords=(
            "fouling allowance",
            "cleanliness factor",
            "excess area",
            "overdesign",
            "over surface",
            "fouled coefficient",
            "dirty coefficient",
            "area margin",
            "面积裕量",
            "清洁系数",
            "污垢裕量",
            "污垢热阻",
            "设计裕量",
            "富裕面积",
        ),
        inputs=(
            Param(
                "clean_coefficient",
                "Overall heat transfer coefficient of the clean exchanger.",
                unit="W/(m**2*K)",
                symbol="U_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fouling_resistance",
                "Total fouling resistance of both sides, on the same surface as the coefficients. Give "
                "exactly one of the four allowances.",
                unit="m**2*K/W",
                symbol="R_f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "service_coefficient",
                "Overall coefficient of the fouled exchanger.",
                unit="W/(m**2*K)",
                symbol="U_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cleanliness_factor",
                "Fouled over clean coefficient, U_d/U_c.",
                unit="1",
                symbol="CF",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "excess_area",
                "Area added for fouling as a fraction of the clean area (0.25 for 25 %).",
                unit="1",
                symbol="OS",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "required_coefficient",
                "Coefficient the duty requires with the installed area, Q/(A·ΔT_m) (optional; gives the overdesign).",
                unit="W/(m**2*K)",
                symbol="U_req",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("service_coefficient_result", "Overall coefficient of the fouled exchanger.", "W/(m**2*K)", "U_d"),
            Output("fouling_resistance_result", "Total fouling resistance.", "m**2*K/W", "R_f"),
            Output("cleanliness_factor_result", "Fouled over clean coefficient.", "1", "CF"),
            Output("excess_area_result", "Area added for fouling over the clean area.", "1", "OS"),
            Output(
                "overdesign",
                "Fouled coefficient over the required coefficient, less one (with required_coefficient).",
                "1",
                "OD",
            ),
        ),
        formulas=(
            "1/U_d = 1/U_c + R_f",
            "CF = U_d/U_c",
            "OS = U_c/U_d − 1 = U_c·R_f",
            "OD = U_d/U_req − 1",
        ),
        assumptions=(
            "Clean and fouled exchanger transfer the same duty at the same mean temperature difference.",
            "All coefficients and the fouling resistance refer to the same surface.",
        ),
        limitations=(
            "The same fouling resistance is a small allowance on a low coefficient and a large one on a "
            "high coefficient: compare allowances as excess area, not as resistance.",
            "No fouling data are given here; the change of the flows and temperatures of the clean, "
            "oversized exchanger in operation is not calculated.",
        ),
        sources=(MARGINS,),
        related=("mechanical/V-9008", "mechanical/V-9001", "mechanical/V-9002"),
        formula=_formula,
    )
)
