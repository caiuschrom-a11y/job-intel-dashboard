# job-intel-dashboard

Job-market intelligence dashboard. Reads (read-only!) the apply/
pipeline's verified-alive catalog and produces market-trend rollups
sellable to recruiters, VCs, and talent teams.

## What gets sold

- **Quarterly reports** $5-25K each: "Hiring trends in CRM Analytics
  / DataOps / etc., Q2 2026."
- **Continuous data feed** $1-5K/mo: weekly JSONL of postings by
  (role family × ATS × salary band × state).
- **Custom analyses** $5-50K: client-specific competitive-hiring intel.

Like ats-fingerprint-intel (#18), this monetizes the trace data the
apply/ pipeline incidentally generates while doing its real job.

## Hard rule

**Never writes to apply/ data.** Only loads `verified_alive_catalog.yaml`
read-only. The apply/ pipeline owns its data; we're an independent
analytics consumer.

## Run

```powershell
cd C:\openclaw-products\job-intel-dashboard
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

jobintel build --out snapshots/2026-04-29.json
```

Output schema:
```json
{
  "as_of": "2026-04-29",
  "total_active_postings": 1832,
  "by_ats": {"workday": 412, "ashby": 219, "greenhouse": 567, ...},
  "by_role_family": {"data_analytics": 188, ...},
  "by_salary_band": {"175-225k": 412, ...},
  "by_state": {"CA": 187, "NY": 142, ...}
}
```

## Roadmap
- [ ] Time-series storage (each daily snapshot rolled into a Postgres history)
- [ ] Web dashboard (Plausible-style charts)
- [ ] Recruiter-friendly report generator (PDF)
- [ ] Cross-company benchmarking (anonymized)
