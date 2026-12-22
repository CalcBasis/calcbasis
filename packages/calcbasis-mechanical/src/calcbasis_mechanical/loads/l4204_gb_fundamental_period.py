"""mechanical/L-4204 — empirical fundamental period of structures, GB 50009-2012 appendix F."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4204"

TYPES = (
    "tall_structure_steel",
    "tall_structure_concrete",
    "brick_chimney",
    "concrete_chimney",
    "column_tower",
    "frame_tower",
    "steel_building_storeys",
    "concrete_building_storeys",
    "concrete_frame",
    "concrete_shear_wall",
)

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Appendix F, expressions (F.1.1) to (F.2.2-2)",
    note="T_1 = (0.007 to 0.013)H for general towers, the larger for steel and the smaller for concrete; brick "
    "chimneys up to 60 m 0.23 + 0.22×10⁻² H²/d; concrete chimneys up to 150 m 0.41 + 0.10×10⁻² H²/d and "
    "150 to 210 m 0.53 + 0.08×10⁻² H²/d, d the outer diameter at half height; process towers with walls up "
    "to 30 mm 0.35 + 0.85×10⁻³ H²/D_0 (H²/D_0 < 700) or 0.25 + 0.99×10⁻³ H²/D_0, frame-supported "
    "0.56 + 0.40×10⁻³ H²/D_0; buildings (0.10 to 0.15)n steel and (0.05 to 0.10)n concrete; concrete frames "
    "0.25 + 0.53×10⁻³ H²/∛B, shear walls 0.03 + 0.03 H/∛B. Read from the formula images of a public "
    "full-text copy of the 2012 edition (yuanlin8.com building code library).",
)


def _need(v, *names):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {v['structure_type']} needs " + ", ".join(missing) + ".",
            hint="Each structure type uses its own expression of appendix F.",
        )


def _formula(v, ctx):
    kind, H = v["structure_type"], v["height"]
    low = high = None
    if kind in ("tall_structure_steel", "tall_structure_concrete"):
        _need(v, "height")
        low, high = 0.007 * H, 0.013 * H
        period = high if kind == "tall_structure_steel" else low
    elif kind in ("brick_chimney", "concrete_chimney"):
        _need(v, "height", "diameter")
        r = H**2 / v["diameter"]
        if kind == "brick_chimney":
            if H > 60.0:
                raise CalcError("out_of_scope", f"{CALC_ID} does not apply to these inputs: (F.1.2-1) is for brick chimneys up to 60 m. No result is returned.", hint="Use a dynamic analysis.")  # fmt: skip
            period = 0.23 + 0.22e-2 * r
        elif H <= 150.0:
            period = 0.41 + 0.10e-2 * r
        elif H < 210.0:
            period = 0.53 + 0.08e-2 * r
        else:
            raise CalcError("out_of_scope", f"{CALC_ID} does not apply to these inputs: concrete chimneys of 210 m and more are outside appendix F. No result is returned.", hint="Use a dynamic analysis.")  # fmt: skip
    elif kind in ("column_tower", "frame_tower"):
        _need(v, "height", "diameter")
        r = H**2 / v["diameter"]
        if kind == "frame_tower":
            period = 0.56 + 0.40e-3 * r
        elif r < 700.0:
            period = 0.35 + 0.85e-3 * r
        else:
            period = 0.25 + 0.99e-3 * r
    elif kind in ("steel_building_storeys", "concrete_building_storeys"):
        _need(v, "storeys")
        n = v["storeys"]
        low, high = (0.10 * n, 0.15 * n) if kind == "steel_building_storeys" else (0.05 * n, 0.10 * n)
        period = high
        ctx.warn(
            "range_given",
            f"Appendix F gives T_1 = {low:.2f} to {high:.2f} s for {n:g} storeys; the result is the upper end and "
            "the lower end is also returned.",
        )
    else:
        _need(v, "height", "width")
        cube = v["width"] ** (1.0 / 3.0)
        period = 0.25 + 0.53e-3 * H**2 / cube if kind == "concrete_frame" else 0.03 + 0.03 * H / cube
    out = {"fundamental_period": period, "natural_frequency": 1.0 / period}
    if low is not None:
        out["period_lower"], out["period_upper"] = low, high
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Empirical fundamental period T_1 (GB 50009 appendix F)",
        version="1.0.0",
        summary=(
            "Approximate fundamental period T_1 of a structure from the empirical expressions of GB 50009-2012 "
            "appendix F: general towers from their height, brick and concrete chimneys and process towers "
            "from height and diameter, tall buildings from the number of storeys, and concrete frames and "
            "shear-wall buildings from height and width. Also returns the frequency 1/T_1 for the wind "
            "vibration factor of mechanical/L-4201. For design the period should come from a dynamic analysis."
        ),
        keywords=(
            "GB 50009",
            "fundamental period",
            "natural period",
            "empirical period formula",
            "chimney period",
            "tower period",
            "building period",
            "natural frequency",
            "基本自振周期",
            "自振周期经验公式",
            "烟囱自振周期",
            "塔架自振周期",
            "高层建筑自振周期",
            "附录F",
        ),
        inputs=(
            Param(
                "structure_type",
                "tall_structure_steel or tall_structure_concrete (F.1.1); brick_chimney, concrete_chimney; "
                "column_tower (process tower on a column or drum base) or frame_tower (on a frame), wall up to "
                "30 mm; steel_building_storeys or concrete_building_storeys (F.2.1); concrete_frame (frames and "
                "frame-shear walls) or concrete_shear_wall (F.2.2).",
                kind="choice",
                choices=TYPES,
            ),
            Param(
                "height",
                "Height H of the structure (towers: from the base slab or pile cap to the top).",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Outer diameter: chimneys at half height d, towers D_0 (height-weighted mean).",
                unit="m",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width B of the building.",
                unit="m",
                symbol="B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("storeys", "Total number of storeys n.", symbol="n", required=False, hard_min=1.0, hard_max=200.0),
        ),
        outputs=(
            Output(
                "fundamental_period",
                "Fundamental period: by F.1.1 the larger value for steel and the smaller for concrete, the upper end of the storey ranges.",
                "s",
                "T_1",
            ),
            Output("natural_frequency", "Fundamental frequency 1/T_1.", "Hz", "f_1"),
            Output(
                "period_lower", "Lower end of the range, where the code gives one.", "s", "T_1,min", intermediate=True
            ),
            Output(
                "period_upper", "Upper end of the range, where the code gives one.", "s", "T_1,max", intermediate=True
            ),
        ),
        formulas=(
            "T_1 = (0.007 ~ 0.013)·H, larger for steel, smaller for concrete",
            "T_1 = 0.23 + 0.22×10⁻²·H²/d (brick chimney, H ≤ 60 m)",
            "T_1 = 0.41 + 0.10×10⁻²·H²/d (H ≤ 150 m), 0.53 + 0.08×10⁻²·H²/d (150 < H < 210 m)",
            "T_1 = 0.35 + 0.85×10⁻³·H²/D_0 (H²/D_0 < 700), 0.25 + 0.99×10⁻³·H²/D_0, frame 0.56 + 0.40×10⁻³·H²/D_0",
            "T_1 = (0.10 ~ 0.15)·n steel, (0.05 ~ 0.10)·n concrete",
            "T_1 = 0.25 + 0.53×10⁻³·H²/∛B frame, 0.03 + 0.03·H/∛B shear wall",
        ),
        assumptions=("The structure is of the kind each expression was fitted for.",),
        limitations=(
            "Process towers with walls over 30 mm need a theoretical formula (F.1.2 item 2.3).",
            "Rows of towers joined by platforms: across the row use the longest period, along it 0.9 times "
            "that (F.1.2 item 2.4); not applied here.",
        ),
        sources=(GB_50009,),
        related=("mechanical/L-4201", "mechanical/V-6305"),
        formula=_formula,
    )
)
