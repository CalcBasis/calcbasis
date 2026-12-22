"""mechanical/L-8201 — equivalent lateral force on non-structural components, GB/T 50011 13.2.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8201"

SOURCE = gb50011(
    "13.2.3, expression (13.2.3)",
    "F = γ η ζ1 ζ2 αmax G at the centre of gravity in the worst direction; γ function factor and η category "
    "factor from appendix M.2 or the relevant standard; ζ1 = 2.0 for precast components, cantilevers, equipment "
    "supported below its centre of mass and flexible systems, else 1.0; ζ2 = 2.0 at the top and 1.0 at the "
    "base, linear over the height; αmax of the frequent earthquake; G including operating contents.",
)


def _formula(v, ctx):
    z2 = v["position_factor"]
    if z2 is None:
        if v["elevation"] is None or v["building_height"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: give position_factor, or elevation and building_height.",
                            hint="ζ2 runs linearly from 1.0 at the base to 2.0 at the top.")  # fmt: skip
        if v["elevation"] > v["building_height"]:
            raise CalcError("invalid_value", f"{CALC_ID}: the elevation is above the building height.",
                            hint="For items on top of the roof use the roof level (ζ2 = 2.0).")  # fmt: skip
        z2 = 1.0 + v["elevation"] / v["building_height"]
    z1 = 2.0 if v["state"] == "flexible" else 1.0
    coef = v["function_factor"] * v["category_factor"] * z1 * z2 * v["alpha_max"]
    return {"lateral_force": coef * v["weight"], "seismic_coefficient": coef, "state_factor": z1,
            "position_factor": z2}  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent lateral force on non-structural components (GB 50011)",
        version="1.0.0",
        summary=(
            "Horizontal seismic force F = γ η ζ1 ζ2 αmax G on a non-structural component or building equipment by "
            "the equivalent lateral force method of GB/T 50011-2010 (2024 edition) 13.2.3, with the state factor "
            "ζ1 (2.0 for precast, cantilever, flexible or top-heavy items) and the position factor ζ2 from 1.0 at "
            "the base to 2.0 at the top."
        ),
        keywords=(
            "GB 50011",
            "non-structural component",
            "equipment seismic force",
            "equivalent lateral force",
            "position factor",
            "非结构构件",
            "等效侧力法",
            "建筑附属设备",
            "设备地震作用",
            "位置系数",
            "状态系数",
            "抗震",
        ),
        inputs=(
            Param(
                "weight",
                "Weight of the component with operating contents.",
                unit="kN",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "alpha_max",
                "αmax of the frequent earthquake (mechanical/L-8003).",
                symbol="α_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "function_factor",
                "Function factor γ (appendix M.2 or the relevant standard).",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "category_factor",
                "Category factor η (appendix M.2 or the relevant standard).",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "state",
                "flexible (precast components, cantilevers, equipment supported below its centre of "
                "mass, flexible systems: ζ1 = 2.0) or rigid (ζ1 = 1.0).",
                kind="choice",
                choices=("rigid", "flexible"),
            ),  # fmt: skip
            Param(
                "position_factor",
                "Position factor ζ2, if known (e.g. from time-history results).",
                symbol="ζ_2",
                required=False,
                hard_min=1.0,
            ),  # fmt: skip
            Param(
                "elevation", "Height of the support above the base.", unit="m", symbol="z", required=False, hard_min=0.0
            ),  # fmt: skip
            Param(
                "building_height",
                "Height of the building.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
        ),
        outputs=(
            Output("lateral_force", "Horizontal seismic force at the centre of gravity.", "kN", "F"),
            Output("seismic_coefficient", "γ η ζ1 ζ2 αmax.", "1", "F/G", intermediate=True),
            Output("state_factor", "State factor.", "1", "ζ_1", intermediate=True),
            Output("position_factor", "Position factor.", "1", "ζ_2", intermediate=True),
        ),
        formulas=(
            "F = γ η ζ_1 ζ_2 α_max G",
            "ζ_1 = 2.0 (precast, cantilever, top-heavy, flexible), 1.0 otherwise; ζ_2 = 1 + z/H",
        ),
        assumptions=(
            "The component is light compared with its storey, so its own seismic force can be found by "
            "the equivalent lateral force method (13.2.2).",
        ),  # fmt: skip
        limitations=(
            "Equipment with a period above 0.1 s weighing more than 1 % of its storey, or more than 10 %, should be "
            "in the structural model or use the floor spectrum (13.2.2 item 3).",
            "Effects of relative support displacement (13.2.4) are separate.",
            "γ and η of appendix M.2 are inputs.",
        ),
        sources=(SOURCE,),
        related=("mechanical/L-8003",),
        formula=_formula,
    )
)
