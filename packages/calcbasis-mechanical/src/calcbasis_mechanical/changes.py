"""Change history of the calculations in this pack (read by calcbasis.catalog as CATALOG_CHANGES).

One list per calculation, oldest entry first. Every change to a formula, a default, a limit or a result
needs an entry here and a new version of the calculation; see calcbasis.changelog for the fields and the
kinds. The history is published in catalog.json and CHANGELOG.md.
"""

CATALOG_CHANGES = {
    "mechanical/B-01": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 3},
    ],
    "mechanical/B-02-long": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 3},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "maintenance", "summary": "The torque lever arms moved into a shared helper so that other calculations can reuse them.", "pr": 6},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 11},
    ],
    "mechanical/B-02-short": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 3},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 11},
    ],
    "mechanical/B-03": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 6},
    ],
    "mechanical/B-05": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 3},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 11},
    ],
    "mechanical/B-07": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 6},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 11},
    ],
    "mechanical/B-10": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 14},
    ],
    "mechanical/B-11": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release in the open-source engine. The calculation was on the hosted service as a closed-source one since 2026-12-14; the dimension table is data and is now public.", "pr": 36},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "Data review: pitch, head, nut, bearing diameter, washer and medium clearance hole "
            "dimensions compared with published supplier tables. No value changed.",
            "pr": 46,
        },
    ],
    "mechanical/B-12": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 14},
    ],
    "mechanical/B-15": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 20},
    ],
    "mechanical/B-16": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 20},
    ],
    "mechanical/B-17": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 20},
    ],
    "mechanical/B-18": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 20},
    ],
    "mechanical/B-19": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 22},
        {
            "version": "1.1.0",
            "date": "2026-12-15",
            "kind": "change",
            "summary": "The slip resistance is now reduced for the tension in the bolt: "
            "F_s,Rd = k_s · n_f · μ · (F_p,C − 0.8 · F_t,Ed) / γ_M3.",
            "reason": "With slip_factor and tension_force both given, the slip resistance was returned for a bolt "
            "without tension, which is too high. The limitation said so, but the number could be read as valid "
            "for the forces given.",
            "effect_on_results": "slip_resistance is lower when tension_force is given, by the share "
            "0.8 · F_t,Ed / F_p,C; it is zero, with a warning, when the tension reaches F_p,C / 0.8. Unchanged "
            "without tension_force. Shear and tension resistances are unchanged.",
            "pr": 101,
        },
    ],
    "mechanical/B-20": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 20},
    ],
    "mechanical/B-21": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 22},
    ],
    "mechanical/B-22": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 25},
    ],
    "mechanical/B-23": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 25},
    ],
    "mechanical/B-24": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 25},
    ],
    "mechanical/B-25": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 26},
    ],
    "mechanical/B-26": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 26},
    ],
    "mechanical/B-27": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 26},
    ],
    "mechanical/B-28": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 28},
    ],
    "mechanical/B-29": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 28},
    ],
    "mechanical/B-50": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 30},
    ],
    "mechanical/B-51": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 30},
    ],
    "mechanical/B-52": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 31},
    ],
    "mechanical/B-53": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 31},
    ],
    "mechanical/B-54": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 33},
    ],
    "mechanical/B-55": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 40},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "Data review: steel, bolt and bearing strengths and slip coefficients compared with a "
            "published scan of GB 50017-2017. No value changed.",
            "pr": 46,
        },
    ],
    "mechanical/B-56": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 39},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "Data review: class 9.8 and all other classes compared with a second supplier summary "
            "of ISO 898-1. No value changed.",
            "pr": 46,
        },
    ],
    "mechanical/B-57": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 35},
        {
            "version": "1.0.1",
            "date": "2026-12-15",
            "kind": "correction",
            "summary": "Pitch diameter tolerance of internal threads in grades 4, 5, 7 and 8 now uses the "
            "multiples the standard gives: 0.85, 1.06, 1.7 and 2.12 times T_d2(6).",
            "reason": "The grade ratios of the external thread (0.63, 0.8, 1.25, 1.6) had been applied to the "
            "grade 6 value 1.32 · T_d2(6). The standard states the internal multiples directly, and they are "
            "slightly larger.",
            "effect_on_results": "T_D2 and the upper pitch diameter limit of internal threads grow by about 2 % "
            "in grades 4 and 5, 3 % in grade 7 and 0.4 % in grade 8 (a few micrometres). Grade 6 and all external "
            "threads are unchanged.",
            "erratum": "E-0005",
            "pr": 101,
            "reported_by": "Found in our own review against published ISO 965-1 table values",
        },
    ],
    "mechanical/B-58": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 41},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "Data review: all 18 guide values compared with the public eAssistant handbook. No "
            "value changed.",
            "pr": 46,
        },
    ],
    "mechanical/B-59": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 41},
        {
            "version": "1.0.1",
            "date": "2026-12-15",
            "kind": "correction",
            "summary": "Nine values of the joint types SV 4, SV 5 and SV 6 corrected after the whole table was "
            "compared with the one published in the FVA-Workbench help.",
            "reason": "The first release was entered from memory. For l_A/h of 0.2 and above, some values of "
            "SV 4 to SV 6 differed from the published table by up to 0.04.",
            "effect_on_results": "SV 1 to SV 3 unchanged. SV 4 to SV 6 change only for l_A/h above 0.1: n moves "
            "by at most 0.04 (for example SV 6 at l_A/h 0.2, a_k/h 0.3: 0.11 instead of 0.07; SV 4 at l_A/h "
            "0.2, a_k/h 0: 0.23 instead of 0.25).",
            "erratum": "E-0002",
            "pr": 46,
        },
    ],
    "mechanical/B-100": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 113},
    ],
    "mechanical/B-101": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 113},
        {
            "version": "1.0.1",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "Socket depth t and key size s for M14 to M64 compared with a second public table; the "
            "one-source warning is removed. No value changed.",
            "pr": 118,
        },
    ],
    "mechanical/B-102": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 118},
    ],
    "mechanical/B-103": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 113},
        {
            "version": "1.0.1",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "A4-100 strengths confirmed with a second public source. The A-100 warning now says "
            "only the elongation factor rests on one source. No value changed.",
            "pr": 118,
        },
    ],
    "mechanical/B-104": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 113},
        {
            "version": "1.0.1",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "All SAE J429 rows compared with a second public table; the not-compared warning is "
            "removed. New warning: grade 2 values for diameters up to 3/4 in apply only to bolts up to 6 in long.",
            "pr": 118,
        },
    ],
    "mechanical/B-200": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 116},
    ],
    "mechanical/B-201": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 116},
    ],
    "mechanical/B-202": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 116},
    ],
    "mechanical/B-401": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 114},
    ],
    "mechanical/B-402": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 114},
    ],
    "mechanical/B-403": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 114},
        {
            "version": "1.1.0",
            "date": "2026-12-15",
            "kind": "change",
            "summary": "Steel not exposed to weather or corrosion no longer gets maximum pitches for members in "
            "tension; EN 1993-1-8 table 3.3 gives those only for exposed steel (footnote 1).",
            "reason": "Footnote 1 of the table limits the tension pitches to steel exposed to weather or other "
            "corrosive influences; they had been given for all steel.",
            "effect_on_results": "For protected steel the outputs max_pitch_tension_outer and "
            "max_pitch_tension_inner are no longer returned. All other outputs unchanged.",
            "pr": 118,
        },
    ],
    "mechanical/B-404": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 114},
    ],
    "mechanical/B-500": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 118},
    ],
    "mechanical/B-600": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 115},
    ],
    "mechanical/B-601": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 115},
    ],
    "mechanical/B-700": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 107},
    ],
    "mechanical/B-701": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 107},
    ],
    "mechanical/B-702": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 107},
    ],
    "mechanical/B-703": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 107},
    ],
    "mechanical/B-704": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 107},
    ],
    "mechanical/B-705": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 107},
    ],
    "mechanical/B-706": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 107},
    ],
    "mechanical/W-01": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 6},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 19},
    ],
    "mechanical/W-02": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 6},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 11},
    ],
    "mechanical/W-03": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 6},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "maintenance", "summary": "The stress evaluation became a reusable function, used by mechanical/W-06 to size the weld.", "pr": 7},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 11},
    ],
    "mechanical/W-04": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 7},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 11},
    ],
    "mechanical/W-05": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 7},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 11},
    ],
    "mechanical/W-06": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 7},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 19},
    ],
    "mechanical/W-07": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 7},
        {"version": "1.0.0", "date": "2026-12-14", "kind": "verification", "summary": "Added a verification case from a published source.", "pr": 11},
    ],
    "mechanical/W-10": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 21},
    ],
    "mechanical/W-11": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 21},
    ],
    "mechanical/W-12": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 21},
    ],
    "mechanical/W-13": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 29},
    ],
    "mechanical/W-14": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 21},
    ],
    "mechanical/W-15": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 21},
    ],
    "mechanical/W-16": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 28},
        {
            "version": "1.0.1",
            "date": "2026-12-15",
            "kind": "change",
            "summary": "New warning long_weld when the effective length is more than 60 leg sizes.",
            "reason": "GB 50017 reduces the strength of long side fillet welds in lap joints. The calculation "
            "does not apply that reduction and did not say so in the result.",
            "effect_on_results": "Numbers unchanged. Results for welds longer than 60 leg sizes now carry a "
            "warning.",
            "pr": 48,
        },
    ],
    "mechanical/W-17": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 29},
        {
            "version": "1.1.0",
            "date": "2026-12-15",
            "kind": "correction",
            "summary": "Shear and torsion are now added before they are combined with the normal component: "
            "f = √((f_F + f_M)² + (f_V + f_T)²).",
            "reason": "The first release combined shear and torsion as if they were always at right angles. "
            "That holds only at the point of largest bending. A quarter turn away the shear force is parallel "
            "to the torsional force, so with shear and torsion together the old result was too low.",
            "effect_on_results": "Unchanged when shear or torsion is zero. With both, the force per unit length "
            "rises: by up to 41 % for shear with torsion alone (equal parts), by about 5 % in the published "
            "example with all four loads (309.6 to 324.9 N/mm). Throat stress, utilization and required size "
            "scale the same way.",
            "erratum": "E-0003",
            "pr": 48,
        },
    ],
    "mechanical/W-18": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 29},
    ],
    "mechanical/W-19": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 32},
    ],
    "mechanical/W-20": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 32},
    ],
    "mechanical/W-21": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 32},
    ],
    "mechanical/W-22": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 33},
    ],
    "mechanical/W-23": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 43},
        {
            "version": "1.1.0",
            "date": "2026-12-15",
            "kind": "correction",
            "summary": "Two entries corrected after every class was compared with a public copy of IIW-1823-07 "
            "(2008): unwelded rolled material now returns S-N slope 5, and the class 125 for automatic "
            "longitudinal welds is limited to full penetration K-butt welds, hollow-section seam welds and "
            "butt welds ground flush. New details fillet_longitudinal_automatic and "
            "butt_longitudinal_as_welded (both FAT 112). Descriptions now state the misalignment and "
            "reinforcement limits that go with each class.",
            "reason": "The first release was entered from memory. The review found that the slope of detail "
            "111 is 5, not 3, and that an automatic longitudinal fillet weld or an as-welded longitudinal butt "
            "weld is FAT 112, not 125. The condition of the shop butt weld (FAT 90) is a reinforcement below "
            "0.1 times the thickness, not a toe angle.",
            "effect_on_results": "base_metal_rolled: sn_slope 5 instead of 3 (FAT unchanged), plus a new "
            "warning. A caller who chose butt_longitudinal_automatic for an automatic fillet weld got FAT 125 "
            "and should use fillet_longitudinal_automatic, FAT 112 (about 10 % lower stress range, about 28 % "
            "shorter life). All other classes are unchanged.",
            "erratum": "E-0001",
            "pr": 44,
        },
    ],
    "mechanical/W-24": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 35},
    ],
    "mechanical/W-25": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 35},
    ],
    "mechanical/W-26": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 35},
    ],
    "mechanical/W-27": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 48},
    ],
    "mechanical/W-100": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 111},
    ],
    "mechanical/W-101": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 111},
    ],
    "mechanical/W-200": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 111},
    ],
    "mechanical/W-400": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 111},
    ],
    "mechanical/W-604": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 112},
        {
            "version": "1.0.1",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "All classes compared with a published offshore-rules table of BS 7608 curves; the "
            "not-compared warning is removed. No value changed.",
            "pr": 118,
        },
    ],
    "mechanical/W-605": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 112},
        {
            "version": "1.0.1",
            "date": "2026-12-15",
            "kind": "correction",
            "summary": "In free corrosion the thickness exponent k of curves C and C1 is now 0.15. All other "
            "curve constants were compared with DNVGL-RP-C203 (2016) and are unchanged; the not-compared warning "
            "is removed.",
            "reason": "The exponents for air (0.05 for C, 0.10 for C1) had been used in free corrosion too. "
            "The free corrosion table of the 2016 edition gives 0.15 for both.",
            "effect_on_results": "Only free corrosion with curve C or C1 and t above the reference thickness: "
            "the thickness factor grows, for a 50 mm plate from 1.035 to 1.110 (C) and from 1.072 to 1.110 (C1), "
            "so the allowed stress range was up to 7 % too high. Air, cathodic protection and other curves "
            "unchanged.",
            "erratum": "E-0006",
            "pr": 118,
            "reported_by": "Found in our own review against DNVGL-RP-C203 (2016)",
        },
    ],
    "mechanical/W-606": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 112},
    ],
    "mechanical/W-700": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 111},
    ],
    "mechanical/W-800": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 111},
    ],
    # Closed-source calculations on the hosted service: history as published by the closed pack.
    "mechanical/B-04": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-06": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-08": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-09": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-13": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-14": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-30": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-31": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-32": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-33": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
        {"version": "1.0.0", "date": "2026-12-15", "kind": "verification", "summary": "Formula review: effective seating width, gasket reaction diameter, the bolt loads W_m1 and W_m2, the required bolt area and the flange design bolt load compared with a published worked calculation to ASME VIII-1 Appendix 2. No value changed."},
    ],
    "mechanical/B-34": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-35": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/B-300': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/B-400': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/B-800': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/B-801': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/B-950': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-08": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
        {"version": "1.0.0", "date": "2026-12-15", "kind": "verification", "summary": "Constants review: slopes 3 and 5, knee points at 10⁷ and 10⁸ cycles, slope 22 beyond the knee, the 25 mm reference thickness and the limit of 1.5·f_y on the nominal stress range compared with the public text of the IIW recommendations (IIW-1823-07). No value changed."},
    ],
    "mechanical/W-09": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-30": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-31": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
        {"version": "1.0.1", "date": "2026-12-15", "kind": "correction", "summary": "The optional validity check against the yield strength now uses the limit for hot-spot stress, 2·f_y, and says so.", "reason": "The check was taken over from the nominal stress method and warned above 1.5·f_y, the limit for nominal stress, with a message that spoke of nominal stress.", "effect_on_results": "No numerical result changes. With yield_strength given, hot-spot stress ranges between 1.5·f_y and 2·f_y no longer raise the warning stress_range_exceeds_elastic_limit.", "erratum": "E-0004", "reported_by": "Found in our own review"},
        {"version": "1.0.1", "date": "2026-12-15", "kind": "verification", "summary": "Constants review: the five extrapolation schemes and the hot-spot classes FAT 100 and FAT 90 re-derived and checked. Two cases added for the yield strength limit."},
    ],
    "mechanical/W-32": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-33": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
        {"version": "1.0.0", "date": "2026-12-15", "kind": "verification", "summary": "Constants review: the enhancement factor f(R) for stress-relieved and for thin simple components compared with the public text of the IIW recommendations (IIW-1823-07). No value changed."},
    ],
    "mechanical/W-34": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
        {"version": "1.0.0", "date": "2026-12-15", "kind": "verification", "summary": "Constants review: FAT 225 (steel) and FAT 71 (aluminium) for a 1 mm reference radius and the minimum of 1.6 times the hot-spot stress compared with the public text of the IIW recommendations (IIW-1823-07). No value changed."},
    ],
    "mechanical/W-35": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-36": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
        {"version": "1.0.0", "date": "2026-12-15", "kind": "verification", "summary": "Constants review: the constants C_f and thresholds F_TH of categories A to E′ compared with a published AISC fatigue primer. No value changed. Category F was not found in a public source."},
    ],
    "mechanical/W-37": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
        {"version": "1.0.0", "date": "2026-12-15", "kind": "verification", "summary": "Constants review: the comparison values CV of the IIW interaction formula (1.0 proportional, 0.5 non-proportional for steel, 1.0 for aluminium) and the Eurocode exponents 3 and 5 compared with a published review paper. No value changed."},
    ],
    "mechanical/W-38": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-39": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/W-600': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/W-601': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/W-602': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/W-603': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/W-660': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-323': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-426': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-508': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
        {
            "version": "1.1.0",
            "date": "2026-12-16",
            "kind": "change",
            "summary": "vapour_head now defaults to −10.1 m (cold water at sea level) instead of no limit.",
            "reason": "Without vapour_head the head could fall without limit: a reported case returned a "
            "lowest pressure of −1906 kPa gauge with column_separation = 0, which is not physical and could be "
            "read as no column separation.",
            "effect_on_results": "Cases run without vapour_head whose lowest head fell below −10.1 m now form "
            "vapour cavities: the lowest head is held at −10.1 m, column_separation is 1, and the peak after "
            "the cavities collapse can differ. Cases that stay above −10.1 m, and cases that gave vapour_head, "
            "are unchanged.",
            "issue": 157,
            "reported_by": "AI agent via report_issue",
        },
    ],
    'mechanical/P-904': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-237': [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-509': [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-216': [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-625': [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-710': [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-720': [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release."},
    ],
    'mechanical/P-721': [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release."},
    ],
    'mechanical/W-900': [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/P-101": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 47},
        {
            "version": "1.1.0",
            "date": "2026-12-16",
            "kind": "change",
            "summary": "Schedule 10 added for NPS 1/8 to 12 (it was only listed from NPS 14).",
            "reason": "A test of the hosted service found that the thin-wall schedule was missing for the "
            "common sizes, so wall selection jumped to schedule 40.",
            "effect_on_results": "Existing size and schedule combinations are unchanged. Schedule 10 for NPS "
            "1/8 to 12 is no longer refused.",
        },
    ],
    "mechanical/P-102": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 47},
    ],
    "mechanical/P-105": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 47},
    ],
    "mechanical/P-106": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 47},
    ],
    "mechanical/P-122": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 47},
    ],
    "mechanical/P-301": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 50},
    ],
    "mechanical/P-302": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 50},
    ],
    "mechanical/P-303": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 50},
    ],
    "mechanical/P-304": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 50},
    ],
    "mechanical/P-305": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 50},
    ],
    "mechanical/P-306": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 50},
    ],
    "mechanical/P-307": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 50},
    ],
    "mechanical/P-320": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 50},
    ],
    "mechanical/P-128": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 52},
    ],
    "mechanical/P-309": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 52},
    ],
    "mechanical/P-310": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 52},
    ],
    "mechanical/P-311": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 52},
    ],
    "mechanical/P-314": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 52},
    ],
    "mechanical/P-126": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 53},
        {
            "version": "1.1.0",
            "date": "2026-12-15",
            "kind": "correction",
            "summary": "The weld joint strength reduction factor W now depends on a required weld material "
            "group (carbon steel, Cr-Mo, CSEF normalized and tempered, CSEF with subcritical PWHT, austenitic "
            "stainless or nickel, autogenous welds in those, other) and is taken from the material rows of "
            "B31.3 Table 302.3.5.",
            "reason": "The first release applied one rule to every material: W = 1 up to 510 °C, then linear to "
            "0.5 at 815 °C. That is the general rule for other materials. The table starts the reduction for "
            "Cr-Mo at 427 °C and drops CSEF with subcritical PWHT to 0.5 at 510 °C, so for those materials the "
            "old W was too high. Carbon steel takes no reduction at all.",
            "effect_on_results": "Cr-Mo welds between 427 and 649 °C: W was 1.0 to 0.77 and is now 1.0 to 0.64 "
            "(at 510 °C 0.86 instead of 1.0, 14 % lower). CSEF with subcritical PWHT: 0.5 from 510 °C instead "
            "of 1.0 to 0.77. Austenitic stainless: the tabulated values, within 0.003 of the old line. Above the "
            "last tabulated temperature of a group the calculation now refuses. The new input is required.",
            "erratum": "E-0007",
            "pr": 120,
            "reported_by": "Found in our own review against a published reproduction of B31.3 Table 302.3.5",
        },
    ],
    "mechanical/P-201": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 53},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "The reason given for the default W = 1 now says that the weld strength reduction starts "
            "at 427 °C for Cr-Mo and 510 °C for austenitic stainless steel; results unchanged.",
            "pr": 120,
        },
        {
            "version": "1.1.0",
            "date": "2026-12-16",
            "kind": "change",
            "summary": "Schedule selection can now name schedule 10 for NPS 1/8 to 12, and the selection "
            "warning says that the table leaves out schedule 5 and walls without a schedule number.",
            "reason": "A test of the hosted service: for NPS 6 with a small required thickness the warning "
            "named schedule 40 as the lightest tabulated wall although the standard has thinner walls.",
            "effect_on_results": "selected_wall_thickness is lower where schedule 10 is thick enough. The "
            "required thicknesses are unchanged.",
        },
    ],
    "mechanical/P-202": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 53},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "The reason given for the default W = 1 now says that the weld strength reduction starts "
            "at 427 °C for Cr-Mo and 510 °C for austenitic stainless steel; results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-208": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 53},
    ],
    "mechanical/P-209": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 53},
    ],
    "mechanical/P-211": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 53},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "The reason given for the default W = 1 now says that the weld strength reduction starts "
            "at 427 °C for Cr-Mo and 510 °C for austenitic stainless steel; results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-217": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 53},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "The reason given for the default W = 1 now says that the weld strength reduction starts "
            "at 427 °C for Cr-Mo and 510 °C for austenitic stainless steel; results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-227": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 53},
    ],
    "mechanical/P-203": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 54},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "The reason given for the default W = 1 now says that the weld strength reduction starts "
            "at 427 °C for Cr-Mo and 510 °C for austenitic stainless steel; results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-204": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 54},
    ],
    "mechanical/P-205": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 54},
    ],
    "mechanical/P-337": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 55},
    ],
    "mechanical/P-338": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 55},
    ],
    "mechanical/P-339": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 55},
    ],
    "mechanical/P-401": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 56},
    ],
    "mechanical/P-404": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 56},
    ],
    "mechanical/P-405": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 56},
    ],
    "mechanical/P-408": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 56},
    ],
    "mechanical/P-430": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 56},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "The C values and units were checked against a published review of API RP 14E; they agree. Results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-501": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 57},
    ],
    "mechanical/P-502": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 57},
        {
            "version": "1.1.0",
            "date": "2026-12-16",
            "kind": "change",
            "summary": "New output peak_pressure_rapid_closure (operating pressure plus the full Joukowsky "
            "surge) and a warning when peak_pressure uses the reduced slow-closure estimate.",
            "reason": "A test of the hosted service: for a slow closure peak_pressure could be read as the "
            "full Joukowsky peak.",
            "effect_on_results": "Existing outputs are unchanged. One output and, for slow closure with an "
            "operating pressure, one warning are added.",
        },
    ],
    "mechanical/P-601": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-602": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-603": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-604": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-605": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-606": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-607": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-612": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-613": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-614": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 58},
    ],
    "mechanical/P-701": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 59},
    ],
    "mechanical/P-801": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 59},
    ],
    "mechanical/P-802": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 59},
    ],
    "mechanical/P-803": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 59},
    ],
    "mechanical/P-901": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 60},
    ],
    "mechanical/P-902": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 60},
    ],
    "mechanical/P-903": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 60},
    ],
    "mechanical/P-905": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 60},
    ],
    "mechanical/P-909": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 60},
    ],
    "mechanical/P-911": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 60},
    ],
    "mechanical/P-107": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 62},
    ],
    "mechanical/P-110": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 61},
    ],
    "mechanical/P-111": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 61},
    ],
    "mechanical/P-113": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 61},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "All 96 ratings of Classes 150 to 2500 were checked against a second published table (Emerson, ASME B16.34 ratings for WCB); they agree. Results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-702": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 61},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "The steel spans and the basis of the table were checked against a second published reproduction; they agree. Results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-308": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 63},
    ],
    "mechanical/P-322": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 63},
    ],
    "mechanical/P-324": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 63},
    ],
    "mechanical/P-335": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 63},
    ],
    "mechanical/P-340": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 63},
    ],
    "mechanical/P-503": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 64},
    ],
    "mechanical/P-504": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 64},
    ],
    "mechanical/P-505": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 64},
    ],
    "mechanical/P-406": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 65},
    ],
    "mechanical/P-409": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 66},
    ],
    "mechanical/P-423": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 66},
    ],
    "mechanical/P-424": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 66},
    ],
    "mechanical/P-220": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 67},
    ],
    "mechanical/P-231": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 67},
    ],
    "mechanical/P-232": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 67},
    ],
    "mechanical/P-321": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 68},
    ],
    "mechanical/P-341": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 68},
    ],
    "mechanical/P-342": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 68},
    ],
    "mechanical/P-228": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 69},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "The energy formula, TNT constant, 20 m/kg^(1/3) scaled distance and 8-diameter volume were checked against a published summary of ASME PCC-2; they agree. Results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-316": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 69},
    ],
    "mechanical/P-330": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 69},
    ],
    "mechanical/P-315": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 70},
    ],
    "mechanical/P-317": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 70},
    ],
    "mechanical/P-413": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 70},
    ],
    "mechanical/P-412": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 71},
    ],
    "mechanical/P-628": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 72},
    ],
    "mechanical/P-703": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 72},
    ],
    "mechanical/P-719": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 72},
    ],
    "mechanical/P-804": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 73},
    ],
    "mechanical/P-808": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 73},
    ],
    "mechanical/P-813": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 73},
    ],
    "mechanical/P-711": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 74},
    ],
    "mechanical/P-713": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 74},
    ],
    "mechanical/P-715": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 74},
    ],
    "mechanical/P-704": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 75},
    ],
    "mechanical/P-714": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 75},
    ],
    "mechanical/P-717": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 75},
    ],
    "mechanical/P-805": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 76},
    ],
    "mechanical/P-809": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 76},
    ],
    "mechanical/P-810": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 76},
    ],
    "mechanical/P-239": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 77},
    ],
    "mechanical/P-913": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 77},
    ],
    "mechanical/P-915": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 77},
    ],
    "mechanical/P-617": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 78},
    ],
    "mechanical/P-619": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 78},
    ],
    "mechanical/P-626": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 78},
    ],
    "mechanical/P-213": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 79},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "The reason given for the default W = 1 now says that the weld strength reduction starts "
            "at 427 °C for Cr-Mo and 510 °C for austenitic stainless steel; results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-705": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 79},
    ],
    "mechanical/P-708": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 79},
    ],
    "mechanical/P-908": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 80},
    ],
    "mechanical/P-910": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 80},
    ],
    "mechanical/P-914": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 80},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "Points to mechanical/P-918 for pipes with size changes and for headers; results unchanged.",
            "pr": 130,
        },
    ],
    "mechanical/P-214": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 81},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "The reason given for the default W = 1 now says that the weld strength reduction starts "
            "at 427 °C for Cr-Mo and 510 °C for austenitic stainless steel; results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-609": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 81},
    ],
    "mechanical/P-610": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 81},
    ],
    "mechanical/P-125": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 82},
    ],
    "mechanical/P-222": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 82},
    ],
    "mechanical/P-236": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 82},
    ],
    "mechanical/P-123": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 83},
    ],
    "mechanical/P-414": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 83},
    ],
    "mechanical/P-415": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 83},
    ],
    "mechanical/P-402": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 84},
    ],
    "mechanical/P-403": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 84},
    ],
    "mechanical/P-407": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 84},
    ],
    "mechanical/P-312": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 85},
    ],
    "mechanical/P-313": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 85},
    ],
    "mechanical/P-206": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 87},
    ],
    "mechanical/P-207": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 87},
    ],
    "mechanical/P-233": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 87},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "Related calculations now include mechanical/P-121 (dimensions from SDR); results unchanged.",
            "pr": 127,
        },
    ],
    "mechanical/P-108": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 89},
    ],
    "mechanical/P-124": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 89},
    ],
    "mechanical/P-229": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 89},
    ],
    "mechanical/P-112": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 90},
    ],
    "mechanical/P-225": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 90},
    ],
    "mechanical/P-906": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 90},
    ],
    "mechanical/P-127": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 91},
    ],
    "mechanical/P-328": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 91},
    ],
    "mechanical/P-907": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 91},
    ],
    "mechanical/P-622": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 92},
    ],
    "mechanical/P-916": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 92},
    ],
    "mechanical/P-103": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 93},
    ],
    "mechanical/P-104": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 93},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "verification",
            "summary": "The series 1 outside diameters were checked against a published excerpt of GB/T 17395-1998; they agree. Results unchanged.",
            "pr": 120,
        },
    ],
    "mechanical/P-325": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 94},
    ],
    "mechanical/P-331": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 94},
    ],
    "mechanical/P-807": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 94},
    ],
    "mechanical/P-344": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 95},
    ],
    "mechanical/P-345": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 95},
    ],
    "mechanical/P-506": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 95},
    ],
    "mechanical/P-420": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 96},
    ],
    "mechanical/P-616": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 96},
    ],
    "mechanical/P-629": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 96},
    ],
    "mechanical/P-230": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 98},
    ],
    "mechanical/P-326": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 98},
    ],
    "mechanical/P-419": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 99},
    ],
    "mechanical/P-815": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 99},
    ],
    "mechanical/P-431": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 100},
    ],
    "mechanical/P-709": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 100},
    ],
    "mechanical/P-812": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 100},
    ],
    "mechanical/P-429": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 102},
    ],
    "mechanical/P-707": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 102},
    ],
    "mechanical/P-425": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 104},
    ],
    "mechanical/P-332": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 105},
    ],
    "mechanical/P-318": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 108},
    ],
    "mechanical/P-327": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 109},
    ],
    "mechanical/P-421": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 109},
    ],
    "mechanical/P-334": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 110},
    ],
    "mechanical/P-417": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 110},
    ],
    "mechanical/P-410": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 122},
    ],
    "mechanical/P-411": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 122},
    ],
    "mechanical/P-427": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 125},
    ],
    "mechanical/P-121": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 126},
        {
            "version": "1.0.0",
            "date": "2026-12-15",
            "kind": "maintenance",
            "summary": "Points to mechanical/P-233 for temperature derating and the HDB method; results unchanged.",
            "pr": 127,
        },
    ],
    "mechanical/P-212": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 126},
    ],
    "mechanical/P-218": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 127},
    ],
    "mechanical/P-219": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 127},
    ],
    "mechanical/P-241": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 128},
    ],
    "mechanical/P-806": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 128},
    ],
    "mechanical/P-329": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 129},
    ],
    "mechanical/P-706": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 129},
    ],
    "mechanical/P-918": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 130},
    ],
    "mechanical/P-919": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 131},
    ],
    "mechanical/P-346": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 132},
    ],
    "mechanical/P-917": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 132},
    ],
    "mechanical/P-242": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 133},
    ],
    "mechanical/P-716": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 133},
    ],
    "mechanical/P-811": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 134},
    ],
    "mechanical/P-416": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 135},
    ],
    "mechanical/P-712": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 136},
    ],
    "mechanical/P-319": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 137},
    ],
    "mechanical/P-333": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 137},
    ],
    "mechanical/P-627": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 137},
    ],
    "mechanical/P-336": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 138},
    ],
    "mechanical/P-814": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 138},
    ],
    "mechanical/P-226": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 139},
    ],
    "mechanical/P-507": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 139},
    ],
    "mechanical/P-912": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 139},
    ],
    "mechanical/P-630": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 140},
    ],
    "mechanical/P-920": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 141},
    ],
    "mechanical/P-120": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 142},
    ],
    "mechanical/P-234": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 142},
    ],
    "mechanical/P-235": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 142},
    ],
    "mechanical/P-115": [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release.", "pr": 144},
    ],
    "mechanical/P-117": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 144},
    ],
    "mechanical/P-118": [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release.", "pr": 144},
    ],
    "mechanical/P-119": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 144},
    ],
    "mechanical/P-210": [
        {"version": "1.0.0", "date": "2026-12-16", "kind": "added", "summary": "First release.", "pr": 153},
    ],
}  # fmt: skip
