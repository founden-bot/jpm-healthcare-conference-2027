# JPM 2027 Presenter Catalyst Risk Brief (Jan 2, 2027)

Primary-source registry audit of upcoming 2027 FDA PDUFA dates and Phase 2/3 clinical readouts for companies presenting at the J.P. Morgan Healthcare Conference (San Francisco, Jan 11 to 14, 2027).

## Live Links
- **JPM 2027 Team Briefing Book (PDF + Excel overlap planner + Catalyst risk tiers, $149 one-time):** https://newscience.ac/jpm-healthcare-conference-2027/briefing-book?utm_source=github&utm_medium=release&utm_campaign=jpm2027-risk-tiers
- **Free Vertex Sample PDF:** https://newscience.ac/api/v1/conferences/jpm-healthcare-2027/book?company=vertex-pharmaceuticals
- **Free Excel Overlap Planner Sample:** https://newscience.ac/api/v1/conferences/jpm-healthcare-2027/book?format=xlsx&sample=1
- **50 Audited JPM 2027 Presenter Products:** https://newscience.ac/jpm-healthcare-conference-2027/claim-diligence?utm_source=github&utm_medium=release&utm_campaign=jpm2027-risk-tiers
- **1-Minute Blind Clinical Evidence Audit (Protocol NDI-BC-2026-01):** https://newscience.ac/validation?utm_source=github&utm_medium=release&utm_campaign=jpm2027-risk-tiers

## Confirmed JPM 2027 Presenters With Elevated Tier-1 Registry Flags

Each flag below is grounded strictly in public FDA and ClinicalTrials.gov v2 primary records (prior terminated Phase 2/3 trials on the same drug, or FDAAA >12-month overdue unposted Phase 2/3 results on pending FDA PDUFAs). Sealed prospective tracking cohort: `PROSP-CAT-27` (N = 120 future 2027 catalysts locked 2027-01-02).

| Presenter | Drug | Catalyst | Date | Primary-Source Registry Signal | Schedule Page |
|---|---|---|---|---|---|
| Roche | satralizumab | FDA PDUFA | 2027-01-10 | Prior terminated Phase 2/3 trial NCT04963270 (2024-01-29): Sponsor decided to halt development of satralizumab in generalized myasthenia gravis and... | https://newscience.ac/jpm-healthcare-conference-2027/roche |
| Gilead Sciences | lenacapavir | FDA PDUFA | 2027-02-02 | Prior terminated Phase 2/3 trial NCT06613685 (2026-03-16): Sponsor decision to terminate study | https://newscience.ac/jpm-healthcare-conference-2027/gilead-sciences |
| Verastem Oncology | avutometinib and defactinib | FDA PDUFA | 2027-02-07 | FDAAA >12m overdue unposted Phase 2/3 trial NCT04620330 (primary completion 2023-08-29, completed) | https://newscience.ac/jpm-healthcare-conference-2027/verastem-oncology |
| Roche | mosunetuzumab | FDA PDUFA | 2027-02-09 | Prior terminated Phase 2/3 trial NCT05315713 (2023-07-19): Study was terminated due to Sponsor decision | https://newscience.ac/jpm-healthcare-conference-2027/roche |
| Sarepta Therapeutics | casimersen | FDA PDUFA | 2027-02-28 | Prior terminated Phase 2/3 trial NCT03532542 (2023-07-26): The trial was stopped to reduce the clinical trial burden on participants while ensuring... | https://newscience.ac/jpm-healthcare-conference-2027/sarepta-therapeutics |
| Sarepta Therapeutics | golodirsen | FDA PDUFA | 2027-02-28 | Prior terminated Phase 2/3 trial NCT03532542 (2023-07-26): The trial was stopped to reduce the clinical trial burden on participants while ensuring... | https://newscience.ac/jpm-healthcare-conference-2027/sarepta-therapeutics |
| Regeneron | cemiplimab | FDA PDUFA | 2027-03 | Prior terminated Phase 2/3 trial NCT03690869 (2023-05-10): Sponsor Decision | https://newscience.ac/jpm-healthcare-conference-2027/regeneron |
| Gilead Sciences | bictegravir, emtricitabine and tenofovir alafenamide | FDA PDUFA | 2027-03-25 | Prior terminated Phase 2/3 trial NCT06613685 (2026-03-16): Sponsor decision to terminate study | https://newscience.ac/jpm-healthcare-conference-2027/gilead-sciences |
| Gilead Sciences | bictegravir, emtricitabine and tenofovir alafenamide | FDA PDUFA | 2027-03-25 | Prior terminated Phase 2/3 trial NCT06613685 (2026-03-16): Sponsor decision to terminate study | https://newscience.ac/jpm-healthcare-conference-2027/gilead-sciences |
| United Therapeutics | treprostinil | FDA PDUFA | 2027-04 | Prior terminated Phase 2/3 trial NCT03496623 (2022-10-13): Sponsor's decision | https://newscience.ac/jpm-healthcare-conference-2027/united-therapeutics |
| United Therapeutics | ralinepag | FDA PDUFA | 2027-06-24 | Prior terminated Phase 2/3 trial NCT04084678 (2023-04-12): Sponsor decision | https://newscience.ac/jpm-healthcare-conference-2027/united-therapeutics |
| Roche | vamikibart | FDA PDUFA | 2027-07 | FDAAA >12m overdue unposted Phase 2/3 trial NCT05642325 (primary completion 2025-05-07, completed) | https://newscience.ac/jpm-healthcare-conference-2027/roche |
| Takeda Pharmaceutical | zasocitinib | FDA PDUFA | 2027-Q1 | FDAAA >12m overdue unposted Phase 2/3 trial NCT06088043 (primary completion 2025-01-22, completed) | https://newscience.ac/jpm-healthcare-conference-2027/takeda-pharmaceutical |

## Validation Summary (Jan 2027)
- **SEC-CAT-27 (N = 70 unseen SEC-filing 2027 catalysts):** Multi-registry diffing against EU-CTIS statutory protocols, ClinicalTrials.gov v2, FDA, and EMA held 0/26 (0.0%) clean-control false alarms while catching 38/44 (86.4%, raw-record ablation) and 44/44 (100.0%, guardrailed diff, 71/71 exact facts) vs 5/44 (11.4%) offline frontier AI and 10/44 (22.7%, 17/71 exact facts) live web-search frontier AI (p = 1.16e-10).
- **PRED-CAT-27 (N = 122 zero-lookahead 2023-2026 FDA PDUFAs):** Prior terminated Phase 2/3 trials on the same drug flagged 14/61 FDA CRLs vs 2/61 approvals (87.5% PPV, p = 0.0022).
- **PH23-CAT-27 (N = 380 zero-lookahead 2023-2026 Phase 2/3 readouts):** Strict prior drug termination held 81.8% blind TEST failure PPV (77.8% pooled, p = 0.027); FDAAA overdue gaps were refuted on readouts and are excluded from Tier-1 on clinical readouts.

Full test limits and sealed prospective hashes: https://newscience.ac/validation#results
