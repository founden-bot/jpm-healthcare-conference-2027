# JPM Healthcare Conference 2027: Side-by-Side Biotech Peer Comparisons (3 to 15 Peers)

Compare 3 to 15 competing biotech companies, stock tickers, or clinical drugs side by side on live ClinicalTrials.gov v2 primary completion shifts, sponsor historical on-time delivery rates, JPM 2027 presentation slots and schedule overlaps, upcoming FDA PDUFA dates, reported cash runway, and catalyst risk.

- **Interactive Builder (paste 3 to 15 tickers, companies, or drugs):** https://newscience.ac/diligence-brief
- **Public JSON Preview API (live ClinicalTrials.gov v2 verification):**
  `https://newscience.ac/api/v1/diligence-brief?tickers=VRTX,SRPT,GILD,REGN,NVS,SNY,TAK,BIIB&preview=1&live=1`
- **Multi-Sheet Excel (.xlsx), CSV, PDF, and Markdown Exports:** Available via `diligence_brief.py` or on the live page (single-drug sample `rly-4008-lirafugratinib` is free in all formats).
- **Streamable HTTP MCP Server (Claude, Cursor, Gemini, Perplexity agents):** `https://newscience.ac/api/mcp` (`compare_jpm_peer_slate`, `assemble_diligence_brief`)

## Curated JPM 2027 Peer Comparison Slates (12)

| Sector / Focus | Live Comparison Page |
| --- | --- |
| Big Pharma Trial Completion Shifts (12 peers) | https://newscience.ac/diligence-brief/jpm-2027-big-pharma-pipeline-delays |
| JPM 2027 Presenters Facing Upcoming FDA Decisions | https://newscience.ac/diligence-brief/jpm-2027-fda-decision-catalysts |
| AI-Designed Clinical Drugs & Platform Sponsors | https://newscience.ac/diligence-brief/jpm-2027-ai-drug-discovery-clinical |
| Obesity, GLP-1 & Metabolic Biotech Peers | https://newscience.ac/diligence-brief/jpm-2027-obesity-metabolic-peers |
| Gene Editing & Genetic Medicine Peers | https://newscience.ac/diligence-brief/jpm-2027-gene-editing-therapies |
| Oncology, ADC & Precision Targeted Peers | https://newscience.ac/diligence-brief/jpm-2027-oncology-precision-adc |
| Immunology & Autoimmune Biotech Peers | https://newscience.ac/diligence-brief/jpm-2027-immunology-inflammation |
| Rare Disease & Orphan Drug Peers | https://newscience.ac/diligence-brief/jpm-2027-rare-disease-catalysts |
| Neurology, CNS & Neuropsychiatry Peers | https://newscience.ac/diligence-brief/jpm-2027-neurology-cns-psychiatry |
| Radiopharmaceutical & Ophthalmic Biotech Peers | https://newscience.ac/diligence-brief/jpm-2027-radiopharma-specialty |
| Mid-Cap Biotech Catalysts & Trial Shifts (10 peers) | https://newscience.ac/diligence-brief/jpm-2027-midcap-biotech-catalysts |
| RNA, siRNA & mRNA Biotech Peers | https://newscience.ac/diligence-brief/jpm-2027-rna-sirna-therapeutics |

## CLI Usage

```bash
# Public live JSON preview for any 3 to 15 tickers
python3 diligence_brief.py --tickers VRTX,SRPT,GILD,REGN,NVS,SNY

# Free single-drug sample Excel workbook (no key required)
python3 diligence_brief.py --programs rly-4008-lirafugratinib --format xlsx --out rly-4008-sample.xlsx

# Multi-entity Excel workbook (Researcher Pro or Institutional key)
NEWSCIENCE_API_KEY="ns_..." python3 diligence_brief.py --slate jpm-2027-big-pharma-pipeline-delays --format xlsx --out jpm-big-pharma.xlsx
```

Not investment or medical advice. Every figure cites ClinicalTrials.gov, U.S. FDA, Europe PMC, or company disclosures.
