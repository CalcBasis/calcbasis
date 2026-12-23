"""mechanical/G-7685 — wind loads for fatigue of a cantilevered sign or signal structure."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import state_report

CALC_ID = "mechanical/G-7685"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_PSF = 0.04788025898033584
# Importance factors for galloping, natural gusts and truck gusts
_IMPORTANCE = {
    ("sign", "I"): (1.0, 1.0, 1.0),
    ("sign", "II"): (0.70, 0.85, 0.90),
    ("sign", "III"): (0.40, 0.70, 0.80),
    ("signal", "I"): (1.0, 1.0, 1.0),
    ("signal", "II"): (0.65, 0.80, 0.85),
    ("signal", "III"): (0.30, 0.55, 0.70),
}


def _formula(v, ctx):
    gallop, natural, truck = _IMPORTANCE[(v["structure"], v["category"])]
    p_gallop, p_natural, p_truck = 21.0 * gallop * _PSF, 5.2 * natural * _PSF, 18.8 * truck * _PSF
    forces, moments = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    for row in v["items"]:
        height = min(max((10.0 - row["height"]) / 4.0, 0.0), 1.0)
        parts = (
            p_gallop * row["galloping_area"] if v["galloping"] == "yes" else 0.0,
            p_natural * row["drag"] * row["front_area"],
            p_truck * height * row["drag"] * row["under_area"],
        )
        for k, force in enumerate(parts):
            forces[k] += force
            moments[k] += force * row["distance"]
    names = ("galloping", "natural", "truck")
    out = {f"{n}_force": f for n, f in zip(names, forces, strict=True)}
    out |= {f"{n}_moment": m for n, m in zip(names, moments, strict=True)}
    out |= {
        "galloping_pressure": p_gallop,
        "natural_pressure": p_natural,
        "truck_pressure": p_truck,
        "greatest_moment": max(moments),
    }
    if v["section_modulus"] is not None:
        stress = max(moments) * 1.0e6 / v["section_modulus"]
        out["stress_range"] = stress
        if v["threshold"] is not None:
            out["fatigue_use"] = stress / v["threshold"]
            if stress > v["threshold"]:
                ctx.warn(
                    "above_threshold",
                    "The stress range is above the threshold of the detail, so its life is not infinite.",
                )
    if v["galloping"] == "no":
        ctx.warn(
            "galloping_left_out",
            "Galloping is left out. Confirm that the damper works, or that the owner accepts this.",
        )
    if forces[2] == 0.0:
        ctx.warn(
            "no_truck_gust", "No truck gust acts. The areas are zero, or everything is 10 m or more above the road."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue wind loads on a cantilevered sign or traffic signal structure",
        version="1.0.0",
        summary="Galloping, natural gust and truck gust loads on a mast arm with signs or signals, with the moments and the stress range at the arm connection.",
        keywords=(
            "cantilevered sign structure fatigue wind load",
            "traffic signal mast arm galloping fatigue",
            "truck induced gust sign structure",
            "natural wind gust fatigue pressure sign support",
            "悬臂标志 疲劳 风荷载",
            "信号灯 悬臂 横臂 驰振 疲劳",
            "标志杆 卡车 阵风 疲劳应力幅",
        ),
        inputs=(
            Param(
                "structure", "Sign structure or traffic signal structure.", kind="choice", choices=("sign", "signal")
            ),
            Param(
                "category",
                "Importance category. I: high hazard, such as fast busy roads without effective dampers. III: roads of 60 km/h or less, or no traffic in reach. II: all others.",
                kind="choice",
                choices=("I", "II", "III"),
            ),
            Param(
                "galloping",
                "Include galloping.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Cantilevered arms can gallop.",
            ),
            Param(
                "items",
                "Signs, signal heads and pieces of the arm.",
                kind="table",
                symbol="i",
                fields=(
                    Param(
                        "front_area",
                        "Area seen from the front, for natural gusts.",
                        unit="m^2",
                        symbol="A_f",
                        hard_min=0.0,
                    ),
                    Param("drag", "Drag coefficient.", unit="1", symbol="C_d", **_POS),
                    Param(
                        "distance",
                        "Distance from the arm connection to the centre of the area.",
                        unit="m",
                        symbol="x",
                        **_POS,
                    ),
                    Param(
                        "galloping_area",
                        "Front area that takes part in galloping: signs and signal heads. Zero for the arm.",
                        unit="m^2",
                        symbol="A_g",
                        hard_min=0.0,
                    ),
                    Param(
                        "under_area",
                        "Area seen from below within the 3.7 m of arm above the truck lane.",
                        unit="m^2",
                        symbol="A_u",
                        hard_min=0.0,
                    ),
                    Param("height", "Height of the underside above the road.", unit="m", symbol="h", **_POS),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "section_modulus",
                "Section modulus of the arm at the connection.",
                unit="mm^3",
                symbol="S",
                required=False,
                **_POS,
            ),
            Param(
                "threshold",
                "Fatigue threshold of the weld detail for infinite life.",
                unit="MPa",
                symbol="F_TH",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("greatest_moment", "Greatest of the three moments at the arm connection.", "kN*m", "M_max"),
            Output("galloping_force", "Vertical force from galloping.", "kN", "F_G"),
            Output("natural_force", "Horizontal force from natural gusts.", "kN", "F_NW"),
            Output("truck_force", "Vertical force from truck gusts.", "kN", "F_TG"),
            Output("galloping_moment", "Moment in the vertical plane from galloping.", "kN*m", "M_G"),
            Output(
                "natural_moment",
                "Moment in the horizontal plane from natural gusts. It twists the pole.",
                "kN*m",
                "M_NW",
            ),
            Output("truck_moment", "Moment in the vertical plane from truck gusts.", "kN*m", "M_TG"),
            Output("stress_range", "Stress range in the arm at the connection.", "MPa", "f_r"),
            Output("fatigue_use", "Stress range over the threshold. At most 1.", "1", "η"),
            Output("galloping_pressure", "Pressure range for galloping.", "kPa", "P_G", intermediate=True),
            Output(
                "natural_pressure",
                "Pressure range for natural gusts, before the drag coefficient.",
                "kPa",
                "P_NW",
                intermediate=True,
            ),
            Output(
                "truck_pressure",
                "Pressure range for truck gusts up to 6 m, before the drag coefficient.",
                "kPa",
                "P_TG",
                intermediate=True,
            ),
        ),
        formulas=(
            "P_G = 21 psf·I_F; F_G = P_G·ΣA_g",
            "P_NW = 5.2 psf·I_F; F_NW = P_NW·Σ(C_d·A_f)",
            "P_TG = 18.8 psf·I_F; F_TG = P_TG·Σ(k_h·C_d·A_u)",
            "k_h = (10 m − h)/4 m, between 0 and 1",
            "M = Σ(F_i·x_i) for each load",
            "f_r = M_max/S ≤ F_TH",
        ),
        assumptions=(
            "Each load is an equivalent static range that acts alone.",
            "Importance factors for galloping, natural gusts and truck gusts are 1.0, 1.0, 1.0 in category I. Signs have 0.70, 0.85, 0.90 in category II and 0.40, 0.70, 0.80 in category III. Signals have 0.65, 0.80, 0.85 and 0.30, 0.55, 0.70.",
        ),
        limitations=(
            "The natural gust pressure belongs to a yearly mean wind of 5 m/s (11.2 mph), and the truck gust to 105 km/h (65 mph). Use site values where they are higher.",
            "The wind on the pole, the pole base, the anchor rods and the strength under full wind are not included.",
            "Take the threshold from the fatigue table of your code for the actual weld, plate and tube sizes.",
            "The reports quote the AASHTO specifications for structural supports of 2013 and 2015. Check the edition that your project uses.",
        ),
        sources=(
            state_report("signal_fatigue", "Sections 4.3.2 to 4.3.4, Table 4.4, pages 29 to 34"),
            state_report("vms_fatigue", "Truck gust: 12 ft of structure, full up to 19.7 ft and zero at 32.8 ft"),
            state_report("sign_lrfd", "Appendix C, Examples C2 and C3"),
        ),
        related=(
            "mechanical/G-9407",
            "mechanical/G-7686",
        ),
        formula=_formula,
    )
)
