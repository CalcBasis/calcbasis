<div align="center">

<a href="https://calcbasis.com">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="site/public/brand/calcbasis-wordmark-on-ink.svg">
    <img src="site/public/brand/calcbasis-wordmark.svg" alt="CalcBasis" width="320">
  </picture>
</a>

### Engineering calculations an AI agent can show its work for.

An open-core calculation engine and [MCP](https://modelcontextprotocol.io) server for mechanical and structural
engineering. Every result carries units, a validity check, the formulas, the cited method and a reproducible hash.

[![MCP Checkup](https://mcpcheckup.com/badge/calcbasis/mcp.svg)](https://mcpcheckup.com/check/calcbasis/mcp)
[![Glama](https://glama.ai/mcp/servers/CalcBasis/calcbasis/badge)](https://glama.ai/mcp/servers/CalcBasis/calcbasis)
[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/calcbasis/calcbasis)
[![License: AGPL v3](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)
[![Public beta](https://img.shields.io/badge/hosted%20MCP-free%20public%20beta-2ea44f.svg)](docs/quickstart.md)

**[Website](https://calcbasis.com)** ·
**[Connect your agent](docs/quickstart.md)** ·
**[Browse calculations](https://calcbasis.com/calculations/)** ·
**[Catalog](CATALOG.md)** ·
**[Worked examples](docs/examples.md)** ·
**[Changelog](CHANGELOG.md)** ·
**[Errata](ERRATA.md)**

</div>

---

```text
https://mcp.calcbasis.com/mcp        free public beta · no sign-in · Streamable HTTP
```

```bash
claude mcp add --transport http calcbasis https://mcp.calcbasis.com/mcp
```

> [!IMPORTANT]
> Results are for reference only and must be reviewed by a qualified engineer. CalcBasis provides no
> engineering certification or sign-off. Formulas, sources and verification cases are public so that anyone
> can check them.

> [!TIP]
> **Try to break it.** Run a calculation you already know the answer to. If the result does not match, or the
> calculation you need is missing, [open an issue](https://github.com/CalcBasis/calcbasis/issues/new/choose).
> You do not have to be sure, and two fields are enough.

## Contents

- [Why CalcBasis](#why-calcbasis)
- [At a glance](#at-a-glance)
- [What it covers](#what-it-covers)
- [What a result looks like](#what-a-result-looks-like)
- [Connect an AI agent](#connect-an-ai-agent)
- [Run it locally](#run-it-locally)
- [How it is built](#how-it-is-built)
- [How results are kept honest](#how-results-are-kept-honest)
- [Tell us what is wrong or missing](#tell-us-what-is-wrong-or-missing)
- [Repository layout](#repository-layout)
- [Contributing](#contributing)
- [Open core and license](#open-core-and-license)

## Why CalcBasis

Language models are good at choosing *which* engineering check to do and poor at doing the arithmetic
reliably: they mix units, use a formula outside the range it was derived for, drop a factor, or quote a code
clause from memory. CalcBasis gives the agent a checked method to call instead of a formula to guess.

Every calculation

| | Rule | What it means in practice |
| --- | --- | --- |
| 📏 | **Units are enforced** | A dimensioned input without a unit is refused with a hint, never guessed. Any compatible unit is accepted and converted. |
| 🚧 | **Applicability is checked** | Each method declares where it holds. Inputs outside a hard limit are refused; inputs outside a soft limit return a warning next to the number. |
| 📚 | **The method is cited** | Each result lists its sources: the standard and clause, or the publication. Standards are cited, never copied. |
| ✅ | **It is verified** | Each calculation ships with reproducible verification cases (published examples, hand calculations, cross-checks, boundary and reject cases) that run in CI. |
| 🔁 | **It is reproducible** | Results carry the calculation version, every default that was used and why, the intermediate values and a `result_hash`. |
| 📝 | **Changes are public** | A calculation cannot change without a new version. Every change and every confirmed error is logged with the reason and the effect on results. |

## At a glance

Numbers from the catalog on 2026-12-28. New groups are added as they pass their verification cases, so the
[catalog](CATALOG.md) is always the current count.

| | |
| --- | --- |
| **Calculations** | **6,650** in total: 5,861 open source, 789 closed source in the hosted service |
| **Verification cases** | **40,334**: 2,712 from published literature, 15,139 hand calculations, 3,444 cross-checks, 8,513 boundary and 10,526 reject cases |
| **Codes and methods** | AISC 360, EN 1993 (parts 1-1 to 1-11), EN 1994, GB 50017, GB 50018, GB 50429, GB/T 50010, IS 8147, JGJ 99, JGJ 102, JGJ 386, ASME B31.1 / B31.3, ASME VIII, GB/T 150, GB/T 151, API 520, API 650, ISO 4301 / 4302 / 4304 / 4305, TEMA, VDI 2230, ISO 898, IIW, BS 7608, DNV-RP-C203, NASA-STD-5020, ASCE 7, EN 1991-1-4, GB 50009, GB 50007, and the classic fluid, heat transfer and mechanics literature |
| **Languages** | Search works in English and Chinese; every calculation has an English and a Chinese name |
| **Errata** | 57 confirmed errors, all fixed and [logged in public](ERRATA.md) |

## What it covers

Twenty-two areas of mechanical, process-equipment, fluid power and structural engineering. Each group links to its pages on
[calcbasis.com](https://calcbasis.com/calculations/), where every calculation shows its inputs, formulas,
limits, sources and a worked case.

<details open>
<summary><b>🔩 Threaded fasteners and welds</b> · 90 open, 35 hosted</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Threads and bolted joints](https://calcbasis.com/calculations/mechanical/bolted-joints/) | 56 | 17 |
| [Welded joints](https://calcbasis.com/calculations/mechanical/welds/) | 34 | 18 |

Thread geometry (ISO metric, ISO fine, UNC/UNF) and tolerances, torque–preload (nut factor and the
three-term form), preload scatter, turn-of-nut and elongation methods, property classes and nut proof loads,
thread stripping, bolt shear, bearing and tension to EN 1993-1-8, AISC 360 and GB 50017, slip-critical joints,
bolt groups (elastic and instantaneous centre), clevis pins and lugs. Fillet, butt, plug, slot, flare and
partial-penetration welds, weld groups, carbon equivalent and preheat, heat input and t8/5, weld metal volume
and cost, S-N data (IIW, BS 7608, DNV-RP-C203, GB 50017).

Hosted: VDI 2230 joint stiffness and the complete preloaded-joint check, separation and slip, embedding and
thermal preload change, bolt fatigue, prying action and T-stubs, eccentric joints, gasketed flange bolt loads
and flange stresses (ASME VIII-1 Appendix 2), base plates, weld fatigue by nominal, hot-spot, notch-stress and
detail-category methods, variable-amplitude damage, crack growth and the failure assessment diagram.

</details>

<details>
<summary><b>🛢️ Piping</b> · 209 open, 11 hosted</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Pipe data and fluid properties](https://calcbasis.com/calculations/mechanical/pipe-data/) | 24 | – |
| [Liquid flow and pressure drop](https://calcbasis.com/calculations/mechanical/liquid-flow/) | 44 | 1 |
| [Gas and steam flow](https://calcbasis.com/calculations/mechanical/gas-steam-flow/) | 27 | 1 |
| [Pressure design and testing](https://calcbasis.com/calculations/mechanical/pressure-design/) | 35 | 2 |
| [Surge and water hammer](https://calcbasis.com/calculations/mechanical/surge/) | 7 | 2 |
| [Thermal expansion, flexibility and pipe stress](https://calcbasis.com/calculations/mechanical/pipe-stress/) | 21 | 1 |
| [Pipe supports and spans](https://calcbasis.com/calculations/mechanical/pipe-supports/) | 17 | 3 |
| [Pipe insulation and heat loss](https://calcbasis.com/calculations/mechanical/insulation/) | 15 | – |
| [Pressure relief](https://calcbasis.com/calculations/mechanical/pressure-relief/) | 19 | 1 |

Pipe dimensions and properties, friction factors (Colebrook, Churchill, Swamee–Jain), Darcy–Weisbach pressure
drop with fittings (K, 2-K, 3-K methods), compressible flow and choking, orifices and nozzles, wall thickness
to ASME B31.3 and B31.1, branch reinforcement, hydrostatic and pneumatic test pressures, Joukowsky and Allievi
surge, B31.3 sustained and displacement stress, support spans, heat loss and insulation thickness, API 520
relief valve sizing and fire-case relief loads.

Hosted: pipe network analysis for looped systems, water hammer by the method of characteristics, surge tanks,
beam-element flexibility analysis, Beggs–Brill two-phase flow, two-phase relief (omega method), RSTRENG
corroded pipe, branch reinforcement by pressure area, buried pipeline upheaval buckling and HDD pulling force.

</details>

<details>
<summary><b>⚗️ Pressure vessels and heat exchangers</b> · 210 open, 36 hosted</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Vessel design data, geometry and testing](https://calcbasis.com/calculations/mechanical/vessel-basics/) | 40 | 2 |
| [Pressure vessel shells and heads](https://calcbasis.com/calculations/mechanical/vessel-shells/) | 33 | 8 |
| [Flat heads, covers and plates](https://calcbasis.com/calculations/mechanical/vessel-flat-covers/) | 6 | 1 |
| [External pressure and stiffening rings](https://calcbasis.com/calculations/mechanical/vessel-external-pressure/) | 12 | 2 |
| [Openings and nozzles](https://calcbasis.com/calculations/mechanical/vessel-openings/) | 6 | 2 |
| [Vessel flanges](https://calcbasis.com/calculations/mechanical/vessel-flanges/) | – | 5 |
| [Vessel supports, wind and seismic loads](https://calcbasis.com/calculations/mechanical/vessel-supports/) | 23 | 4 |
| [Stress analysis of vessels](https://calcbasis.com/calculations/mechanical/vessel-stress/) | 11 | 1 |
| [Heat exchanger thermal basics](https://calcbasis.com/calculations/mechanical/exchanger-thermal/) | 57 | – |
| [Heat exchanger mechanical design](https://calcbasis.com/calculations/mechanical/exchanger-mechanical/) | 22 | 11 |

Shells, formed heads and cones under internal and external pressure by ASME VIII-1 and GB/T 150, flat covers,
nozzle necks, saddle and skirt supports, natural period, wind and seismic loads on columns, equivalent
stresses for design by analysis, LMTD and effectiveness–NTU, film coefficients and overall heat transfer,
tube counts, tube vibration and shell–tube forces.

Hosted: the checks of GB/T 150 and GB/T 151 that rest on their full data tables, such as allowable stresses,
external pressure charts, tubesheets (U-tube, floating head, fixed), floating head covers, vessel flanges,
non-circular vessels, high-pressure closures and neighbouring openings; plus anchor bolts on a base ring,
vortex-induced vibration of stacks, seismic sloshing and lifting lugs.

</details>

<details>
<summary><b>🏭 Storage tanks</b> · 97 open, 15 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Tank capacity, volume and mass](https://calcbasis.com/calculations/mechanical/tank-geometry/) | 6 | – |
| [Tank shells](https://calcbasis.com/calculations/mechanical/tank-shells/) | 18 | 6 |
| [Tank bottoms](https://calcbasis.com/calculations/mechanical/tank-bottoms/) | 4 | – |
| [Tank foundations](https://calcbasis.com/calculations/mechanical/tank-foundations/) | 4 | – |
| [Tank roofs](https://calcbasis.com/calculations/mechanical/tank-roofs/) | 11 | 2 |
| [Floating roofs](https://calcbasis.com/calculations/mechanical/tank-floating-roofs/) | 8 | – |
| [Wind and anchorage of tanks](https://calcbasis.com/calculations/mechanical/tank-wind/) | 8 | – |
| [Tanks under vacuum and flood](https://calcbasis.com/calculations/mechanical/tank-vacuum/) | 4 | 2 |
| [Tanks in earthquakes](https://calcbasis.com/calculations/mechanical/tank-seismic/) | 12 | 1 |
| [Inspection and repair of tanks](https://calcbasis.com/calculations/mechanical/tank-inspection/) | 10 | 2 |
| [Heat and evaporation of tanks](https://calcbasis.com/calculations/mechanical/tank-heat/) | 5 | – |
| [Dikes and tank spacing](https://calcbasis.com/calculations/mechanical/tank-yards/) | 2 | – |
| [Small and buried tanks](https://calcbasis.com/calculations/mechanical/tank-shop-built/) | 3 | – |
| [Silos and bins](https://calcbasis.com/calculations/mechanical/silos/) | 2 | 2 |

Capacity, working volume, diameter and height, volume of cone and dome roofs and bottoms, mass of steel and liquid and
the pressure on the ground, allowable stresses for product and water test, shell course thickness by the 1-foot method,
smallest plates, the highest liquid level of a given shell, hoop stress and radial growth, bottom and annular plates,
self-supporting cone, dome and umbrella roofs, top and intermediate wind girders, wind overturning and sliding, anchor
bolts for eight load cases, and earthquakes: design accelerations, sloshing period, base shear and overturning moment,
hoop stress, anchorage ratio, shell buckling, anchors, wave height and freeboard, sliding and pipe movements, small internal
pressures with compression ring and frangible roof, vacuum and flood, hot tanks and the water test, to API 650 (11th
edition with Addendum 3). Openings in the shell, rafters, shop-built tanks, and floating roofs: buoyancy with rain and
flooded compartments, drains, legs and vents. For tanks in service: smallest shell, bottom and annular plates,
corroded areas and pits, safe liquid level, corrosion rate and inspection intervals, brittle fracture, water test
after repairs, hot taps and shape tolerances, to API 653 (3rd edition with Addendum 1). Alarm and fill levels to
API RP 2350, stainless steel shells, heat treatment and movement of openings, filling and settlement in the water test,
rafters, girders and columns of supported roofs, the Housner model, and allowable compression to API 620. Volume at a gauged level, shell plate
layout, roof loads and their combinations, wind girders as walkways, ringwall foundations with ground pressure, level
tolerances and uplift, and silo wall pressure by Janssen (IS 9178). Bottom plate layout, rolling
ladders, anchor straps, storage spheres, dike volume and tank spacing (29 CFR 1910.106), small tanks to UL 142, and buried
tanks against floating. Cheapest diameter and height, cycle life of hot tank bottoms (API 650, Appendix M),
automatic bleeder vents, the boil-off of cold tanks, and hopper pressures (EN 1991-4). Evaporation losses of fixed and
floating roof tanks, true vapour pressure and tank temperatures to AP-42 (June 2026).

</details>

<details>
<summary><b>🪝 Cranes</b> · 198 open, 33 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Crane duty and loads](https://calcbasis.com/calculations/mechanical/crane-loads/) | 29 | – |
| [Crane strength and buckling](https://calcbasis.com/calculations/mechanical/crane-members/) | 22 | 1 |
| [Crane girders and wheel loads](https://calcbasis.com/calculations/mechanical/crane-girders/) | 44 | 12 |
| [Booms, jibs and ropes of cranes](https://calcbasis.com/calculations/mechanical/crane-booms/) | 41 | 9 |
| [Tower crane masts and ties](https://calcbasis.com/calculations/mechanical/crane-towers/) | 26 | 4 |
| [Crane stability and supports](https://calcbasis.com/calculations/mechanical/crane-stability/) | 36 | 7 |

Group of a crane from its loads and lifts (ISO 4301-1), side forces from skewing, buffers and end stops, wind in service on
the crane, its hook load, girders, frames and lattice towers with shielding (ISO 4302), wheel loads of bridge cranes,
proportions, deflection and camber of box girders (IS 807), outrigger loads and pads, stability of fixed cranes (ISO 4304)
and mobile cranes (ISO 4305), and rail clamps against the wind.
Inertia and slewing forces, allowable stresses, welds, fatigue, plate buckling, single, built-up and tapered struts, box
girder stresses, wheel load below the rail, rail diaphragms, wheel base and end carriages (IS 807).
Equalizer beams, gantry frames and overhangs, lattice and telescopic booms, luffing cylinders, A-frames, wall jibs, cable
cranes, tower crane masts, ties and tie rods, crawler ground pressure and lifts with two cranes, from statics.
Trolley wheel loads, boom reach and clearance, sway of a tower crane mast, jibs on one tie, chords of triangular jibs,
counterweights, ties with four rods and guyed derricks, from statics.
Natural frequency of crane girders, corner loads of gantry cranes, sections of telescopic booms, pillar jib cranes, jibs on
two ties, chords under trolley wheels, climbing, gin poles and shear legs, ballast and slewing ring loads, from statics.
Friction grip bolts (IS 807 annex A), largest girder moments, box girders with an offset rail, sideways buckling of booms on
ropes, stresses and stepped column buckling of telescopic booms, tower crane foot loads and load curves, crawler mats and
corner loads of portal slewing cranes, from statics.
Equivalent stress range from the load history, section properties of box girders and lattice booms, booms in the luffing
plane, anchor bolts of jib crane columns, tipping about every edge and rated load from tipping load, from statics, and
walkways with hand rails (IS 807).
Swing of the hook load, two cranes that collide, corner loads on uneven rails, folding booms, stiff-leg derricks, storm
tie-downs, tower cranes that turn with the wind, and girders strengthened with plates, from statics and dynamics.
Lifting a load off the ground, temperature forces in frames, combined stress, trolleys beside the girder, level-luffing
jibs, jib cranes on walls and below ceilings, legs of quay cranes and towers of cable cranes, from statics and dynamics.
Deflection of gantries with their legs, raising a boom, forces in double-lever jibs, tower cranes on cross bases and
inside buildings, bridge launching girders, stacker crane masts and rails on the ground, from statics.
Slewing inertia, decay of girder vibration, turning a jib by hand, luffing tower crane jibs, outrigger beams, driving with
a load, slewing columns and roller turntables, from statics and dynamics.
Side movement of gantries, articulated jibs, flat-top jibs, tower heads, two ship derricks on one hook, floating cranes,
storm anchor pins and hook blocks, from statics.
Lower cross beams of gantries, stays of quay cranes, spring rail clamps, wheel slip, wheel loads per metre of quay, drum
supports, container spreaders and strain gauge readings, from statics and elasticity.
Bridge frames that run skew, diaphragms of box girders, hangers of underslung runways, foot sections of lattice booms,
boom counterweights, jib rollers, bridge girder erecting machines and support loads from load cases, from statics.
Load cases and stability checks of IS 807, inertia of a luffing boom, stepped girder ends, clearance between load and boom,
test loads (ISO 4310), used life of a hoist (ISO 12482-1) and corroded box girders.
Earthquake forces (IS 807), wind on a whole crane from any direction (ISO 4302), bolted web splices, leg flanges, gantry braking,
cast-in legs of tower cranes and beams with magnets.
Loads, wind, permissible stresses and stability by the Japanese crane standard, hoisting factors, heel and trim and pedestals
of ship cranes (Bureau Veritas NR526), and the tipping angle of mobile cranes (EN 13000).
Hoisting, release and rail step factors (ISO 8686-1), collision of a rigid mast, turning a ship block with two trolleys,
jib stresses of harbor cranes, tower cranes during erection (EN 14439), and mobile cranes on a slope with their tipping curve.
Side forces of each wheel in skewing, gusts over the height (EN 13000), strength and buckling of ship cranes (BV NR526),
semi-gantry frames, overall buckling of lattice masts, rail skates, and strain gauge tests of booms (SAE J1063).
Factors for drives, load tests and buffers (ISO 8686-1), the joint of girder and end carriage, mast chords between nodes,
tie rods of tower cranes and their anchors at the building.
Loads that fall into a slack rope, girder camber from cutting to full load, level luffing with a guide pulley,
track frames of crawler cranes, trolleys on the four girders of ladle cranes and guyed lifting towers.
Torsion from a walkway beside the girder, gantry cranes on tyres, boom sag, tower cranes on rails, beams below climbing
cranes, festoon cables, and air pressure and water in closed box girders.
Boom stops when the load is lost, storm ties that share the uplift unevenly, light rails on hangers, legs of hydraulic
gantries, and heat straightening of girders that sag.
Light gantries that are pushed by hand, and masts and wall ties of construction hoists.
In the hosted service: lattice booms, tower crane masts, elastic wall ties and telescopic booms with the forces on the bent
shape, outriggers on a soft frame, guyed masts, track ropes, jibs on booms, trolley frames, and bridge cranes, gantry legs
and Vierendeel girders as frames and grids. Box girders of bridge cranes in full: strength, web panels, lightest section, fatigue
life and a report with all checks. Four-truss bridges, quay crane girders, boom strength, climbing cages, mobile crane chassis,
and uprating of old cranes. Distortion of box girders, superlift masts, turntables, portals of harbour and quay cranes,
unloader girders and the raceway of slewing rings.

</details>

<details>
<summary><b>🏗️ Structural steel</b> · 727 open, 109 hosted</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Steel materials and section properties](https://calcbasis.com/calculations/mechanical/steel-sections/) | 41 | 27 |
| [Steel members in tension and compression](https://calcbasis.com/calculations/mechanical/steel-columns/) | 57 | 2 |
| [Steel beams: bending and lateral-torsional buckling](https://calcbasis.com/calculations/mechanical/steel-beams/) | 101 | 10 |
| [Steel members under combined forces](https://calcbasis.com/calculations/mechanical/steel-combined/) | 32 | 6 |
| [Steel frames: second-order effects, imperfections and bracing](https://calcbasis.com/calculations/mechanical/steel-stability/) | 35 | 1 |
| [Steel plate buckling and plate girders](https://calcbasis.com/calculations/mechanical/steel-plates/) | 64 | 7 |
| [Steel joints and connection details](https://calcbasis.com/calculations/mechanical/steel-joints/) | 81 | 15 |
| [Steel trusses, frames and lifting](https://calcbasis.com/calculations/mechanical/steel-systems/) | 133 | 21 |
| [Steel-concrete composite beams](https://calcbasis.com/calculations/mechanical/steel-composite/) | 43 | 5 |
| [Cold-formed steel sections](https://calcbasis.com/calculations/mechanical/steel-cold-formed/) | 103 | 10 |
| [Stainless steel members](https://calcbasis.com/calculations/mechanical/steel-stainless/) | 23 | 2 |
| [Steel in fire](https://calcbasis.com/calculations/mechanical/steel-fire/) | 14 | 3 |

Section classification, columns, beams and beam-columns side by side in AISC 360, EN 1993-1-1 and GB 50017;
direct analysis and second-order amplifiers, bracing stiffness, plate buckling and plate girders (EN 1993-1-5),
panel zones and gusset plates, composite beams (EN 1994), cold-formed members (EN 1993-1-3, GB 50018),
crane runway beams (EN 1993-6), stainless steel (EN 1993-1-4) and fire design (EN 1993-1-2).

</details>

<details>
<summary><b>🪟 Aluminium structures</b> · 305 open, 48 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Aluminium: strength, limits and heat-affected zones](https://calcbasis.com/calculations/mechanical/aluminium-basis/) | 36 | 13 |
| [Aluminium: local buckling of plates](https://calcbasis.com/calculations/mechanical/aluminium-plates/) | 22 | 1 |
| [Aluminium: tension and compression members](https://calcbasis.com/calculations/mechanical/aluminium-members/) | 38 | 1 |
| [Aluminium: beams](https://calcbasis.com/calculations/mechanical/aluminium-beams/) | 41 | 6 |
| [Aluminium: beam-columns and frames](https://calcbasis.com/calculations/mechanical/aluminium-combined/) | 20 | 4 |
| [Aluminium: plate girders and flat panels](https://calcbasis.com/calculations/mechanical/aluminium-girders/) | 20 | 1 |
| [Aluminium: bolts, rivets and welds](https://calcbasis.com/calculations/mechanical/aluminium-joints/) | 43 | 4 |
| [Aluminium: fatigue](https://calcbasis.com/calculations/mechanical/aluminium-fatigue/) | 22 | 3 |
| [Aluminium: fire](https://calcbasis.com/calculations/mechanical/aluminium-fire/) | 11 | 6 |
| [Aluminium: roof and wall panels](https://calcbasis.com/calculations/mechanical/aluminium-panels/) | 19 | 1 |
| [Aluminium: shells and tanks](https://calcbasis.com/calculations/mechanical/aluminium-shells/) | 8 | 2 |
| [Aluminium: curtain walls and railings](https://calcbasis.com/calculations/mechanical/aluminium-facades/) | 9 | 4 |
| [Aluminium: formwork and temporary structures](https://calcbasis.com/calculations/mechanical/aluminium-formwork/) | 6 | – |
| [Aluminium: bridges, decks and walkways](https://calcbasis.com/calculations/mechanical/aluminium-decks/) | 10 | 2 |

Design strengths, deflection and slenderness limits, strength and width of the heat-affected zone, width-to-thickness
limits, effective thickness of slender and of welded plates, tension members, columns with one or two axes of symmetry,
bending and shear strength, elastic critical moment and lateral buckling, bolts and rivets, punching under bolt heads, butt
and fillet welds and the metal beside them, plates with ribs, section properties after welding, buckling lengths in trusses,
frames and domes, second-order effects, beam-columns, high-strength bolts, hole spacing, anodic coatings, and roof panels
with their clips, to GB 50429-2007. To Eurocode 9 (EN 1999-1-1:2007): section classes, heat-affected zones, tension, buckling,
bending, shear, torsion, beam-columns, plate girders, flat and ribbed panels, sheeting, shells, curtain walls, bolts, pins and welds; fatigue (EN 1999-1-3), fire (EN 1999-1-2), and screws and rivets in
sheeting (EN 1999-1-4). To the Indian code IS 8147:1976: permissible stresses for ties, struts, beams, thin plates, bolts, rivets and
welds, fatigue, and acceptance tests. To JGJ 102 and JGJ 386: curtain wall profiles, joints and brackets, and aluminium formwork
with its walers, ties and overall stability. Execution classes and corrosion protection at
contacts with other metals. To the US specification of 1967, for existing structures: allowable stresses for
members, beams, webs, rivets and welds. Standing seam roofs follow the US rules of 1971. Both are marked as old editions. Also flat sheet at large deflection, multi-cell
extrusions, profiles with thermal breaks, aluminium fixed to steel, lattice domes and stage trusses.

</details>

<details>
<summary><b>🧱 Concrete foundations</b> · 440 open, 39 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Soil properties and field tests](https://calcbasis.com/calculations/mechanical/foundation-soil/) | 17 | – |
| [Soil pressure and bearing capacity](https://calcbasis.com/calculations/mechanical/foundation-bearing/) | 32 | 3 |
| [Stress in the ground](https://calcbasis.com/calculations/mechanical/foundation-stress/) | 10 | – |
| [Sliding, uplift and floating](https://calcbasis.com/calculations/mechanical/foundation-stability/) | 14 | 1 |
| [Earthquakes and liquefaction](https://calcbasis.com/calculations/mechanical/foundation-seismic/) | 12 | – |
| [Settlement and consolidation](https://calcbasis.com/calculations/mechanical/foundation-settlement/) | 36 | 3 |
| [Concrete and reinforcement](https://calcbasis.com/calculations/mechanical/foundation-concrete/) | 20 | – |
| [Spread footings](https://calcbasis.com/calculations/mechanical/foundation-footings/) | 64 | 8 |
| [Rafts and elastic ground](https://calcbasis.com/calculations/mechanical/foundation-rafts/) | 22 | 3 |
| [Basement walls, uplift slabs and tanks](https://calcbasis.com/calculations/mechanical/foundation-basements/) | 9 | 2 |
| [Pile foundations](https://calcbasis.com/calculations/mechanical/foundation-piles/) | 64 | 4 |
| [Laterally loaded piles](https://calcbasis.com/calculations/mechanical/foundation-lateral-piles/) | 10 | 3 |
| [Strength of piles](https://calcbasis.com/calculations/mechanical/foundation-pile-bodies/) | 15 | – |
| [Pile caps and anchors](https://calcbasis.com/calculations/mechanical/foundation-pile-caps/) | 25 | 3 |
| [Machine foundations](https://calcbasis.com/calculations/mechanical/foundation-machines/) | 46 | 3 |
| [Treated ground](https://calcbasis.com/calculations/mechanical/foundation-ground-treatment/) | 16 | – |
| [Mass concrete and site work](https://calcbasis.com/calculations/mechanical/foundation-mass-concrete/) | 10 | 1 |
| [Anchors and grout in concrete](https://calcbasis.com/calculations/mechanical/foundation-anchor-bolts/) | 8 | – |
| [Foundations of equipment and tower cranes](https://calcbasis.com/calculations/mechanical/foundation-equipment/) | 4 | 3 |
| [Retaining walls](https://calcbasis.com/calculations/mechanical/foundation-retaining-walls/) | 6 | 2 |

Soil properties and the correction of blow counts, soil pressure below rectangular, strip, round, ring-shaped and eight-sided footings with one edge lifting off, bearing capacity corrected for width and depth,
from the shear strength and on rock, after Terzaghi, Meyerhof and Brinch Hansen and to IS 6403, weak layers below the footing, stress in the ground, settlement by layers,
with neighbours, on sand and on clay, consolidation over time, tilt and its limits for towers, safety against sliding,
overturning, uplift and floating, the check in an earthquake and a first check for liquefaction, the least depth and the frost depth, the strength of concrete and bars with bending, shear, local pressure, anchorage and laps to GB/T 50010, Eurocode 2, ACI 318-95, IS 456 and the Hong Kong code, the height of footings without reinforcement, and
punching, shear, bending moments, bars and detailing of reinforced footings below walls and columns, round and ring-shaped slabs below chimneys, the modulus of subgrade reaction, beams on elastic ground, the stiffness and layout of rafts, punching, shear, moments and bars of rafts, basement walls with their pressure, steel and cracks, slabs against ground water, empty tanks that may float, and piles with their loads, number, spacing, axial capacity, group effect, downdrag, uplift, settlement, lateral load, the strength, steel and lifting of the pile itself, pile caps, anchors that hold a foundation down, foundations of machines that shake, treated ground, mass concrete, anchors in concrete, bases of equipment and tower cranes, and retaining walls, to GB 50007-2011 and
GB 55003-2021.

</details>

<details>
<summary><b>🏢 Concrete structures</b> · 450 open, 38 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Strength, creep and shrinkage of concrete](https://calcbasis.com/calculations/mechanical/concrete-material/) | 12 | 1 |
| [Prestressed concrete](https://calcbasis.com/calculations/mechanical/concrete-prestress/) | 49 | 1 |
| [Tall concrete buildings](https://calcbasis.com/calculations/mechanical/concrete-tall/) | 16 | 2 |
| [Precast and topped concrete](https://calcbasis.com/calculations/mechanical/concrete-precast/) | 21 | – |
| [Concrete mix, durability and strength tests](https://calcbasis.com/calculations/mechanical/concrete-mix/) | 11 | 3 |
| [Strengthening of concrete members](https://calcbasis.com/calculations/mechanical/concrete-strengthening/) | 21 | 1 |
| [Concrete tank walls](https://calcbasis.com/calculations/mechanical/concrete-tanks/) | 7 | 2 |
| [Concrete shells and silos](https://calcbasis.com/calculations/mechanical/concrete-shells/) | 16 | 1 |
| [Formwork and shoring](https://calcbasis.com/calculations/mechanical/concrete-formwork/) | 5 | – |
| [Concrete in a fire](https://calcbasis.com/calculations/mechanical/concrete-fire/) | 8 | 5 |
| [Analysis of concrete beams and frames](https://calcbasis.com/calculations/mechanical/concrete-analysis/) | 20 | 2 |
| [Concrete beams in bending](https://calcbasis.com/calculations/mechanical/concrete-bending/) | 21 | 5 |
| [Concrete beams in shear](https://calcbasis.com/calculations/mechanical/concrete-shear/) | 19 | – |
| [Concrete beams in torsion](https://calcbasis.com/calculations/mechanical/concrete-torsion/) | 10 | – |
| [Cracks and deflection of concrete beams](https://calcbasis.com/calculations/mechanical/concrete-cracks/) | 13 | – |
| [Concrete frames in earthquakes](https://calcbasis.com/calculations/mechanical/concrete-seismic/) | 26 | 4 |
| [Concrete slabs](https://calcbasis.com/calculations/mechanical/concrete-slabs/) | 37 | 5 |
| [Punching of concrete slabs](https://calcbasis.com/calculations/mechanical/concrete-punching/) | 14 | – |
| [Concrete columns](https://calcbasis.com/calculations/mechanical/concrete-columns/) | 41 | 3 |
| [Concrete walls and coupling beams](https://calcbasis.com/calculations/mechanical/concrete-walls/) | 50 | 2 |
| [Concrete joints, corbels and bars](https://calcbasis.com/calculations/mechanical/concrete-joints/) | 33 | 1 |

Reinforced concrete beams, slabs, columns and walls to GB/T 50010-2010 (2024 edition): the flange width of T-beams, bending of rectangular, T- and
I-sections, the limit depth of the compressed zone, number and gaps of the bars, side bars, shear and stirrups, hanger
steel, torsion alone and together with bending and shear, crack width, stiffness and long-term deflection. Moment
redistribution, deep beams, floor frequency, frame beams in earthquakes, slabs with their bars and yield lines, and
punching with openings, shear steel and moments. Columns with ties or spirals, second-order moments, force with
moment, tension members, shear, and the rules for frame columns in earthquakes.
Shear walls to JGJ 3-2010 with force, moment, shear, sliding and buckling, their ends and spread bars, coupling beams,
and the way frames and walls share a load.
Joints of frames in earthquakes with their ties and bars, corbels, seismic anchorage and laps, bar areas, and other bars
in place of planned ones.
Beams, columns, walls, joints, corbels, strut-and-tie models, creep, shrinkage, anchorage and interfaces also to the Eurocodes, and beams, slabs,
columns, walls and joints to the Indian standards.
Prestressed concrete to GB/T 50010: losses, elongation, tendon profiles, transfer length, secondary moments, stresses,
strength in bending and shear, anchors, cracks, deflection and a first estimate of the tendons.
Two-way slabs by elastic theory, grids of beams, stairs, balconies, and punching to Eurocode 2 with and without shear steel.
Checks of whole tall buildings to JGJ 3, topped beams and slabs, and precast members on the hook.
Mix design and cube tests, strengthening with concrete, steel plates and carbon fibre, tank walls, thin shells and silos, formwork and shoring, and members in a fire.

</details>

<details>
<summary><b>🌬️ Loads</b> · 282 open, 73 hosted</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Design basis, dead and live loads](https://calcbasis.com/calculations/mechanical/load-basis/) | 44 | 5 |
| [Accidental actions and construction loads](https://calcbasis.com/calculations/mechanical/load-accidental/) | 14 | 2 |
| [Structural dynamics and impact](https://calcbasis.com/calculations/mechanical/load-dynamics/) | 10 | 3 |
| [Petrochemical structure loads to GB 51006](https://calcbasis.com/calculations/mechanical/load-petro-gb/) | 10 | – |
| [Wind loads to ASCE 7](https://calcbasis.com/calculations/mechanical/wind-asce/) | 23 | 12 |
| [Wind actions to EN 1991-1-4](https://calcbasis.com/calculations/mechanical/wind-eurocode/) | 31 | 14 |
| [Wind loads to GB 50009](https://calcbasis.com/calculations/mechanical/wind-gb/) | 19 | 11 |
| [Snow and ice loads to ASCE 7-02](https://calcbasis.com/calculations/mechanical/snow-asce/) | 9 | 1 |
| [Snow loads to EN 1991-1-3](https://calcbasis.com/calculations/mechanical/snow-eurocode/) | 11 | – |
| [Snow and ice loads to GB 50009 and GB 50135](https://calcbasis.com/calculations/mechanical/snow-gb/) | 6 | – |
| [Earthquake loads to ASCE 7-02](https://calcbasis.com/calculations/mechanical/seismic-asce/) | 36 | 11 |
| [Seismic actions to EN 1998-1](https://calcbasis.com/calculations/mechanical/seismic-eurocode/) | 20 | 3 |
| [Seismic action to GB 50011 and GB 55002](https://calcbasis.com/calculations/mechanical/seismic-gb/) | 28 | 5 |
| [Loads to other national codes (Canada, India, Japan, Australia)](https://calcbasis.com/calculations/mechanical/load-india/) | 21 | 6 |

Return periods, dead, imposed, wind, snow, ice and earthquake loads in the American, European and Chinese codes,
with some Canadian, Indian, Japanese and Australian rules, and impact, accidental and construction loads.

</details>

<details>
<summary><b>⚙️ Machine elements</b> · 411 open, 159 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Fits, tolerances and dimension chains](https://calcbasis.com/calculations/mechanical/fits-tolerances/) | 10 | 14 |
| [Interference fits](https://calcbasis.com/calculations/mechanical/interference-fits/) | 12 | 1 |
| [Shafts and shaft-hub connections](https://calcbasis.com/calculations/mechanical/shafts/) | 36 | 25 |
| [Critical speeds and shaft vibration](https://calcbasis.com/calculations/mechanical/shaft-vibration/) | 10 | 1 |
| [Strength and fatigue of machine parts](https://calcbasis.com/calculations/mechanical/machine-fatigue/) | 30 | 12 |
| [Contact stress and lubrication](https://calcbasis.com/calculations/mechanical/contact-lubrication/) | 16 | – |
| [Rolling bearings](https://calcbasis.com/calculations/mechanical/rolling-bearings/) | 35 | 14 |
| [Linear guides](https://calcbasis.com/calculations/mechanical/linear-motion/) | 4 | 4 |
| [Plain bearings](https://calcbasis.com/calculations/mechanical/plain-bearings/) | 15 | 12 |
| [Cylindrical gears](https://calcbasis.com/calculations/mechanical/cylindrical-gears/) | 40 | 27 |
| [Gear measurement](https://calcbasis.com/calculations/mechanical/gear-measurement/) | 5 | – |
| [Gear trains and planetary gears](https://calcbasis.com/calculations/mechanical/gear-trains/) | 15 | 1 |
| [Bevel and worm gears](https://calcbasis.com/calculations/mechanical/bevel-worm-gears/) | 10 | 9 |
| [Belt drives](https://calcbasis.com/calculations/mechanical/belt-drives/) | 19 | 9 |
| [Chain drives](https://calcbasis.com/calculations/mechanical/chain-drives/) | 11 | 5 |
| [Springs](https://calcbasis.com/calculations/mechanical/springs/) | 41 | 12 |
| [Vibration isolation and buffers](https://calcbasis.com/calculations/mechanical/isolation-buffers/) | 6 | – |
| [Shaft couplings and universal joints](https://calcbasis.com/calculations/mechanical/couplings/) | 13 | 1 |
| [Wire ropes, drums and tackles](https://calcbasis.com/calculations/mechanical/ropes-hoists/) | 8 | 8 |
| [Adhesive joints](https://calcbasis.com/calculations/mechanical/bonded-joints/) | 4 | – |
| [Snap-fits and joints in plastic parts](https://calcbasis.com/calculations/mechanical/plastic-joints/) | 7 | – |
| [Seals and packings](https://calcbasis.com/calculations/mechanical/seals/) | 8 | 3 |
| [Clutches and brakes](https://calcbasis.com/calculations/mechanical/clutches-brakes/) | 22 | – |
| [Flywheels and drive selection](https://calcbasis.com/calculations/mechanical/drive-selection/) | 13 | – |
| [Cams](https://calcbasis.com/calculations/mechanical/cams/) | 11 | 1 |
| [Linkages, indexing and clamping](https://calcbasis.com/calculations/mechanical/linkages/) | 10 | – |

Clearance and interference of a fit, also at operating temperature, worst-case and statistical tolerance chains,
press and shrink fits, shafts in torsion and bending, their deflection, fatigue strength and critical speeds, parallel
keys, splines, taper joints and pins, shaft reactions, curved beams, impact, buckling, torsion of bars that are not round, strength theories,
mean stress and fatigue life, process capability and reliability, Hertz contact pressure, oil film thickness, the static and
dynamic load, life, reliability and selection of rolling bearings, linear guides, wire ropes and rope drums, adhesive joints, snap-fits, seals, the geometry, profile shift, contact ratio, forces and
measurement of spur and helical gears, planetary, bevel and worm gears with their ratios, forces and efficiency, and the
geometry, tensions and shaft loads of belt and chain drives, springs, couplings, clutches and brakes, flywheels and the
choice of drives, cams, linkages, vibration mounts, and plain and hydrostatic bearings with their oil film. Gear strength
and disc springs follow.

</details>

<details>
<summary><b>💧 Hydraulics and pneumatics</b> · 277 open, 18 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Fluid power basics](https://calcbasis.com/calculations/mechanical/fluid-power-basics/) | 19 | – |
| [Hydraulic pumps and motors](https://calcbasis.com/calculations/mechanical/hydraulic-pumps-motors/) | 38 | 2 |
| [Hydraulic cylinders](https://calcbasis.com/calculations/mechanical/hydraulic-cylinders/) | 39 | 5 |
| [Hydraulic valves, orifices and leakage](https://calcbasis.com/calculations/mechanical/hydraulic-valves-leakage/) | 46 | 4 |
| [Hydraulic filters](https://calcbasis.com/calculations/mechanical/hydraulic-filters/) | 10 | – |
| [Hydraulic lines and hoses](https://calcbasis.com/calculations/mechanical/hydraulic-lines/) | 14 | – |
| [Hydraulic accumulators](https://calcbasis.com/calculations/mechanical/hydraulic-accumulators/) | 17 | 1 |
| [Heating and cooling of hydraulic systems](https://calcbasis.com/calculations/mechanical/hydraulic-heat-balance/) | 8 | – |
| [Loads, pump flow and reservoir of hydraulic systems](https://calcbasis.com/calculations/mechanical/hydraulic-system-sizing/) | 16 | – |
| [Pressure build-up and dynamics of hydraulic drives](https://calcbasis.com/calculations/mechanical/hydraulic-dynamics/) | 17 | 5 |
| [Pneumatics](https://calcbasis.com/calculations/mechanical/pneumatics/) | 14 | 1 |
| [Compressed air supply and flow](https://calcbasis.com/calculations/mechanical/compressed-air/) | 29 | – |
| [Vacuum handling](https://calcbasis.com/calculations/mechanical/vacuum-handling/) | 10 | – |

Hydraulic power, size, true displacement from a test, flow, flow ripple, piston motion, noise, torque, friction losses
and efficiency of pumps and motors, the load on gears and bearings of gear pumps, the pv value of pistons and slippers,
case drain, side load on the shaft, progressing cavity pumps, vane pumps from their geometry, power limiters, pumps at
variable speed, motors in series and in parallel, high-low double pumps, hydrostatic and traction drives with their
torque and power range, charge pumps, loop flushing and pressure settings of closed loops, braking, hand pumps, starting
torque, winches and rotating loads, load force, pump pressure, bore, wall and barrel expansion, ports, force, speed,
friction and efficiency, cushioning, end stop impact, stick-slip, tilting, drift, side load and rod buckling of
cylinders, their volume and mass, heads held by bolted flanges, tie rods, threads, split rings or wire rings, stop
tubes, trunnions, the piston on its rod, scissor lifts, cylinders that move together, run ahead of the pump or work in a
closed circuit, plunger, double-rod, tandem and telescopic cylinders with their sleeves, and cylinders in series, the
regenerative circuit, pressure boosters, orifices, also with thick oil, short holes, throttles and their drift with the
oil temperature, spool, notch and poppet openings, flow forces, solenoids, direct and pilot-operated relief, reducing,
sequence, check, flow control, servo, three-way, cartridge, hose burst and counterbalance valves, flow dividers and
priority valves, signal and ramp of proportional valves, reseating of relief valves, size of directional valves,
manifold passages, losses at idle, frequency response of servo valves, cavitation, pressure drop curves, leakage,
friction and side force in gaps, single-rod cylinders on servo valves, line bore and pressure drop, also with cold oil
or quick couplings, pump inlet pressure, walls of steel tubes, tube clamps, narrow hose ends, hose length, its change
under pressure, swelling, pressure rating and whip, flushing of pipes, filters, their size, life and offline cleaning,
cleanliness codes, targets, NAS classes and the old scale of particle sizes, tank breathers, density, compressibility,
dissolved air, water content, specific heat and thermal conductivity of the oil, its viscosity over temperature and
pressure, viscosity grades and blends, force between two pistons, air bubbles under pressure, gas laws, accumulators for
energy, emergencies, pulsation, shocks and thermal expansion, with nitrogen as a real gas and its adiabatic exponent or
with gas bottles, weight and spring accumulators, the largest flow of an accumulator and the time to empty it, pressure
compensators under water, hydropneumatic springs, load and work cycles, circuit efficiency, supply systems and pressure
levels compared, press filling, reservoirs, their walls, air cushion, oil level and air release, pressure build-up and
decompression, surges, natural frequency, also on an elastic frame, speed droop, position control, its ramps and its
error under load and from the valve, the reliability of valves in safety functions, the B10 life from a life test, the
heat balance with air or water cooler, offline cooling loop and heater, pneumatic cylinders, their speed, start delay
and stiffness, also with an oil brake, rotary actuators, air motors, pneumatic muscles, grippers, valves, also from a
flow test, blow nozzles, pressure boosters, compressors, their power, yearly cost and heat recovery, altitude, free air,
leaks and leak tests, receivers and their filling time and temperature, ring mains, plastic tubes, pipe fittings,
filters, regulators and lubricators, flow coefficients of valves, signal tubes, dew point, condensate, aftercoolers and
dryers, and vacuum levels, grippers, also without contact, reservoirs, lines, suction rate and release time. Seals and
complete circuits follow.

</details>

<details>
<summary><b>🧪 Process vessel sizing</b> · 131 open, 13 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Settling and gas velocity](https://calcbasis.com/calculations/mechanical/separation-basics/) | 10 | – |
| [Gas-liquid separators](https://calcbasis.com/calculations/mechanical/gas-liquid-separators/) | 18 | 3 |
| [Liquid-liquid separators](https://calcbasis.com/calculations/mechanical/liquid-liquid-separators/) | 11 | 4 |
| [Mixing and agitators](https://calcbasis.com/calculations/mechanical/mixing-agitators/) | 14 | – |
| [Cyclones](https://calcbasis.com/calculations/mechanical/cyclones/) | 4 | – |
| [Fixed and fluidized beds](https://calcbasis.com/calculations/mechanical/particle-beds/) | 6 | – |
| [Surge and expansion vessels](https://calcbasis.com/calculations/mechanical/surge-expansion-vessels/) | 8 | – |
| [Tray columns](https://calcbasis.com/calculations/mechanical/tray-columns/) | 28 | 3 |
| [Packed columns](https://calcbasis.com/calculations/mechanical/packed-columns/) | 22 | 3 |
| [Distillation and absorption stages](https://calcbasis.com/calculations/mechanical/distillation-absorption/) | 4 | – |
| [Settling, centrifuges and filters](https://calcbasis.com/calculations/mechanical/settling-filtration/) | 6 | – |

Settling velocity and size distribution of droplets, the Souders-Brown gas velocity, vertical, horizontal and double-barrel gas-liquid
separators with their height, nozzles, inlet devices, level settings and residence time, proportions of vessels, mist
eliminators, filter coalescers, flare, flash, compressor suction, reflux and steam drums, blowdown tanks, decanters, oil treaters, fibre coalescers, plate and gravity oil separators, water boots and
three-phase separators with their weirs, proportions, power, motor and shaft, pumping rate, solids suspension, blend
time, gas transfer, gassed power and flooding, drop size and scale-up of agitators, static and jet mixers, gas and water cyclones, fixed,
fluidized and adsorber beds with their support, carbon filters, surge drums, pulsation bottles, expansion tanks, pump suction vessels, liquid seals,
deaerators and batch vessels. For columns: diameter, pressure loss, weeping, entrainment and downcomers of trays, valve trays, structured packing, diameter, flooding and
wetting of packing, plate height, liquid distributors, reflux, ideal stages and packed height. For solids: settling
basins, thickeners, centrifuges, bag filters and cake filtration with its test.

</details>

<details>
<summary><b>💧 Evaporation, crystallization, drying and extraction</b> · 134 open, 19 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Humid air](https://calcbasis.com/calculations/mechanical/humid-air/) | 7 | – |
| [Evaporators](https://calcbasis.com/calculations/mechanical/evaporators/) | 35 | 8 |
| [Crystallization](https://calcbasis.com/calculations/mechanical/crystallization/) | 21 | 3 |
| [Drying](https://calcbasis.com/calculations/mechanical/drying/) | 47 | 3 |
| [Extraction and leaching](https://calcbasis.com/calculations/mechanical/extraction-leaching/) | 24 | 5 |

Humid air: state from two properties, heating, cooling with condensation, mixing, evaporative cooling and
humidification, and the vapour pressure of water. Evaporators: properties of seawater and of salt brine,
boiling point rise by solute and static head, heat of dilution, single effect, batch time and end point, the
coefficient from plant data, temperatures and estimate for several effects, one effect more, best number of
effects, vapour bleeding, flash also in many stages and of condensate, mechanical and thermal vapour
recompression, brine blowdown, forced circulation, calandria and vapour space, wetting of falling film tubes,
submerged combustion, barometric condenser with its leg and vent, entrainment, evaporation ponds and open
water surfaces. Crystallization: solubility curve also of small crystals, transition of hydrates and
polymorphs, yield also for hydrates, under vacuum, with an antisolvent and from a melt, purity after
recrystallization and washing, supersaturation, nucleation, growth, crystal size, its spread and rates from a
sieve analysis, scale-up, circulation, heat balance, cooling time, scraped surface units. Drying: moisture
basis, grain and wood in balance with air, shrinkage of wood, heat of bound water, constant and falling rate,
curve from weighings, air film coefficient, thin layer models and their fit, diffusion and diffusivity,
scale-up of a test, air, heat, fans and leak air of dryers, efficiency, return air, reheating, heat recovery,
heat pumps, desiccant wheels, direct firing, superheated steam, air through a bed, rotary dryers with
diameter, length, residence time, filling, flights and drive, drum, tray, belt, tunnel, bin, fluidized bed,
flash, steam tube, vacuum paddle, microwave and solar dryers, dilution air and recovery of solvents.
Extraction: mixture point and lever rule, crosscurrent, countercurrent and fractional extraction also with a
curved equilibrium line, loading of an extractant, pH also for metals, mixers, settlers and their efficiency,
column diameter and height, best solvent flow, solvent loss, leaching, countercurrent washing, leaching time,
diffusion out of particles, percolation, supercritical extraction and solubility.

</details>

<details>
<summary><b>🗼 Distillation and absorption</b> · 165 open, 22 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Vapour-liquid equilibrium](https://calcbasis.com/calculations/mechanical/vapor-liquid-equilibrium/) | 34 | 10 |
| [Distillation methods](https://calcbasis.com/calculations/mechanical/distillation-methods/) | 43 | 8 |
| [Absorption and stripping](https://calcbasis.com/calculations/mechanical/absorption-stripping/) | 32 | 2 |
| [Gas treating and water stripping](https://calcbasis.com/calculations/mechanical/gas-treating/) | 31 | 1 |
| [Column tests and energy](https://calcbasis.com/calculations/mechanical/column-energy/) | 25 | 1 |

Properties: vapour pressure and heat of vaporization from the critical point, the Wagner equation, acentric factor,
liquid density at another temperature, density and viscosity of a liquid mixture, surface tension of liquids and
mixtures, diffusivity in gases, gas mixtures and liquids at any state, second virial coefficient, Peng-Robinson and
Soave-Redlich-Kwong. Vapour-liquid equilibrium: Antoine constants, vapour pressure from two or three boiling points,
activity coefficients by Margules, van Laar, Wilson, NRTL and UNIQUAC, constants from infinite dilution, a consistency test of
data, boiling curves with x-y data, binary azeotropes, bubble and dew points, also with free water, flashes with and
without heat, Henry's law and its units. Distillation: balances and feed condition, several feeds and side draws,
partial condenser and cold reflux, actual trays with the Murphree efficiency, least reflux with a tangent pinch, stages
in closed form and for traces, columns with one section only, the reflux with the least cost, order of columns, batch
columns with constant or rising reflux, their heat, time and yearly output, total reflux in cycles, simple, vacuum and
molecular distillation, carrier gas, two columns with a decanter, extractive distillation, live steam, the products of
an existing column, the split of a feed with many components, solvent swaps, pressure swing, steam distillation.
Absorption: the loop of absorber and stripper, concentrated gases and curved equilibrium, warming by the heat of
absorption, recirculated liquid, solvent losses, parallel flow, two towers in series, several components in lean oil,
bubble columns and spray towers, carbon dioxide in caustic soda, two-film, penetration and surface renewal theory,
diffusion through a stagnant film, the analogy with heat transfer, forms of the mass transfer coefficient, transfer
units from a column test, the Hatta number, the enhancement factor and slow reactions in the bulk. Amine circulation,
usual strength and loading, lean and rich exchanger and reboiler duty, water content of natural gas, dew point,
circulation, stages and regeneration of triethylene glycol, physical solvents with flash stages, saturation of flue
gas, alkali of acid gas scrubbers, limestone scrubbers with gypsum and tower size, scrubbers with ammonia or soda,
absorption of organic vapours, ammonia in water, air stripping in packed and tray towers and its off-gas, steam
stripping, oxygen out of water by vacuum or nitrogen, condenser and reboiler duties, heat balance with feed preheating,
column pressure from the coolant, vapour recompression, two columns that share their heat, intermediate reboilers and
condensers, vent losses, load of the vacuum system, reflux by gravity, start-up time, the least vapour of a binary
column, the least work of a separation, tests at total reflux, measured data fitted to the balances, products after a
change of operation, the tray for temperature control, tray temperatures corrected for pressure, fouling and flooding
seen from the pressure loss. Trays and packings: diameter with foaming and hole area, sections of two diameters,
efficiency of absorber trays, point and tray efficiency, hold-up, loading, flooding, pressure loss and transfer units
by Billet and Schultes, wetted area and coefficients by Onda, three flooding methods side by side, pressure over
several beds, uneven liquid, chimney trays, gas distributors, layout of valves, two-pass trays, drain holes, operating
range. More hydraulics are listed under process vessel sizing.

Hosted: vapour pressure and critical constants of about 400 substances, stored parameters of NRTL, Wilson, UNIQUAC and
Peng-Robinson, Henry constants of gases in water, the regression of measured equilibrium data, UNIFAC, flashes with
two liquids and at high pressure, the shortcut design of a column from the names of the substances, rigorous columns,
also for mixtures that are not ideal, with side draws and in batches, reactive distillation, whole designs of sieve
tray and packed columns, absorbers with heat and reaction, amine units, the heat integration of a column, dividing
wall columns, the solvent and reflux of extractive columns and the performance diagram of valve trays.

</details>

<details>
<summary><b>⚗️ Chemical reactors</b> · 167 open, 23 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Stoichiometry of reactors](https://calcbasis.com/calculations/mechanical/reaction-stoichiometry/) | 10 | 2 |
| [Reaction rates and space velocity](https://calcbasis.com/calculations/mechanical/reaction-kinetics/) | 17 | 1 |
| [Reaction heat and equilibrium](https://calcbasis.com/calculations/mechanical/reaction-heat/) | 14 | – |
| [Ideal reactors](https://calcbasis.com/calculations/mechanical/ideal-reactors/) | 20 | 2 |
| [Heat and temperature of reactors](https://calcbasis.com/calculations/mechanical/reactor-heat/) | 16 | 8 |
| [Residence time and real reactors](https://calcbasis.com/calculations/mechanical/residence-time/) | 11 | 2 |
| [Catalyst particles and beds](https://calcbasis.com/calculations/mechanical/catalyst-particles/) | 18 | 2 |
| [Reaction safety](https://calcbasis.com/calculations/mechanical/reaction-safety/) | 16 | 2 |
| [Reactors for waste gas and water](https://calcbasis.com/calculations/mechanical/treatment-reactors/) | 14 | 1 |
| [Gas-liquid, gas-solid and slurry reactors](https://calcbasis.com/calculations/mechanical/multiphase-reactors/) | 19 | 2 |
| [Polymerization](https://calcbasis.com/calculations/mechanical/polymer-reactors/) | 7 | 1 |
| [Electrochemical reactors](https://calcbasis.com/calculations/mechanical/electrochemical-reactors/) | 5 | – |

Stoichiometry: conversion, yield and selectivity, limiting reactant, composition with change of volume, several
reactions at once, recycle with purge, raw material for a yearly output, independent reactions, mixing of feeds. Heat
and equilibrium: heat of reaction and equilibrium constants from the NASA gas data, adiabatic temperature rise,
equilibrium conversion, water-gas shift, sulfur dioxide oxidation, carbon formation. Rates: Arrhenius equation, order
from tests with one or several reactants, Kissinger evaluation of DSC peaks, units of rate constants, half-life, enzyme
and autocatalytic reactions, adsorption on a catalyst, loss of activity, approach to equilibrium, space velocity.
Reactors: batch and its best time, semi-batch, stirred tanks alone and in series with their best sizes, start-up, plug
flow also for gases that swell, laminar flow, recycle, sizes from measured rates, tubes, packed beds with pressure drop,
series and parallel reactions. Temperature: cooling duty, adiabatic and cooled reactors, several steady states and their
stability, beds with cooling or cold gas in between, best temperature, dosing limited by the cooling, reflux and loop
cooling, scale-up. Real reactors: tracer tests with a pulse or a step, residence time distribution, tanks in series,
axial dispersion, bypass and dead zones, segregation model, mixing time. Catalyst particles: effective diffusivity,
Thiele modulus and effectiveness factor, apparent activation energy, Weisz-Prater and Mears criteria, mass transfer,
proportions of a bed, dilution with inert packing, honeycombs, moving beds and risers, coke burn-off. Solids and
slurries: shrinking core and shrinking particle, mixed sizes, limestone calcination, bubbles and conversion in fluidized
beds, bubble columns, three-phase beds, slurry reactors, hydrogenation. Safety: highest temperature after loss of
cooling, time to maximum rate, severity grades and hazard classes, critical temperature and size by Semenov and
Frank-Kamenetskii, phi factor, time left to act, quench and quench tank. Waste gas and water: SCR and SNCR against NOx,
thermal and catalytic incinerators, explosive limit of waste gas, disinfection contact time, ultraviolet and
photochemical reactors. Polymers: Carothers equation, gel point, radical polymerization, initiator half-life, copolymer
composition, heat. Electrolysis: law of Faraday, limiting current, recirculated tank, cell voltage, size of a plant.

Hosted: equilibrium of a gas with many reactions, steam reforming, kinetics fitted to many tests at once, membrane
reactors, networks of reactions, maximum mixedness and two-tank models, temperature over time or along the reactor with
cooling, best inlet temperatures of several beds, autothermal reactors, cooled fixed beds with their hot spot and
runaway limit, catalyst pellets with heat of reaction, radial flow, fluidized bed and bubble column design, the target
temperature line, relief over time, chain length distributions, and the CT tables of the US EPA.

</details>

<details>
<summary><b>🔥 Heat transfer and insulation</b> · 229 open, 18 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Heat conduction](https://calcbasis.com/calculations/mechanical/heat-conduction/) | 23 | 1 |
| [Fins](https://calcbasis.com/calculations/mechanical/fins/) | 7 | – |
| [Transient heating and cooling](https://calcbasis.com/calculations/mechanical/transient-heating/) | 19 | 1 |
| [Freezing, melting and heat storage](https://calcbasis.com/calculations/mechanical/freezing-heat-storage/) | 18 | – |
| [Thermal radiation](https://calcbasis.com/calculations/mechanical/thermal-radiation/) | 24 | 3 |
| [Convection](https://calcbasis.com/calculations/mechanical/convection/) | 29 | – |
| [Insulation of equipment](https://calcbasis.com/calculations/mechanical/equipment-insulation/) | 18 | – |
| [Industrial insulation (GB 50264)](https://calcbasis.com/calculations/mechanical/insulation-gb50264/) | 15 | 3 |
| [Furnaces and linings](https://calcbasis.com/calculations/mechanical/furnaces/) | 16 | 2 |
| [Cryogenic insulation](https://calcbasis.com/calculations/mechanical/cryogenic-insulation/) | 9 | 1 |
| [Electronics cooling](https://calcbasis.com/calculations/mechanical/electronics-cooling/) | 9 | – |
| [Heat pipes](https://calcbasis.com/calculations/mechanical/heat-pipes/) | 4 | 1 |
| [Temperature measurement](https://calcbasis.com/calculations/mechanical/temperature-measurement/) | 5 | – |
| [Windows and shading (GB)](https://calcbasis.com/calculations/mechanical/windows-shading-gb/) | 5 | – |
| [Heating loads, networks and ground loops](https://calcbasis.com/calculations/mechanical/heating-supply/) | 10 | 1 |
| [Building envelope (GB 50176)](https://calcbasis.com/calculations/mechanical/building-thermal-gb/) | 12 | 5 |
| [Building insulation (IS 3792)](https://calcbasis.com/calculations/mechanical/building-thermal-india/) | 2 | – |
| [Windows and walls: general methods](https://calcbasis.com/calculations/mechanical/building-thermal/) | 4 | – |

Conduction: plane walls, cylinders and spheres of several layers with films and contacts, conductivity that changes
with temperature, bounds for walls with parallel paths, tapered supports, fasteners through insulation, and the
highest temperature of plates, rods, tubes and spheres with a heat source; layered and anisotropic materials,
temperature rise of conductors and busbars; contact of pressed faces, thermal grease and pads, spreading in base
plates with one or several sources; resistance from readings of a heat flux sensor; buried bodies, eccentric
cylinders, the temperature field of a rectangular section, round bodies between two contacts. Fins: temperature and
heat flow, effectiveness and useful length, finned surfaces, rods between two temperatures, tapered fins, the best
size, fins that radiate into space. Heating and cooling over time: bodies with a heater, radiation or changing
surroundings, plates, cylinders, spheres and short bodies, thick walls and tubes heated by gas, slabs with an uneven
heat source, time to a wanted temperature, heat exchanged, thick bodies, contact, temperature waves and ground
temperature, moving heat sources, a heat flux that changes in steps, quenching with a cooling curve, thermal response
tests of boreholes. Freezing and melting of flat and round layers, freezing time of food, ice on water, frost depth in
uniform ground and under pavements, freezing index, freeze protection of tanks and of pipes by circulation or by a
board above them, thawed ground around pipes in permafrost, several pipes in one duct, open water surfaces, heat
stores, stratified hot water tanks, phase change materials and their properties. Radiation: black body bands, view
factors, enclosures of grey surfaces, reradiating walls, shields, mirror-like surfaces, emissivity by wavelength band,
flat plate solar collectors, combined coefficient, sunlit surfaces, sun on tilted surfaces and the clear sky,
concentric cylinders, small surfaces, tube rows, cavities, water vapour and carbon dioxide in furnaces. Convection:
plates, cylinders and hot wires, laminar and turbulent tubes, rough tubes, rectangular channels, annuli, single air
jets and arrays of jets, liquid metals, air ducts, inclined plates, spheres and other bodies in still fluids, spheres
in a stream, tilted gas layers, walls in light wind, the gas gap between a pipe and its casing, beds of particles, the
recovery temperature in fast gas, gas mixtures, closed cabinets, properties of air, water and steam, condensation on
cold surfaces. Insulation of equipment: vessels with heads and supports, flat walls, support rings and pins, the
Indian code IS 14164, quantities, payback of bare parts and added layers, cooling out of service, moisture and vapour
barriers, equipment that runs hot and cold, cold supports, and safe touch temperatures. Furnaces: walls and kiln
shells of several layers, lining thickness, anchors, stored heat, dew point of the shell, openings, air leaks, cooled
parts, flue gas loss, heat balance, preheated air, heating time of billets, heating elements. Cryogenics: multilayer
insulation, residual gas in a vacuum, properties of solids down to 4 K, supports and necks, boil-off and hold time,
cooldown of lines. Electronics: heat sinks in still air and with a fan, junction temperature, cold plates, cabinets,
thermoelectric coolers, film heaters. Heat pipes: capillary, sonic, entrainment and boiling limits, wicks, temperature
drop. Temperature sensors: conduction, radiation and recovery errors, time constant. Windows to GB 50176: K,
condensation, solar gain, overhangs, fins and louvres. Buildings in India to IS 3792: transmittance, time constant,
performance index. Panes with gas and coatings, and walls under the daily swing of the temperature. Position of the
sun, heat from pool fires, frost on cold plates, thermal conductivity of soil, boreholes with U-tubes and powders
under vacuum. Heating: load of halls, loss of district heating networks, pipes in shallow trenches, horizontal ground
loops. Buildings to GB 50176-2016: resistance and heat transfer coefficient, mixed walls, thermal bridges, thermal
inertia, sol-air temperature, least resistance of walls, roofs, floors and basement walls, surface condensation,
vapour pressure and condensation inside the wall. Industrial insulation to GB 50264: economic thickness, permitted
loss, two layers, condensation, surface temperature, freezing and cooling along a pipe, spheres, layers and expansion
joints. Porous and filled materials, rotating shafts and rolls, thermal oils and glycol mixtures, flames with soot and
dust, supply and return pipes in the ground and the soil around them, buried steam pipes, condensation and drying over
the year, pin fin heat sinks, castables and fused cast bricks at high temperature, roof insulation boards that have
taken up water, air spaces with reflective foil, and the corrections of U-values to the UK conventions (BR 443).

Hosted: heat flow through a thermal bridge section of any rectangles, unsteady conduction through layers, view factors
of polygons in any position and with screens in between, the fired chamber as one well stirred gas, linings of
intermittent furnaces, foam with multilayer insulation of variable density, heat pipes with control gas, and to GB
50176 the tables of materials and air layers, planted roofs, and the highest inner surface temperature in summer; the
length of a field of boreholes for a ground source heat pump; the solar absorptance of
outer surfaces; the insulation materials, the climate of Chinese cities and the permitted heat losses of GB 50264, and
the insulation of cold stores to GB 50072.

</details>

<details>
<summary><b>💨 Heating, ventilation and air conditioning</b> · 299 open, 8 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Thermal comfort and heat stress](https://calcbasis.com/calculations/mechanical/thermal-comfort/) | 12 | – |
| [Heating and cooling loads of buildings](https://calcbasis.com/calculations/mechanical/building-loads/) | 34 | 3 |
| [Ventilation and indoor air](https://calcbasis.com/calculations/mechanical/ventilation/) | 58 | 1 |
| [Room air distribution and ducts](https://calcbasis.com/calculations/mechanical/room-air-distribution/) | 23 | – |
| [Smoke control in buildings](https://calcbasis.com/calculations/mechanical/smoke-control/) | 30 | 2 |
| [Air conditioning processes](https://calcbasis.com/calculations/mechanical/air-conditioning-processes/) | 35 | – |
| [Radiators and radiant surfaces](https://calcbasis.com/calculations/mechanical/heating-cooling-terminals/) | 10 | 1 |
| [Chilled and heating water systems](https://calcbasis.com/calculations/mechanical/hydronic-systems/) | 22 | – |
| [Refrigeration, heat pumps and thermal storage](https://calcbasis.com/calculations/mechanical/refrigeration-heat-pumps/) | 56 | 1 |
| [Cooling towers](https://calcbasis.com/calculations/mechanical/cooling-towers/) | 19 | – |

Comfort: PMV and PPD, draughts, floors, layers of air and radiant asymmetry after ISO 7730, mean radiant and operative
temperature, adaptive comfort of buildings without cooling, wet bulb globe temperature, heat index. Loads after
GB 50736: hours of the summer design day, degree days, heating load of a room, cold air through gaps, cooling load of
walls, windows, people, lights and machines, sum of the rooms hour by hour, fresh air, leaking air and coil load with
bypass. Ventilation: fresh
air, carbon dioxide and pollutants in rooms, general ventilation, air and heat balance of workshops, warm air rising,
wind and both together, emergency air change, refrigeration plant rooms, equipment rooms, garages, kitchens, clean rooms
and air leakage tests. Smoke control after GB 51251: design fire, smoke plumes in rooms, under balconies and from
windows, clear height, exhaust of zones, corridors and atria, inlets, natural vents, make-up air, shared systems, supply
air of escape stairs and lobbies, and the push at their doors. After reports of NBS and NIST: flames and virtual origin,
temperature of the plume, filling time and exhaust of atria, hot air under the roof, air against smoke, leakage of gaps and
walls, stack effect, pressure of a fire room, stairs, smoke zones, purging and moving lifts; garages after GB 50067. Air
distribution: round, slot, cold and attached jets, side wall outlets, diffusers, draught temperature and ADPI,
ventilation effectiveness, displacement and underfloor supply, return grilles, cold downdraught, thermal plumes, and the
velocity and leakage of ducts. Air conditioning: supply air for the loads of a room, dew point and bypass factor of cooling
coils, systems with return air, fresh air and reheat, winter heating and humidifying, evaporative cooling, filters in
series, condensate traps, heat recovery from exhaust air, dedicated outdoor air and specific fan power. Radiators and
radiant surfaces: heat output, size and flow of radiators, surface temperature, heat, pipe loops and dew point of floor
heating and radiant cooling. Cooling towers: range and approach, Merkel number, least air flow, fill height, cold water
at other weather, load or fan speed, evaporation, cycles of concentration, blowdown and make-up water.

</details>

<details>
<summary><b>🌀 Pumps, fans and compressors</b> · 190 open, 19 hosted</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Selection, power and test data of pumps and fans](https://calcbasis.com/calculations/mechanical/machine-selection/) | 15 | – |
| [Centrifugal pumps](https://calcbasis.com/calculations/mechanical/centrifugal-pumps/) | 42 | 2 |
| [Positive displacement and metering pumps](https://calcbasis.com/calculations/mechanical/displacement-pumps/) | 18 | 1 |
| [Pump stations](https://calcbasis.com/calculations/mechanical/pump-stations/) | 17 | 1 |
| [Fans, ducts, hoods and stacks](https://calcbasis.com/calculations/mechanical/fans-ducts/) | 23 | 3 |
| [Gas compression](https://calcbasis.com/calculations/mechanical/gas-compression/) | 25 | 6 |
| [Reciprocating and rotary compressors, blowers](https://calcbasis.com/calculations/mechanical/displacement-compressors/) | 19 | 3 |
| [Vacuum systems](https://calcbasis.com/calculations/mechanical/vacuum-systems/) | 10 | 1 |
| [Expanders, drives, upkeep, cooling and noise](https://calcbasis.com/calculations/mechanical/expanders-drives-noise/) | 21 | 2 |

Specific speed in five systems, coefficients and test curves, efficiency of a pump set from site readings. Centrifugal
pumps: speed control and impeller trimming against a system curve, height above the water at altitude, head from
gauges, velocity triangles, blade pass frequency. Plunger pumps and metering pumps, wet wells and the run-down after a
power failure. Fans: total and static pressure, altitude and hot gas, temperature rise. Compressors: work and
discharge temperature, polytropic and isentropic efficiency, normal and standard flow, stages with intercooling,
aeration blowers, reciprocating cylinders with their rod load, lobe blowers, water condensed in
intercoolers, screw compressors. Vacuum: effective pumping speed. Also hydraulic grade lines and booster stations,
transfer between tanks, pump starting, fans on a duct system, expanders on gas let-down and noise of several machines.
Life cycle cost, payback and the best time for an overhaul, unequal pumps in parallel, the share of a control valve,
closed loops with their expansion vessel, solar pumps, jet fans in tunnels, surge margin, clearance pockets, vacuum
pump-down time and leak rate, fluid couplings, acceleration head in the suction line of plunger pumps, slip of rotary
pumps, bypass orifices, dissolved gas, irrigation pumps, duct runs and static regain, blowers at site conditions,
indicated power, motors on frequency converters, tip speed and Mach number, stability of a head curve, test
uncertainty, volutes, wear rings, high pressure plunger pumps, boiler feed pumps, choke flow, rod load reversal, valve
losses, compressor sequencing, condensers before vacuum pumps, power from gas letdown, energy over a load profile, the least pump
efficiency of the European Union and compressor efficiency of the United States, axial thrust, exhaust hoods, dust ducts,
stacks, gas mixtures, compressor curves with another gas, a lower air pressure, vacuum conductance, outgassing, gas
ballast, motor load, thermodynamic pump tests, Thoma number, balance drums, seal flush, pump valves, air operated
diaphragm pumps, peristaltic pumps, priming time, primary and secondary loops, pressure zones of tall buildings,
refrigeration compressors, liquid ring pumps, steam turbine drives, loads on foundations, liquid jet pumps, hand pumps,
hydraulic power recovery, fan laws, the fan efficiency of the European Union, axial fan thrust, duct thrust, acoustic
resonance of compressor pipes, air cycle refrigeration, the noise of pumps, fans, motors and plant rooms, slurry pumps
in series, thrust of multistage and vertical pumps, sealless pumps, pipeline filling, compressors in parallel and at
reduced flow, compressor impellers and vaneless diffusers, indicator diagrams, compressor flywheels, hydraulic rams,
real gas polytropic work, anti-surge recycle, surge at a trip, axial compressor stages, sliding vane compressors, fan
blade stress, separation of critical speeds, radial thrust, slurry pumps, bearing housings, pulsation dampeners, pumps as
turbines, storm water storage, the first choice of a centrifugal compressor, air ejectors, motors at part load,
the number of stages, slip factors, disc friction, trash racks, equivalent duct diameters, duct leakage classes, surge
stability, Roots pumps with a backing pump, radial inflow turbines, margins of a pump, inducers, the impeller eye,
casing walls, air lift pumps, blade angles of axial fans, voltage unbalance, the heat of motor starts, impeller
dimensions, vaned diffusers, rotating stall, steam and gas ejectors, the sound attenuation of ducts,
the pump efficiency grades of China, the fan energy index, the centrifugal stress of impellers,
axial pump stages, model tests of pump intakes, and fan power at part load.

Hosted: efficiency grades of fans, blowers, air compressors and motors to the Chinese standards GB 19761, GB 28381,
GB 19153 and GB 18613, pump efficiency to GB/T 13007, the best number of parallel pumps, balancing of duct branches,
multistage piston compressors at their design point and away from it, losses of centrifugal compressors, steam ejector
sets with condensers, deep well jet pumps, several pump stations on one pipe network, the first layout of multistage
axial compressors, the matching of a compressor with its turbine, the losses of radial inflow turbines, real gas
compression from test data or in small steps with an equation of state, and the recycle valve time that prevents surge.

</details>

<details>
<summary><b>🧱 Masonry and timber structures</b> · 387 open, 30 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Strength and stiffness of masonry](https://calcbasis.com/calculations/mechanical/masonry-material/) | 23 | – |
| [Masonry buildings: scheme and slenderness](https://calcbasis.com/calculations/mechanical/masonry-buildings/) | 19 | 2 |
| [Strength checks of plain masonry](https://calcbasis.com/calculations/mechanical/masonry-strength-checks/) | 19 | 2 |
| [Lintels, cantilevers and canopies in masonry](https://calcbasis.com/calculations/mechanical/masonry-lintels/) | 12 | 2 |
| [Composite and reinforced masonry](https://calcbasis.com/calculations/mechanical/masonry-reinforced/) | 31 | 3 |
| [Masonry walls to Eurocode 6](https://calcbasis.com/calculations/mechanical/masonry-eurocode/) | 19 | 2 |
| [Masonry walls to IS 1905](https://calcbasis.com/calculations/mechanical/masonry-india/) | 21 | 1 |
| [Masonry buildings in earthquakes (GB/T 50011)](https://calcbasis.com/calculations/mechanical/masonry-seismic/) | 17 | 2 |
| [Strengthening of masonry (GB 50702)](https://calcbasis.com/calculations/mechanical/masonry-strengthening/) | 12 | – |
| [Testing and appraisal of old masonry](https://calcbasis.com/calculations/mechanical/masonry-appraisal/) | 13 | – |
| [Masonry arches](https://calcbasis.com/calculations/mechanical/masonry-arches/) | 4 | – |
| [Timber strengths and factors](https://calcbasis.com/calculations/mechanical/timber-material/) | 13 | 1 |
| [Timber members](https://calcbasis.com/calculations/mechanical/timber-members/) | 33 | 3 |
| [Timber joints to the Chinese code](https://calcbasis.com/calculations/mechanical/timber-joints/) | 21 | 2 |
| [Timber joints to Eurocode 5](https://calcbasis.com/calculations/mechanical/timber-joints-en/) | 18 | 1 |
| [Timber floors, walls and bracing to Eurocode 5](https://calcbasis.com/calculations/mechanical/timber-systems-en/) | 17 | – |
| [Timber in fire](https://calcbasis.com/calculations/mechanical/timber-fire/) | 12 | – |
| [Light timber frames and cross-laminated timber](https://calcbasis.com/calculations/mechanical/timber-systems/) | 33 | 4 |
| [Timber to the Indian code IS 883](https://calcbasis.com/calculations/mechanical/timber-india/) | 15 | 1 |
| [Timber to the American standard NDS](https://calcbasis.com/calculations/mechanical/timber-nds/) | 11 | 3 |
| [Timber joints to the American standard NDS](https://calcbasis.com/calculations/mechanical/timber-joints-nds/) | 7 | 1 |
| [Timber walls and diaphragms to the American SDPWS](https://calcbasis.com/calculations/mechanical/timber-systems-us/) | 6 | – |
| [Old and historic timber](https://calcbasis.com/calculations/mechanical/timber-heritage/) | 6 | – |
| [Timber bridges](https://calcbasis.com/calculations/mechanical/timber-bridges/) | 5 | – |

Masonry to the Chinese code GB 50003, Eurocode 6 and the Indian code IS 1905: design strengths with their factors, the
scheme of a building, slenderness, members under central, eccentric and local load, shear and bending, lintels,
wall beams, cantilevers and canopies, reinforced and confined brickwork and blockwork, aerated concrete blocks to JGJ/T 17, concrete module masonry to CJJ/T 230,
gypsum panels filled with concrete to JGJ 217, walls under wind, basement walls, masonry arches, mortar mixes, confined masonry to IS 17848, masonry
buildings in earthquakes to GB/T 50011, EN 1998-1 and IS 4326, with frames below masonry to JGJ 248, the strengthening of old masonry to GB 50702 and JGJ 116, and tests on site and the
appraisal of old masonry to GB/T 50315, GB 50023 and GB 50292. Timber to the Chinese code GB
50005 and its glulam code GB/T 50708, Eurocode 5, the Indian code IS 883 and the American standards NDS, SDPWS and FDS: design strengths with load
duration, moisture and size, beams, curved and tapered glulam, I-joists, ties, columns, purlins, box, built-up and
spaced columns, notches and deflection, joints with steps, nails, screws, bolts, dowels, rings, staples and truss
plates, frame corners, flitch beams, glued thin-webbed beams and stressed-skin panels, timber-concrete floors, light
timber floors, roofs and shear walls, cross-laminated timber, timber bridges to EN 1995-2, vibration, fire and earthquake,
and old and historic timber to GB/T 50165 and GB 50292.

</details>

<details>
<summary><b>🛠️ Machining and manufacturing</b> · 313 open, 16 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Cutting speed, force and power](https://calcbasis.com/calculations/mechanical/cutting-basics/) | 18 | 1 |
| [Tool life and cutting economics](https://calcbasis.com/calculations/mechanical/tool-life/) | 12 | 2 |
| [Turning and boring](https://calcbasis.com/calculations/mechanical/turning-boring/) | 9 | – |
| [Milling](https://calcbasis.com/calculations/mechanical/milling/) | 9 | 1 |
| [Drilling, tapping and threading](https://calcbasis.com/calculations/mechanical/drilling-threading/) | 20 | – |
| [Gear cutting, broaching and sawing](https://calcbasis.com/calculations/mechanical/gear-cutting-sawing/) | 12 | 1 |
| [Grinding](https://calcbasis.com/calculations/mechanical/grinding/) | 16 | – |
| [Spark, electrochemical, jet and laser cutting](https://calcbasis.com/calculations/mechanical/nontraditional-machining/) | 18 | 1 |
| [Machine tools, locating and clamping](https://calcbasis.com/calculations/mechanical/machine-tools-fixtures/) | 27 | 2 |
| [Blanking, punching and shearing](https://calcbasis.com/calculations/mechanical/blanking-punching/) | 12 | 1 |
| [Sheet metal bending](https://calcbasis.com/calculations/mechanical/sheet-bending/) | 11 | 1 |
| [Deep drawing and hole flanging](https://calcbasis.com/calculations/mechanical/deep-drawing/) | 14 | 1 |
| [Sheet metal strain and forming limits](https://calcbasis.com/calculations/mechanical/sheet-strain-limits/) | 5 | – |
| [Plate rolling and tube bending](https://calcbasis.com/calculations/mechanical/plate-rolling-tube-bending/) | 10 | – |
| [Forging and upsetting](https://calcbasis.com/calculations/mechanical/forging/) | 10 | 1 |
| [Rolling, extrusion and wire drawing](https://calcbasis.com/calculations/mechanical/rolling-extrusion-drawing/) | 12 | 2 |
| [Powder metallurgy](https://calcbasis.com/calculations/mechanical/powder-metallurgy/) | 6 | – |
| [Sand and centrifugal casting](https://calcbasis.com/calculations/mechanical/sand-casting/) | 13 | – |
| [Die casting and injection moulding](https://calcbasis.com/calculations/mechanical/die-casting-injection-molding/) | 14 | – |
| [Plastics forming and composites](https://calcbasis.com/calculations/mechanical/polymer-composite-forming/) | 8 | – |
| [Additive manufacturing](https://calcbasis.com/calculations/mechanical/additive-manufacturing/) | 5 | – |
| [Hardenability, hardening and tempering](https://calcbasis.com/calculations/mechanical/heat-treatment-hardening/) | 11 | – |
| [Carburising](https://calcbasis.com/calculations/mechanical/carburizing/) | 5 | – |
| [Surface hardening and coating](https://calcbasis.com/calculations/mechanical/surface-treatment-coating/) | 8 | – |
| [Production time and capacity](https://calcbasis.com/calculations/mechanical/production-time-capacity/) | 8 | – |
| [Manufacturing cost and lot size](https://calcbasis.com/calculations/mechanical/manufacturing-cost/) | 5 | – |
| [Production line flow](https://calcbasis.com/calculations/mechanical/production-line-flow/) | 3 | 1 |
| [Process control and sampling](https://calcbasis.com/calculations/mechanical/process-control-sampling/) | 5 | 1 |
| [Measurement and inspection](https://calcbasis.com/calculations/mechanical/measurement-inspection/) | 7 | – |

Spindle speed, feed and removal rate, torque and power against the limits of a spindle. Chip ratio and shear angle,
Merchant's circle, cutting force from shear strength or hardness and from the specific cutting force. Cutting
temperature, Taylor tool life from tests, the cheapest and the fastest cutting speed, tool cost per piece. Turning:
three forces, time with several passes, facing at constant surface speed, bending of the work, the tool holder and the
boring bar, tapers. Milling: chip thinning, power and torque, time, ball nose cutters, scallop height, deflection of end
mills. Drilling torque, thrust and time, tap drills, thread infeed, measurement over wires. Broaching, sawing, hobbing
and dividing heads. Grinding: chip thickness, time, power, bursting speed. Spark erosion, electrochemical machining,
water jets, laser cutting and profile cutting. Tool tip stiffness, chatter limit, feed axis torque, locating errors,
clamping force of chucks and fixtures. Blanking and shearing force, clearance, strip layout, punch strength. Press brake
force, K-factor, flat length, springback, minimum bend radius. Blank size, force and number of draws in deep drawing,
hole flanging, forming limits, three-roll plate bending, tube bending. Upsetting and die forging force, hammer blows, flat
rolling, extrusion, wire drawing. Powder compaction, sintering shrinkage, porosity.
Casting modulus, risers and gating, core buoyancy, casting yield, centrifugal casting. Die casting gates and the
pressure-flow diagram, clamping force, mould cooling, melt pressure drop, ejection force. Thermoforming, extruder output,
blow moulding, cure time, laminates and resin infusion. Energy density, build time and cost of additive manufacturing.
Martensite start, hardenability, Jominy curve, quench severity, tempering. Carburising depth and time. Plating, anodising,
paint and spray coating. Time per piece, takt and line balance, OEE, learning curve. Unit cost, break-even, machine rate,
lot size. Queues and lines that fail. Control charts, sampling plans, gauge R&R, uncertainty, sine bar, tapers over pins.
Feed on arcs and short paths, ramping, plunging, thread milling, peck cycles, change gears, helix milling. Wheel wear, dressing,
centreless grinding, honing, lapping. Wire and electrode use, common cuts. Runout, stable speeds, thermal growth, bushings,
blank sizes, vises, vacuum tables, expansion sleeves, clamp cylinders, chips and coolant.
Constant surface speed, tool angles, wear curves, parting, shaping, broach gullets, chip room and heat in grinding, peening coverage,
saturation curves, sparks, water jets. Die load centre, bottoming, press brake crowning, ironing, shear spinning, hydroforming, stretch
forming, section rolling, crank press check, roll crown, extrusion yield, tube drawing, oil in sintered bearings.
Oblique cutting, broach teeth, centreless rounding, flame cutting oxygen, rest pads, magnetic chucks, box blanks, flanging force, bulging,
Hill 48, tube springback, roll forming, levelling, can extrusion, Heckel curve, carbon equivalent, thin wall filling, Ac1 and Ac3, tempered
hardness, nitriding time, roughness shapes.
Hobbing chips, thread rolling force, deep hole coolant, beam focus, holder seat at speed, fine blanking, sheared edges, hot flow stress, hot
rolling, forward extrusion, carbon potential, press brake and clamping times, drill point geometry, flash land,
pouring time, soaking and ageing times.

</details>

<details>
<summary><b>⛏️ Conveyors</b> · 150 open, 7 hosted, more being added</summary>

<br>

| Group | Open | Hosted |
| --- | ---: | ---: |
| [Bulk flow and conveyor capacity planning](https://calcbasis.com/calculations/mechanical/bulk-handling-basics/) | 6 | 1 |
| [Belt conveyor capacity, resistance and power](https://calcbasis.com/calculations/mechanical/belt-conveyor-power/) | 11 | – |
| [Belt conveyor tensions](https://calcbasis.com/calculations/mechanical/belt-conveyor-tension/) | 3 | 1 |
| [Belt conveyor starting, stopping and vertical curves](https://calcbasis.com/calculations/mechanical/belt-conveyor-motion/) | 13 | 1 |
| [Belt conveyor parts and transfer points](https://calcbasis.com/calculations/mechanical/belt-conveyor-parts/) | 21 | 1 |
| [Screw conveyors](https://calcbasis.com/calculations/mechanical/screw-conveyors/) | 8 | – |
| [Flight conveyors, apron conveyors and bucket elevators](https://calcbasis.com/calculations/mechanical/chain-conveyors-elevators/) | 15 | 1 |
| [Roller conveyors](https://calcbasis.com/calculations/mechanical/roller-conveyors/) | 8 | – |
| [Modular belts and flat top chains](https://calcbasis.com/calculations/mechanical/modular-belts-chains/) | 5 | – |
| [Conveyor supports, galleries and safety](https://calcbasis.com/calculations/mechanical/conveyor-structures/) | 8 | – |
| [Light belts for unit goods and bulk goods](https://calcbasis.com/calculations/mechanical/light-belt-conveyors/) | 6 | – |
| [Stackers and reclaimers](https://calcbasis.com/calculations/mechanical/stockyard-machines/) | 3 | 1 |
| [Flow and handling of unit loads](https://calcbasis.com/calculations/mechanical/unit-load-flow/) | 12 | – |
| [Chutes and stockpiles](https://calcbasis.com/calculations/mechanical/chutes-stockpiles/) | 8 | – |
| [Vibrating conveyors and feeders](https://calcbasis.com/calculations/mechanical/vibrating-conveyors-feeders/) | 15 | – |
| [Pneumatic conveying](https://calcbasis.com/calculations/mechanical/pneumatic-conveying/) | 8 | 1 |

Flow, load per metre and transit time of bulk material, the design flow from the yearly tonnage. Belt conveyors: cross
section and capacity of flat and troughed belts, belt width for a flow and lump size, highest belt speed, resistance and
drive force after the method of ISO 5048, loading point, pulleys, tilted idlers, skirts and cleaners, motor power uphill
and downhill, belt tensions against slip and sag, belt strength, and the discharge trajectory. Moving masses, starting and
coasting times, brakes and holdbacks, grip of the material, vertical curves, transitions, idler loads and take-up weights.
Screw conveyors: capacity, flight blanks, sag and thermal growth. Flight and apron conveyors: capacity, lump size, chain
pull. Bucket elevators: capacity, tension, power, holdback and discharge.
Roller conveyors and unit loads: roller spacing and bending, gravity slopes, bends, throughput, gaps, merging, sorting,
accumulation, transfers and stops.
Chutes, stockpiles and feeders: sliding speed in a chute, corner lines, blocking, size and live capacity of piles, vibrating
conveyors, rotary valves, belt feeders and the load of a hopper on them. Pneumatic conveying: air flow, saltation speed,
pressure drop, stepped pipes and blow tanks. Modular plastic belts and flat top chains: pull, strength, shafts, sag and
curves. Belt parts: idler speed, impact of lumps, pulley face and pressure, splices, belt rolls and belt length. Two drive
pulleys, start ramps, belt waves, pipe and side wall belts. Stringers, head frames, gallery loads, wind and pull cords.
Pulley shafts, take-up screws and winches, belt scales, metal detectors and belts that run back.
Spiral chutes, knife edges, overhead carriers, screw shafts, tube chains, apron pans and drives of vibrating conveyors.
Curved chutes, pallet rollers, overhead chains and tracks, scraper chains, spiral elevators, table and venturi feeders, and conveyor stands.
Horizontal curves, impact plates and the end discs of pulleys.

</details>

The full list, with every input, output, limit, source and verification case, is in the
[capability catalog](CATALOG.md) ([`catalog.json`](catalog.json) for programs). Closed-source calculations are
listed there too, with a summary of their methods, and their pages on calcbasis.com show the formulas, sources and a worked case. When run, they return the same audit trail as the open ones.

## What a result looks like

Ask for the preload of an M12 bolt tightened to 80 N·m with friction 0.12 under the thread and the head:

```python
import calcbasis_mechanical  # registers the mechanical calculations
from calcbasis import api

result = api.run_calculation(
    "mechanical/B-02-long",
    {
        "nominal_diameter": {"value": 12, "unit": "mm"},
        "thread_friction": 0.12,
        "bearing_friction": 0.12,
        "bearing_outer_diameter": "18 mm",
        "hole_diameter": "13.5 mm",
        "torque": "80 N*m",
    },
    output_units={"preload": "kN"},
)
```

The answer (shortened) is not just a number:

```jsonc
{
  "status": "ok",
  "calculation": { "id": "mechanical/B-02-long", "version": "1.0.0", "tier": "open",
                   "review_status": "community_verification" },
  "results": {
    "preload":               { "value": 40.48, "unit": "kN",  "symbol": "F" },
    "equivalent_nut_factor": { "value": 0.165, "unit": "1",   "symbol": "K" },
    "thread_torque":         { "value": 41.74, "unit": "N*m", "symbol": "M_th",
                               "description": "... pass it to mechanical/B-05 for the as-tightened equivalent stress." }
  },
  "intermediates": { "torque_pitch": "11.28 N*m", "torque_thread_friction": "30.47 N*m",
                     "torque_bearing_friction": "38.26 N*m" },
  "defaults_used": [{ "param": "pitch", "value": 1.75, "unit": "mm",
                      "reason": "ISO 261 coarse pitch for M12; used because no pitch was given. ..." }],
  "formulas": ["T = F · [ P / (2π) + μ_th · d2 / (2 · cos 30°) + μ_b · D_km / 2 ]", "..."],
  "assumptions": ["ISO metric thread, 60° flank angle (half angle 30°).",
                  "Friction varies from joint to joint, so the preload actually reached by torque control scatters widely ..."],
  "warnings": [],
  "sources": [{ "title": "N. Motosh, Development of Design Charts for Bolts Preloaded up to the Plastic Range, ...",
                "license_status": "method_cited" }, "..."],
  "result_hash": "sha256:32c1b367…"
}
```

Leave a unit off and the engine refuses instead of guessing:

```jsonc
// api.run_calculation("mechanical/B-01", {"nominal_diameter": 12})
{
  "status": "error",
  "error": {
    "code": "missing_unit",
    "message": "Input \"nominal_diameter\" has no unit. Every dimensioned input must carry a unit.",
    "hint": "Write it as {\"value\": 12, \"unit\": \"mm\"} or \"12 mm\" (any compatible unit is accepted)."
  }
}
```

Longer sessions, where an agent chains several calculations (a preloaded bolt in a tapped housing, a bracket
welded on three sides), are in the [worked examples](docs/examples.md).

## Connect an AI agent

The hosted endpoint is a **free public beta** without sign-in:

```text
https://mcp.calcbasis.com/mcp
```

| Client | How |
| --- | --- |
| **Claude Code** | `claude mcp add --transport http calcbasis https://mcp.calcbasis.com/mcp` |
| **Claude** (claude.ai, desktop) | Settings → Connectors → add a custom connector with the endpoint above |
| **Any other MCP client** | Add a remote server of type Streamable HTTP with the endpoint above |

Then try a prompt such as *"Using CalcBasis, what tightening torque gives 38 kN preload in an M12 bolt with
thread and head friction 0.12?"* More prompts, and what to watch for in the answers, are in the
[quick start](docs/quickstart.md).

### MCP tools

| Tool | Purpose |
| --- | --- |
| `search_calculations` | Find calculations by keyword, in English or Chinese |
| `describe_calculation` | Inputs, units, ranges, defaults, assumptions, limits and sources of one calculation |
| `run_calculation` | Run a calculation and get the structured, auditable result |
| `convert_units` | Unit conversion with a dimension check |
| `report_issue` | Report a wrong result, formula, source or limit to the maintainers as a public issue |
| `ping` | Health check; states the catalog served and the limits in force |

**Limits of the beta.** Callers are told apart by network address: 100 calculations and 1,000 tool calls per
address per UTC day, plus per-minute limits. Inputs and results are not stored; calls are counted per tool and
calculation, without addresses. Details: [docs/operations.md](docs/operations.md).

## Run it locally

Requires Python 3.11+. The engine and the open calculations are on PyPI, in beta:
[`calcbasis`](https://pypi.org/project/calcbasis/) and
[`calcbasis-mechanical`](https://pypi.org/project/calcbasis-mechanical/).

```bash
pip install "calcbasis[mcp]" calcbasis-mechanical
```

<a id="run-it-locally-stdio"></a>

### Local MCP server (stdio)

The same six tools are available as a local MCP server over stdio. Nothing leaves your machine: no network
access, no account, no metering. Locally, `report_issue` only returns a link to a pre-filled issue.

With [uv](https://docs.astral.sh/uv/) this configuration is enough, without installing anything first:

```json
{
  "mcpServers": {
    "calcbasis": {
      "command": "uvx",
      "args": ["--from", "calcbasis[mcp]", "--with", "calcbasis-mechanical", "calcbasis-mcp"]
    }
  }
}
```

After `pip install`, the command is `calcbasis-mcp` without arguments. The first start takes longer than later ones.

The local server runs the 5,861 open calculations. The closed-source ones are only in the hosted service.

### From source

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/CalcBasis/calcbasis.git
cd calcbasis
uv sync
uv run pytest                                                                  # unit tests + all verification cases
uv run pytest -n auto --dist worksteal                                         # the same tests on all processors, as in CI
uv run python -m calcbasis.validation validation --pack calcbasis_mechanical   # verification report
```

To use a checkout as the MCP server, set `command` to `uv` and `args` to
`["run", "--directory", "/path/to/calcbasis", "calcbasis-mcp"]`. How releases are made:
[docs/release.md](docs/release.md).

### Host your own

The hosted service is two Cloudflare Workers; [docs/deploy.md](docs/deploy.md) shows how to run your own
copy.

## How it is built

```mermaid
flowchart LR
    A["AI agent<br/>(Claude, any MCP client)"] -- "MCP · Streamable HTTP" --> G["Gateway Worker<br/>TypeScript<br/>limits · usage counts · report_issue"]
    G -- "Service Binding" --> E["Engine Worker<br/>Python"]
    E --> C["calcbasis<br/>core engine"]
    C --> M["calcbasis-mechanical<br/>open pack · AGPL"]
    C --> P["closed pack<br/>hosted only"]
    L["Local MCP client"] -- "stdio" --> S["calcbasis-mcp"] --> C
```

- **`calcbasis`** (core) does everything common to all calculations: units (with dimension checks), input
  validation, defaults with reasons, applicability checks, provenance, versions, the `result_hash`, search,
  the catalog and the verification runner. Plain Python, no cloud dependencies.
- **`calcbasis-mechanical`** (open pack) holds the calculations, organised by subject: `threaded`, `welds`,
  `piping`, `vessels`, `steel`, `loads`.
- **Closed pack.** A private package registers the closed-source calculations into the same engine, under the
  same rules. Their code is not published, but every result still returns its formulas, sources, intermediate
  values and warnings, and they are listed in the public catalog.
- **Workers.** The gateway speaks MCP (revision 2026-07-28, and the 2025 revisions for older clients), applies
  the beta limits and files reports; the engine runs the Python packages in a Cloudflare Python Worker.
- **Website.** [calcbasis.com](https://calcbasis.com) is a static Astro site generated from `catalog.json`:
  one page per calculation, with formulas, limits, sources and a worked case.

## How results are kept honest

- **Verification is mandatory.** A calculation needs at least three cases, including a boundary case and a
  reject case, and a case from published literature before release. Expected values must come from outside
  the implementation: a publication, a hand calculation or another implementation. See
  [validation/README.md](validation/README.md).
- **No coefficients from memory.** Code coefficients and tables are checked against a readable source before
  they are merged, and items that were once written from memory are being re-checked against the text.
- **Versioned changes, enforced by CI.** `catalog.lock.json` stores a fingerprint of every calculation's
  definition. If the fingerprint changes and the version does not, CI fails. Every version has an entry in
  [CHANGELOG.md](CHANGELOG.md) with what changed, why, and the effect on results.
- **Public errata.** Confirmed errors are listed in [ERRATA.md](ERRATA.md) with the affected versions and the
  size and direction of the error. A result computed with an affected version can be identified by its
  version and `result_hash`.
- **Reports from agents.** An agent that finds a suspicious result can file it with `report_issue`. Reports name
  the calculation, its version and the `result_hash`; the inputs are attached only if the user agrees. Several
  of the errata above were found this way. See [docs/reporting-problems.md](docs/reporting-problems.md).
- **Review status is explicit.** Each result says whether the calculation has had a formal engineering review.
  Today all are `community_verification`: verified by their cases and by reports, not signed off.

## Tell us what is wrong or missing

Tests catch many mistakes, but not all of them. An engineer who compares a result with a textbook, a spreadsheet
or a finished job sees things that tests do not. That is the help this project needs most.

| What you noticed | What to do |
| --- | --- |
| **A result looks wrong**: the number, the formula, the source or a limit | [Report a wrong result](https://github.com/CalcBasis/calcbasis/issues/new?template=calculation-error.yml) |
| **A calculation is missing** | [Ask for it](https://github.com/CalcBasis/calcbasis/issues/new?template=missing-calculation.yml). Requests help decide what gets built next. |
| **Something is hard to use**, or you have a question | [Tell us or ask](https://github.com/CalcBasis/calcbasis/issues/new?template=feedback.yml) |
| **You are working with an agent** | Say: *"That result looks wrong. Report it to CalcBasis."* No GitHub account needed, and your inputs are attached only if you agree. |

You do not have to be sure, and a rough "I expected about 40" is enough to start. Every report is checked against
the source. A confirmed error is fixed, gets a new verification case so that it does not come back, and goes into
the [public errata](ERRATA.md) with credit to you if you want it.

Good things to try: a worked example from your textbook, the same case in two design codes, values right at the
edge of a limit, and inputs that make no sense and should be refused.

## Repository layout

| Path | What |
| --- | --- |
| [`packages/calcbasis`](packages/calcbasis) | Core engine: units, validation, applicability checks, provenance, versions, `result_hash`, search, catalog, MCP server (stdio), verification runner |
| [`packages/calcbasis-mechanical`](packages/calcbasis-mechanical) | Open domain pack: `threaded`, `welds`, `piping`, `vessels`, `steel`, `loads`, plus the change history (`changes.py`) and Chinese names |
| [`validation/`](validation) | Verification cases (YAML), one file per calculation |
| [`workers/gateway`](workers/gateway) | Cloudflare TypeScript Worker: the MCP server, limits, usage counts, `report_issue` |
| [`workers/engine`](workers/engine) | Cloudflare Python Worker that hosts the engine |
| [`site/`](site) | The calcbasis.com website (Astro) |
| [`docs/`](docs) | [Quick start](docs/quickstart.md), [worked examples](docs/examples.md), [deployment](docs/deploy.md), [operations](docs/operations.md), [reporting problems](docs/reporting-problems.md), [catalog schema](docs/catalog-schema.md) |
| [`CATALOG.md`](CATALOG.md) · [`catalog.json`](catalog.json) | The capability catalog, generated from the code |
| [`CHANGELOG.md`](CHANGELOG.md) · [`ERRATA.md`](ERRATA.md) | Every change to every calculation; every confirmed error |
| [`server.json`](server.json) | Entry for the MCP Registry |

## Contributing

Reports are the contribution that helps most, see [above](#tell-us-what-is-wrong-or-missing). They need no
paperwork.

To change or add a calculation, bring verification cases, cited sources, a reason for every default, a declared
applicability range and a changelog entry. Standards are cited and restated in our own words; their text and
tables are never copied. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Code
contributors sign the [CLA](CLA.md) (a draft, not yet reviewed by a lawyer).

## Open core and license

| | |
| --- | --- |
| **Open core** | The engine and the open pack are licensed under the [GNU Affero General Public License v3.0](LICENSE) or later. |
| **Self-hosting** | Free, forever. |
| **Hosted service** | Free during the public beta. Later: a generous monthly free allowance per account, usage-based billing beyond it. |
| **Closed calculations** | About 8 % of the catalog (advanced and table-driven checks) is offered only through the hosted service; each result still returns its formulas, sources and intermediate values. |
| **Commercial license** | Planned, for organisations that cannot use AGPL software. |

<div align="center">
<br>
<sub>CalcBasis · <a href="https://calcbasis.com">calcbasis.com</a> · AGPL-3.0</sub>
</div>
