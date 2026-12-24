"""mechanical/C-9506 — Insulation of a mass concrete surface (GB 50496)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50496, positive
from ._mass import SCOPE

CALC_ID = "mechanical/C-9506"
_COVER = {
    "open_with_sheet_on_concrete": (2.0, 2.3),
    "open_with_sheet_on_top": (1.6, 1.9),
    "open_between_two_sheets": (1.3, 1.5),
    "windproof": (1.3, 1.5),
}


def _formula(v, ctx):
    factor = _COVER[v["cover"]][0 if v["wind"] == "up_to_4" else 1]
    concrete, material, h = v["concrete_conductivity"], v["insulation_conductivity"], v["thickness"]
    needed = 0.5 * h * material * v["surface_to_air"] / (concrete * v["core_to_surface"]) * factor
    result = {"insulation_thickness": 1000.0 * needed, "wind_factor": factor}
    layers = v["layers"]
    if layers is not None and v["surface_coefficient"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the layers need surface_coefficient.",
            hint="Read it from Table C.0.2 by wind speed and surface.",
        )
    if v["surface_coefficient"] is not None:
        if layers is None:
            inside = needed / material
        else:
            if any(r["conductivity"] <= 0.0 for r in layers):
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: each layer needs a conductivity above zero.",
                    hint="Table C.0.1-1 of the standard lists values.",
                )
            inside = sum(r["layer_thickness"] / 1000.0 / r["conductivity"] for r in layers)
        resistance = inside + 1.0 / v["surface_coefficient"]
        virtual = concrete * resistance
        result.update(
            resistance=resistance,
            transfer_coefficient=1.0 / resistance,
            virtual_thickness=virtual,
            total_thickness=h + virtual,
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Insulation of a mass concrete surface (GB 50496)",
        version="1.0.0",
        summary="Thickness of the insulation that keeps the surface of mass concrete warm, and the thickness of concrete that it stands for, to GB 50496-2018, Appendix C.",
        keywords=(
            "insulation on fresh concrete",
            "盖保温材料",
            "mass concrete",
            "insulation thickness",
            "curing",
            "surface insulation",
            "thermal resistance",
            "equivalent thickness",
            "大体积混凝土",
            "保温层厚度",
            "保温养护",
            "导热系数",
            "传热系数修正值",
            "虚拟厚度",
            "GB 50496",
        ),
        inputs=(
            positive("thickness", "Thickness of the concrete.", "m", "h"),
            positive(
                "insulation_conductivity",
                "Conductivity of the insulation, from Table C.0.1-1 or the maker.",
                "W/(m*K)",
                "λ_i",
            ),
            positive(
                "concrete_conductivity", "Conductivity of the concrete, 1.51 to 2.33 in the standard.", "W/(m*K)", "λ_0"
            ),
            Param(
                "surface_to_air",
                "Surface of the concrete less the air. The standard takes 15 to 20.",
                unit="delta_degC",
                symbol="ΔT_s",
                default=20.0,
                default_reason="the upper value of the standard gives the thicker insulation",
                hard_min=1.0,
                hard_max=60.0,
            ),
            Param(
                "core_to_surface",
                "Core less the surface. The standard takes 20 to 25.",
                unit="delta_degC",
                symbol="ΔT_c",
                default=20.0,
                default_reason="the lower value of the standard gives the thicker insulation",
                hard_min=1.0,
                hard_max=60.0,
            ),
            Param(
                "cover",
                "How the insulation stops the wind. open: wind blows through the material, windproof: it does not. Sheets are layers that stop the wind.",
                kind="choice",
                choices=(
                    "open_with_sheet_on_concrete",
                    "open_with_sheet_on_top",
                    "open_between_two_sheets",
                    "windproof",
                ),
            ),
            Param(
                "wind",
                "Wind speed in m/s.",
                kind="choice",
                choices=("up_to_4", "above_4"),
                default="above_4",
                default_reason="the larger factor",
            ),
            positive(
                "surface_coefficient",
                "Heat transfer from a solid to the air, from Table C.0.2 by wind speed. Needed for the virtual thickness.",
                "W/(m**2*K)",
                "β_μ",
                False,
            ),
            Param(
                "layers",
                "Layers of the insulation that is really used, for the virtual thickness.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(
                    Param("layer_thickness", "Thickness of the layer.", unit="mm", symbol="δ_j", hard_min=0.0),
                    Param("conductivity", "Conductivity of the layer.", unit="W/(m*K)", symbol="λ_j", hard_min=0.0),
                ),
            ),
        ),
        outputs=(
            Output("insulation_thickness", "Thickness of the insulation.", "mm", "δ"),
            Output("wind_factor", "Factor for wind and cover.", "1", "K_b"),
            Output(
                "resistance", "Thermal resistance of the insulation with the air at its surface.", "m**2*K/W", "R_s"
            ),
            Output("transfer_coefficient", "Heat transfer coefficient of the insulation.", "W/(m**2*K)", "β_s"),
            Output("virtual_thickness", "Thickness of concrete that the insulation stands for.", "m", "h_v"),
            Output("total_thickness", "Concrete with this thickness, for C-9504.", "m", "H"),
        ),
        formulas=(
            "δ = 0.5·h·λ_i·ΔT_s/(λ_0·ΔT_c)·K_b",
            "R_s = Σ(δ_j/λ_j) + 1/β_μ, without layers δ/λ_i + 1/β_μ",
            "β_s = 1/R_s, h_v = λ_0/β_s",
            "H = h + h_v",
        ),
        assumptions=(
            "The heat from the core to the surface equals the heat that passes the insulation.",
            "ΔT_s = T_s − T_q and ΔT_c = T_max − T_b, three to five days after the pour. K_b comes from Table C.0.1-2.",
        ),
        limitations=(
            SCOPE,
            "Adjust the insulation on site to the measured temperatures (5.1.3).",
            "Take the insulation off only when surface and air differ by 20 K or less (3.0.4).",
            "The heat stored in the insulation is left out.",
        ),
        sources=(
            gb50496(
                "3.0.4, C.0.1, C.0.2, C.0.3, C.0.4", "Thickness of the insulation, resistance, and virtual thickness."
            ),
        ),
        related=(
            "mechanical/C-9504",
            "mechanical/C-9501",
            "mechanical/C-9505",
        ),
        formula=_formula,
    )
)
