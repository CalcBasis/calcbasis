"""mechanical/H-1402 — thermal interface material between two faces."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error
from ._joints import JOINT_GUIDE

CALC_ID = "mechanical/H-1402"


FILLER = own(
    "Filled joint",
    "Derived from Fourier's law for the filler and its faces in series and the voids beside them.",
)


def _formula(v, ctx):
    k, face, share = v["conductivity"], v["face_resistance"] * 1e-6, v["wetted_share"]
    area = v["area"] * 1e-4

    def resistance(s):
        return 1.0 / (share / (s / k + 2.0 * face) + (1.0 - share) * v["void_conductivity"] / s)

    s = v["thickness"] * 1e-6
    r, sound = resistance(s), s / k + 2.0 * face
    out = {
        "area_resistance": r * 1e6,
        "joint_resistance": r / area,
        "conductance": 1.0 / r,
        "filler_share": s / k / sound,
        "void_factor": r / sound,
    }
    if v["heat_flow"] is None:
        if v["drop_limit"] is not None:
            raise CalcError("missing_input", f"{CALC_ID}: drop_limit needs heat_flow.", hint="Give the heat flow.")
        return out
    flux = v["heat_flow"] / area
    out |= {"heat_flux": flux / 1e4, "temperature_drop": flux * r}
    limit = v["drop_limit"]
    if limit is not None:
        if flux * r > limit:
            ctx.warn("drop_too_large", "The temperature drop passes its limit.")
        if flux * resistance(1e-9) >= limit:
            raise scope_error(
                CALC_ID, "the faces alone pass the permitted drop.", "A larger area or a better contact is needed."
            )
        low, high = 1e-9, 1e-6
        while flux * resistance(high) < limit:
            high *= 2.0
            if high > 1.0:
                raise scope_error(CALC_ID, "the drop stays below its limit at any thickness.", "Check the inputs.")
        for _ in range(100):
            middle = (low + high) / 2.0
            low, high = (middle, high) if flux * resistance(middle) < limit else (low, middle)
        out["thickness_limit"] = low * 1e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal grease, pad or gap filler: resistance and temperature drop",
        version="1.0.0",
        summary=(
            "Thermal resistance of a joint filled with grease, adhesive, a pad, a foil or gas, with the "
            "resistance at its two faces and the share that is really wetted, the temperature drop at a power, "
            "and the greatest thickness for a permitted drop."
        ),
        keywords=(
            "thermal interface material resistance",
            "thermal grease thickness temperature drop",
            "thermal pad resistance",
            "gap filler thermal resistance",
            "bond line thickness",
            "导热硅脂热阻",
            "导热垫片热阻",
            "界面材料热阻",
            "导热胶厚度",
            "填缝材料温降",
            "界面温差",
        ),
        inputs=(
            positive("thickness", "Thickness of the filler in the pressed joint.", "µm", "s"),
            positive("conductivity", "Conductivity of the filler.", "W/(m*K)", "k"),
            Param(
                "face_resistance",
                "Resistance of the filler at each of the two faces, per area.",
                unit="mm**2*K/W",
                symbol="r_f",
                hard_min=0.0,
                default=0.0,
                default_reason="filler that wets both faces",
            ),
            Param(
                "wetted_share",
                "Share of the area that the filler covers.",
                unit="1",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="no voids",
            ),
            Param(
                "void_conductivity",
                "Conductivity of what fills the voids, air for example.",
                unit="W/(m*K)",
                symbol="k_v",
                hard_min=0.0,
                default=0.0,
                default_reason="voids do not conduct",
            ),
            positive("area", "Area of the joint.", "cm**2", "A"),
            positive("heat_flow", "Heat flow through the joint.", "W", "Q", required=False),
            positive("drop_limit", "Greatest temperature drop permitted.", "delta_degC", "Δt_m", required=False),
        ),
        outputs=(
            Output("area_resistance", "Resistance of the joint per area.", "mm**2*K/W", "r"),
            Output("joint_resistance", "Thermal resistance of the joint.", "K/W", "R"),
            Output("conductance", "Conductance of the joint.", "W/(m**2*K)", "h"),
            Output("filler_share", "Share of the bulk of the filler in the resistance.", "1", "x_b"),
            Output("void_factor", "Resistance over that without voids.", "1", "x_v"),
            Output("heat_flux", "Heat flux through the joint.", "W/cm**2", "q"),
            Output("temperature_drop", "Temperature drop at the joint.", "delta_degC", "Δt"),
            Output("thickness_limit", "Greatest thickness for the permitted drop.", "\u00b5m", "s_m"),
        ),
        formulas=(
            "r_1 = s/k + 2·r_f",
            "r = 1/(x/r_1 + (1 − x)·k_v/s), x_v = r/r_1, x_b = (s/k)/r_1",
            "R = r/A, h = 1/r, q = Q/A, Δt = q·r",
            "s_m: Δt(s_m) = Δt_m",
        ),
        assumptions=(
            "Heat flows straight through the joint; voids and filler lie side by side.",
            "The filler has the same thickness everywhere.",
        ),
        limitations=(
            (
                "The thickness under pressure, not that on delivery, counts: greases flow out and pads are squeezed. "
                "Bent plates make thick joints at the edge or in the middle."
            ),
            (
                "Values of the makers often hold for high pressure; the resistance at the faces of pads falls with "
                "the pressure."
            ),
        ),
        sources=(
            FILLER,
            JOINT_GUIDE,
        ),
        related=(
            "mechanical/H-1401",
            "mechanical/H-1405",
            "mechanical/H-1001",
        ),
        formula=_formula,
    )
)
