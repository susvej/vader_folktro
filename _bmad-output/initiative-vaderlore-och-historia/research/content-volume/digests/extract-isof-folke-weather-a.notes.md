# extract-isof-folke-weather-a: notes

- Source id: `isof-folke-weather`. Input: `imports/filtered/folke-a.jsonl`, 241 records, all read in full (index 0-240).
- Rows: **730** (validator: 0 problems). Figurative: **0**.
- Dated rows: 181 have a month (156 of them with a fixed day); 153 have `precision` day, 28 month, 35 movable (Easter, Whitsun, Trinity, Good Friday, Rogation Sunday, Advent); 85 are season-only (`precision` season); 429 have no date.
- Records with 0 sayings: **43** of 241 (198 records yield rows). They are interview or tape-index stubs, legends and songs, and custom, sowing or farming records with no weather rule. The ids are listed at the end of this file.
- Images opened: none (this is archive text, not page scans). Place is "<parish>, <province>" as in the record (the parish string keeps "sn"). Records with no parish give `""`. `year` is null where the record has none.
- Rows are one per saying. Spans were cut from the record text by script, so `text` is verbatim (line breaks as ` / `, hyphenated line breaks kept, e.g. "vac- / kert"). Surrounding quotes were dropped only when balanced.

## Things to know
- Many records are near-duplicates of each other: Dalby sn records 877/907/889 repeat ifgh03823_202168_27-29. Kinna 54834 and ifgh02206_198861_5 repeat each other. Ekshärad 53946 repeats ifgh00748. Fotskäl 54466 repeats ifgh03163. Västra Tunhem 4591 largely repeats 1700. Each attestation is a row, as the brief says. De-duplicate on `text` if unique sayings matter.
- Long Milky Way ('vintergatan') readings (record 55076) are split into one row per sub-rule. A long Västra Tunhem list (record 1700) is split per sign.
- ifgh04388_203437_4 has a list of rain signs ("Det blir regn, när …"): each clause is its own row, and the first one carries the "Det blir regn" lead.
- Dates: Swedish conventional dates were used where the text gives none (Kyndelsmäss 2 Feb, 40 martyrer 9 Mar, Vårfrudag 25 Mar, Peter Katt 22 Feb, Anders 30 Nov, Sjusovare 27 Jul, Gallus 16 Oct, Lars 10 Aug). Felix 14 Jan, Polykarpus 26 Jan and Margareta 20 Jul are outside the brief list (marked in `note`). Sigfrid 15 Feb is stated in record vff00043_192869_1 (the Kinna rows with Sigfrid have no date; month/day left null). Dates stated in the text were used as stated (Petter Katt 24 Feb in ifgh00935_196286_33, Kristina 24 Jul).
- Where the text gives only a period (e.g. "natten till trettondagen", "Järnnätterna" in ifgh01191_197018_39, "stånddygn" around the solstice) month/day are as noted in `note`.
- Borderline rows kept with `observable` false or a `note`: omens (ghost screaming, extra sailor on the yard, "while a wicked person lies on the bier"), weather charms (turning an underskirt), and a few dialect lines whose meaning is unclear (rows noted "dialect").
- ifgh00708_195394_11 (ditto marks): row for the frost on 40 martyrer keeps ditto marks as printed. The final ditto mark was dropped by the extractor (see `note`).
- Skipped as not weather: sowing days, slaughter on the new moon, phenology (leaf size / fish spawning), death omens, Easter customs, folk etymology of months, events (storm, flood, winter of year X).
- Excluded because they are weather events recounted for one year (1838, 1871, 1888, 1917, 1872 etc.) or legends.

## Records with 0 sayings (43)
accs02177:b_234011, accGr01581:B_7360, 51020, accGr04450:B2_7398, ifgh01406_197220_40, ifgh03722_201981_3, ifgh02726_199730_24, ifgh04028_202628_42, ifgh01810_197973_6, accs02651:b_236299, 407, ifgh03807_202143_1, ifgh04885_204688_31, accB00088_130303, ifgh04526_203778_12, accb00298:a-b_128557, ifgh01499_197369_6, accb00340:a-b ; b00341:a_128632, vff00241_193047_6, accs03984:b_244381, ifgh01011_196381_28, 55542, ifgh01319_196950_72, ifgh05355_205926_1, ifgh05355_205926_2, ifgh05358_205929_38, sls02798, ifgh05358_205929_44, ifgh03775_202097_26, ifgh03209_200952_55, accb00344:a2-b_128636, accGr05030:B_80890, ifgh02822_199885_14, ifgh05358_205929_42, vff01545_195822_15, liu00081_194532_1, ifgh05358_205929_39, ifgh03776_202099_6, 1978, ifgh04305_203292_46, 3111, vff01221_194413_3, 1988
