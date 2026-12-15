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
    ],
    "mechanical/B-56": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 39},
    ],
    "mechanical/B-57": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 35},
    ],
    "mechanical/B-58": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 41},
    ],
    "mechanical/B-59": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 41},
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
    ],
    "mechanical/W-17": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release.", "pr": 29},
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
    ],
    "mechanical/B-34": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/B-35": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-08": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-09": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-30": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-31": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-32": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-33": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-34": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-35": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-36": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-37": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-38": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
    "mechanical/W-39": [
        {"version": "1.0.0", "date": "2026-12-15", "kind": "added", "summary": "First release."},
    ],
}  # fmt: skip
