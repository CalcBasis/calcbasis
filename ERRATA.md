# Errata

Confirmed errors in released CalcBasis calculations, newest first. Every entry is permanent.

Each erratum also appears as a `correction` entry in the calculation's change history
([CHANGELOG.md](CHANGELOG.md)), under the same id.

A result computed with an affected version can be identified by the calculation version and
`result_hash` it carries.

| Erratum | Date | Calculation | Affected versions | Fixed in | Description | Effect on results | Reported by |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E-0007 | 2026-12-15 | mechanical/P-126 | 1.0.0 | 1.1.0 | The weld joint strength reduction factor W used the general rule for every material (1.0 up to 510 °C, linear to 0.5 at 815 °C). ASME B31.3 Table 302.3.5 starts the reduction for Cr-Mo at 427 °C and gives CSEF with subcritical PWHT 0.5 from 510 °C. | Too high (unconservative) for Cr-Mo welds between 427 and 649 °C, by up to 14 % at 510 °C (0.86 instead of 1.0), and for CSEF steels above 482 to 510 °C. Austenitic stainless within 0.003. W now requires the weld material group. | Found in our own review against a published reproduction of B31.3 Table 302.3.5 (#120) |
| E-0006 | 2026-12-15 | mechanical/W-605 | 1.0.0 | 1.0.1 | In free corrosion the thickness exponent of curves C and C1 was taken from the air table (0.05 and 0.10). DNVGL-RP-C203 (2016) gives 0.15 for both in free corrosion. | Free corrosion with curve C or C1 above the reference thickness only: thickness factor for a 50 mm plate 1.110 instead of 1.035 (C) and 1.072 (C1), so the allowed stress range was up to 7 % too high. Other environments and curves unchanged. | Found in our own review against DNVGL-RP-C203 (2016) |
| E-0005 | 2026-12-15 | mechanical/B-57 | 1.0.0 | 1.0.1 | The pitch diameter tolerance of internal threads in grades 4, 5, 7 and 8 was scaled from grade 6 with the ratios of the external thread. The standard gives the multiples 0.85, 1.06, 1.7 and 2.12 of T_d2(6) directly. | T_D2 was too small by about 2 % (grades 4, 5), 3 % (grade 7) and 0.4 % (grade 8), a few micrometres. Grade 6 and external threads unchanged. | Found in our own review against published ISO 965-1 table values |
| E-0004 | 2026-12-15 | mechanical/W-31 | 1.0.0 | 1.0.1 | The optional validity check against the yield strength used the limit for nominal stress, 1.5·f_y, and spoke of nominal stress. For hot-spot stress the limit is 2·f_y. | No numerical result changes. The warning now appears above 2·f_y instead of 1.5·f_y. | Found in our own review |
| E-0003 | 2026-12-15 | mechanical/W-17 | 1.0.0 | 1.1.0 | Shear and torsion on a circular weld were combined as if always at right angles. A quarter turn from the point of largest bending they are parallel and add. | Force per unit length was too low when shear and torsion act together: by up to 41 % for shear with torsion alone, about 5 % in a typical shaft loading with all four loads. Unchanged when shear or torsion is zero. | Found in our own review |
| E-0002 | 2026-12-15 | mechanical/B-59 | 1.0.0 | 1.0.1 | The table was entered from memory. Nine values of joint types SV 4, SV 5 and SV 6 for l_A/h of 0.2 and above differed from the published table. | n changes by at most 0.04 for SV 4 to SV 6 with l_A/h above 0.1; SV 1 to SV 3 unchanged. | Found in our own review against the FVA-Workbench help |
| E-0001 | 2026-12-15 | mechanical/W-23 | 1.0.0 | 1.1.0 | The table was entered from memory. Unwelded rolled material (IIW detail 111) was given S-N slope 3; it is 5. The class 125 for automatic longitudinal welds was described as covering fillet welds; an automatic longitudinal fillet weld (detail 322) and an as-welded longitudinal butt weld (detail 313) are FAT 112. | `base_metal_rolled`: slope 5 instead of 3, FAT unchanged. Automatic longitudinal fillet weld: FAT 112 instead of 125, about 28 % shorter calculated life. Other classes unchanged. | Found in our own review against IIW-1823-07 |

<!--
Template for a new entry (add it above the previous newest entry and remove the placeholder row):

| E-0001 | YYYY-MM-DD | mechanical/B-00 | 1.0.0–1.0.2 | 1.0.3 | What was wrong. | Size and direction of the error, and for which inputs. | @reporter (#issue) |
-->
