"""mechanical/V-8319 — mass estimate of a shell-and-tube exchanger: shell, tubes and water fill."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8319"

GEOMETRY = Source(
    title="Mass from volume and density (geometry)",
    license_status="public_domain",
    note="Shell cylinder π·(D_o² − D_i²)/4·L·ρ; tubes N·π·(d_o² − d_i²)/4·l·ρ_t; tube-side volume "
    "N·π·d_i²/4·l; shell-side volume π·D_i²/4·L less the outside volume of the tubes. Heads, channels, "
    "tubesheets, baffles, nozzles, flanges and supports are not computed: they are entered as one "
    "allowance, since their mass depends on the TEMA type and the design pressure.",
)


def _formula(v, ctx):
    d_o, t, length = v["shell_outside_diameter"] / 1e3, v["shell_thickness"] / 1e3, v["shell_length"]
    d_i = d_o - 2.0 * t
    if d_i <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the shell wall is thicker than its radius.", hint="Thickness is one wall."
        )
    tube_o, wall, count, tube_l = (
        v["tube_outside_diameter"] / 1e3,
        v["tube_wall_thickness"] / 1e3,
        v["tube_count"],
        v["tube_length"],
    )
    tube_i = tube_o - 2.0 * wall
    if tube_i <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the tube wall is thicker than its radius.", hint="Thickness is one wall."
        )
    bundle_area = count * math.pi / 4.0 * tube_o**2
    shell_area = math.pi / 4.0 * d_i**2
    if bundle_area >= 0.907 * shell_area:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {count:g} tubes of {tube_o * 1e3:g} mm do not fit in a shell of {d_i * 1e3:.4g} mm bore.",
            hint="Check the tube count (mechanical/V-8112); count each leg of a U-tube.",
        )
    shell = math.pi / 4.0 * (d_o**2 - d_i**2) * length * v["shell_density"]
    tubes = count * math.pi / 4.0 * (tube_o**2 - tube_i**2) * tube_l * v["tube_density"]
    other = v["other_parts_mass"]
    tube_volume = count * math.pi / 4.0 * tube_i**2 * tube_l
    shell_volume = shell_area * length - bundle_area * min(tube_l, length)
    empty = shell + tubes + other
    water = v["fill_density"]
    out = {
        "empty_mass": empty,
        "shell_mass": shell,
        "tube_mass": tubes,
        "tube_side_volume": tube_volume,
        "shell_side_volume": shell_volume,
        "flooded_mass": empty + (tube_volume + shell_volume) * water,
        "heat_transfer_area": count * math.pi * tube_o * tube_l,
    }
    if other == 0.0:
        ctx.warn(
            "other_parts_not_included",
            "No allowance was given for heads, channels, tubesheets, baffles, nozzles, flanges and supports; "
            "together they often weigh as much as the shell cylinder.",
        )
    return out


def _positive(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Shell-and-tube exchanger mass estimate",
        version="1.0.0",
        summary=(
            "Mass of the shell cylinder and of the tube bundle of a shell-and-tube heat exchanger, the "
            "volumes of the tube side and the shell side, and the empty and water-filled mass with an "
            "allowance for the other parts."
        ),
        keywords=(
            "heat exchanger weight",
            "exchanger mass",
            "bundle weight",
            "tube bundle mass",
            "flooded weight",
            "shell side volume",
            "tube side volume",
            "换热器质量",
            "换热器重量估算",
            "管束质量",
            "充水质量",
            "壳程容积",
            "管程容积",
        ),
        inputs=(
            _positive("shell_outside_diameter", "Outside diameter of the shell.", "mm", "D_o"),
            _positive("shell_thickness", "Shell thickness.", "mm", "t"),
            _positive("shell_length", "Length of the shell cylinder.", "m", "L"),
            _positive("tube_outside_diameter", "Outside diameter of the tubes.", "mm", "d_o"),
            _positive("tube_wall_thickness", "Tube wall thickness.", "mm", "t_t"),
            Param(
                "tube_count",
                "Number of tubes; count each leg of a U-tube.",
                unit="1",
                symbol="N",
                whole=True,
                hard_min=1.0,
            ),
            _positive("tube_length", "Length of one tube (one leg of a U-tube).", "m", "l"),
            _positive(
                "shell_density",
                "Density of the shell material: steel about 7850, austenitic stainless about 7900 to 8000 "
                "kg/m³. No default.",
                "kg/m**3",
                "ρ_s",
            ),
            _positive(
                "tube_density",
                "Density of the tube material: steel 7850, stainless about 7950, copper alloys 8400 to 8900, "
                "titanium 4510 kg/m³. No default.",
                "kg/m**3",
                "ρ_t",
            ),
            Param(
                "other_parts_mass",
                "Allowance for heads, channels, tubesheets, baffles, nozzles, flanges and supports. No "
                "default; give 0 to leave them out.",
                unit="kg",
                symbol="m_x",
                hard_min=0.0,
            ),
            _positive(
                "fill_density",
                "Density of the liquid filling both sides.",
                "kg/m**3",
                "ρ_w",
                default=1000.0,
                default_reason="water, for the hydrostatic test",
            ),
        ),
        outputs=(
            Output("empty_mass", "Shell, tubes and the allowance for other parts.", "kg", "m_e"),
            Output("flooded_mass", "Empty mass plus both sides full of liquid.", "kg", "m_f"),
            Output("shell_mass", "Mass of the shell cylinder.", "kg", "m_s"),
            Output("tube_mass", "Mass of the tubes.", "kg", "m_t"),
            Output("tube_side_volume", "Volume inside the tubes.", "m**3", "V_t"),
            Output("shell_side_volume", "Volume of the shell around the tubes.", "m**3", "V_s"),
            Output("heat_transfer_area", "Outside surface of the tubes.", "m**2", "A", intermediate=True),
        ),
        formulas=(
            "m_s = π·(D_o² − D_i²)/4·L·ρ_s;  m_t = N·π·(d_o² − d_i²)/4·l·ρ_t",
            "V_t = N·π·d_i²/4·l;  V_s = π·D_i²/4·L − N·π·d_o²/4·l",
            "m_e = m_s + m_t + m_x;  m_f = m_e + (V_t + V_s)·ρ_w",
        ),
        assumptions=(
            "Straight cylinder and straight tubes; volumes of channels and heads are not included.",
            "Baffles and tubesheets displace no liquid in the volume estimate.",
        ),
        limitations=(
            "An estimate for layout, lifting and foundation loads before detailed drawings exist; the "
            "fabricator's weights govern.",
            "The other parts are an input, not a calculation.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/V-8112", "mechanical/V-1015", "mechanical/V-6502"),
        formula=_formula,
    )
)
