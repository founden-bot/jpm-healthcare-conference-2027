# JPM 2027 Presenter Catalyst Risk Brief (Jan 2, 2027)

Primary-source registry audit of upcoming 2027 FDA PDUFA dates and Phase 2/3 clinical readouts for companies presenting at the J.P. Morgan Healthcare Conference (San Francisco, Jan 11 to 14, 2027).

> **Corrected on 2 January 2027.** The first version marked 13 drug dates. Eleven of those marks did not hold up against the trial register and are withdrawn below. It also gave 87.5% and 81.8% as predictive values. Those were shares inside tests built with as many failures as successes, so they are not the chance that a pending drug is refused or a trial fails.

## Live Links
- **JPM 2027 Team Briefing Book (PDF + Excel overlap planner + Catalyst risk tiers, $149 one-time):** https://newscience.ac/jpm-healthcare-conference-2027/briefing-book?utm_source=github&utm_medium=release&utm_campaign=jpm2027-risk-tiers
- **Free Vertex Sample PDF:** https://newscience.ac/api/v1/conferences/jpm-healthcare-2027/book?company=vertex-pharmaceuticals
- **Free Excel Overlap Planner Sample:** https://newscience.ac/api/v1/conferences/jpm-healthcare-2027/book?format=xlsx&sample=1
- **50 Audited JPM 2027 Presenter Products:** https://newscience.ac/jpm-healthcare-conference-2027/claim-diligence?utm_source=github&utm_medium=release&utm_campaign=jpm2027-risk-tiers
- **1-Minute Blind Clinical Evidence Audit (Protocol NDI-BC-2026-01):** https://newscience.ac/validation?utm_source=github&utm_medium=release&utm_campaign=jpm2027-risk-tiers

## Confirmed JPM 2027 Presenters With a Register Flag

A flag is a public record worth a closer look (an earlier trial of the same drug that was stopped, or results not posted more than 12 months after a trial ended). It is not a forecast: most flagged drugs can still be approved, and a drug without a flag is not a safe one.

| Presenter | Drug | Catalyst | Date | Primary-Source Registry Signal | Schedule Page |
|---|---|---|---|---|---|
| Verastem Oncology | avutometinib and defactinib | FDA PDUFA | 2027-02-07 | FDAAA >12m overdue unposted Phase 2/3 trial NCT04620330 (primary completion 2023-08-29, completed) | https://newscience.ac/jpm-healthcare-conference-2027/verastem-oncology |
| United Therapeutics | ralinepag | FDA PDUFA | 2027-06-24 | Prior terminated Phase 2/3 trial NCT04084678 (2023-04-12): Sponsor decision | https://newscience.ac/jpm-healthcare-conference-2027/united-therapeutics |

## Marks Withdrawn on 2 January 2027

- **Roche (vamikibart) and Takeda (zasocitinib):** the sponsor holds a certified delay for posting the results, so nothing is overdue.
- **Gilead (lenacapavir):** the stopped trial tested a different, investigational combination.
- **Gilead (bictegravir, emtricitabine and tenofovir alafenamide, two dates):** the drug was only the comparison arm of the stopped trial.
- **Sarepta (casimersen and golodirsen):** the trial ended because its participants moved to continued access after the trial.
- **Roche (satralizumab, mosunetuzumab), Regeneron (cemiplimab) and United Therapeutics (treprostinil):** these drugs are already approved and seek a further use or dosing. The stopped trial belonged to a separate program, and earlier stopped trials made no difference for such applications.

## Validation Summary (Jan 2027)
- **SEC-CAT-27 (N = 70 unseen SEC-filing 2027 catalysts):** Multi-registry diffing against EU-CTIS statutory protocols, ClinicalTrials.gov v2, FDA, and EMA held 0/26 (0.0%) clean-control false alarms while catching 38/44 (86.4%, raw-record ablation) and 44/44 (100.0%, guardrailed diff, 71/71 exact facts) vs 5/44 (11.4%) offline frontier AI and 10/44 (22.7%, 17/71 exact facts) live web-search frontier AI (p = 1.16e-10).
- **FDA decisions:** an earlier stopped trial of the same drug came before 14 of 61 refusals and 2 of 61 approvals (p = 0.0022) in a test with as many refusals as approvals. Across all 345 FDA decisions of 2023 to 2026 we could verify, 65 were refusals (19%). Among applications for a new drug, 18 of 51 with a checked register flag were refused (35%), against 16% without one; supplemental applications showed no difference. 47 of the 65 refusals had no flag, so a date without a mark is not a safe one, and most marked drugs can still be approved.
- **Phase 2/3 results:** it came before 9 of 99 failed and 2 of 99 successful trials in the blind test (p = 0.058), and 14 of 190 against 4 of 190 in all (p = 0.027).

Full test limits and sealed prospective hashes: https://newscience.ac/validation#results
