"""mechanical/L-8002 — site class from the equivalent shear-wave velocity and overburden thickness.

GB/T 50011-2010 (2024 edition) 4.1.5 and GB 55002-2021 Table 3.1.3.
"""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011, gb55002

CALC_ID = "mechanical/L-8002"
MAX_DEPTH = 20.0
CLASS_INDEX = {"I0": 0.0, "I1": 1.0, "II": 2.0, "III": 3.0, "IV": 4.0}


def site_class(velocity: float, cover: float) -> str:
    """GB 55002 Table 3.1.3: velocity is Vs of rock or Vse of soil (m/s), cover the overburden thickness (m)."""
    if velocity > 800.0:
        return "I0"
    if velocity > 500.0:
        return "I1"
    if velocity > 250.0:
        return "I1" if cover < 5.0 else "II"
    if velocity > 150.0:
        if cover < 3.0:
            return "I1"
        return "II" if cover <= 50.0 else "III"
    if cover < 3.0:
        return "I1"
    if cover <= 15.0:
        return "II"
    return "III" if cover <= 80.0 else "IV"


def _formula(v, ctx):
    cover = v["overburden_thickness"]
    rows = v["layers"]
    if cover == 0.0:
        rock = v["rock_velocity"]
        if rock is None:
            raise CalcError("missing_input", f"{CALC_ID}: with no overburden the class follows the rock Vs.",
                            hint="Give rock_velocity, the shear-wave velocity of the rock at the surface.")  # fmt: skip
        cls = site_class(rock, 0.0)
        return {"site_class_index": CLASS_INDEX[cls], "classification_velocity": rock}
    if not rows:
        raise CalcError("missing_input", f"{CALC_ID}: give the soil layers to compute Vse.",
                        hint="layers lists thickness and shear-wave velocity from the surface down.")  # fmt: skip
    d0 = min(cover, MAX_DEPTH)
    depth = 0.0
    time = 0.0
    for r in rows:
        if depth >= d0:
            break
        d = min(r["thickness"], d0 - depth)
        time += d / r["shear_wave_velocity"]
        depth += d
    if depth < d0 - 1e-9:
        raise CalcError("missing_input", f"{CALC_ID}: the layers reach {depth:g} m, short of the computing "
                        f"depth {d0:g} m.",
                        hint="d0 is the smaller of the overburden thickness and 20 m; list layers down to it.")  # fmt: skip
    vse = d0 / time
    cls = site_class(vse, cover)
    ctx.warn("site_class", f"Site class {cls} (Vse = {vse:.1f} m/s, overburden {cover:g} m).")
    lims = (150.0, 250.0, 500.0)
    if any(abs(vse - b) / b <= 0.15 for b in lims) or any(
        abs(cover - b) / b <= 0.15 for b in (3.0, 5.0, 15.0, 50.0, 80.0)
    ):
        ctx.warn("near_boundary", "Vse or the overburden is within 15 % of a class boundary: GB 55002 3.1.3 "
                 "commentary allows the characteristic period to be interpolated between the two classes.")  # fmt: skip
    return {
        "site_class_index": CLASS_INDEX[cls],
        "classification_velocity": vse,
        "equivalent_velocity": vse,
        "computing_depth": d0,
        "travel_time": time,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Site class from the equivalent shear-wave velocity (GB 55002, GB 50011)",
        version="1.0.0",
        summary=(
            "Equivalent shear-wave velocity Vse = d0/Σ(di/vsi) over the smaller of the overburden and 20 m "
            "(GB/T 50011 4.1.5) and the site class I0, I1, II, III or IV from Vse and the overburden thickness "
            "(GB 55002-2021 Table 3.1.3)."
        ),
        keywords=(
            "GB 55002",
            "site class",
            "equivalent shear wave velocity",
            "场地类别",
            "等效剪切波速",
            "覆盖层厚度",
            "抗震",
        ),  # fmt: skip
        inputs=(
            Param(
                "overburden_thickness",
                "Overburden thickness by GB 50011 4.1.4 (0 for rock at the surface).",
                unit="m",
                symbol="d_ov",
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "layers",
                "Soil layers from the surface down, at least to the computing depth.",
                kind="table",
                fields=(
                    Param("thickness", "Layer thickness.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "shear_wave_velocity",
                        "Shear-wave velocity of the layer.",
                        unit="m/s",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),  # fmt: skip
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
            Param(
                "rock_velocity",
                "Shear-wave velocity of rock at the surface (overburden 0).",
                unit="m/s",
                symbol="v_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
        ),
        outputs=(
            Output("site_class_index", "Site class: 0 = I0, 1 = I1, 2 = II, 3 = III, 4 = IV.", "1", "class"),
            Output("classification_velocity", "Velocity used for the class (Vse, or Vs of rock).", "m/s", "v"),
            Output("equivalent_velocity", "Equivalent shear-wave velocity.", "m/s", "v_se"),
            Output("computing_depth", "Computing depth d0.", "m", "d_0", intermediate=True),
            Output("travel_time", "Shear-wave travel time to d0.", "s", "t", intermediate=True),
        ),
        formulas=(
            "v_se = d_0 / t, t = Σ d_i / v_si, d_0 = min(d_ov, 20 m)",
            "class from v_se and d_ov by GB 55002 Table 3.1.3",
        ),  # fmt: skip
        assumptions=(
            "A value equal to a range bound of the overburden column belongs to the range that lists it "
            "(3 to 50 m and 3 to 15 m include their ends).",
        ),
        limitations=(
            "The overburden thickness itself (GB 50011 4.1.4 rules on 500 and 400 m/s layers, boulders and "
            "volcanic hard layers) is the user's input.",
            "Interpolating Tg near class boundaries is left to the designer; a warning flags those cases.",
        ),
        sources=(
            gb50011(
                "4.1.5, expressions (4.1.5-1) and (4.1.5-2)",
                "v_se = d0/t, t = Σ(di/vsi), d0 the smaller of the overburden thickness and 20 m.",
            ),  # fmt: skip
            gb55002(
                "3.1.3, Table 3.1.3",
                "Vs > 800: I0; 800 ≥ Vs > 500: I1; 500 ≥ Vse > 250: I1 below 5 m, II at 5 m or more; "
                "250 ≥ Vse > 150: I1 below 3 m, II 3 to 50 m, III above 50 m; Vse ≤ 150: I1 below 3 m, "
                "II 3 to 15 m, III 15 to 80 m, IV above 80 m. Supersedes GB 50011 4.1.6.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-8004",),
        formula=_formula,
    )
)
