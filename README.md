# IT & Technology Program Leadership Dashboard

Prepared locally for **Week of 22 November 2026 PST** in the existing `esaonc-ai/it-leadership-dashboard` main checkout. Existing Pages layout remains root `index.html` plus `Weekly_Leadership_Source_Workbook.xlsx`; public URL https://esaonc-ai.github.io/it-leadership-dashboard/.

The default snapshot contains **195 records, 9 exact worksheet teams, 104 Amber / 91 Green / 0 Red**. Original source and public/embedded/downloaded workbook bytes match SHA-256 `445b34187ca62d920ea3055b44e7dfebef20a57a96efa5bf2d41d81788017a69` (136,973 bytes). The original workbook was never edited or re-saved. All valid records, including IoT!8 with blank source notes, remain independent.

Branding, weekly scope, exactly one TEAM and one cascading RAG dropdown, search/reset, upload, drilldowns, CSV, standalone dashboard and exact-workbook downloads are retained. Exact statuses, effective Excel RAG fills/fonts, whole-number percentages and source delivery dates/conditional text are preserved. No RAG style legend or color strings are shown.

[Current local QA](QA_REPORT.md), [results](QA_LOCAL_RESULTS.json), [source findings](SOURCE_ISSUES.json), [15Nov cell/style comparison](SOURCE_COMPARISON.json), [22Nov evidence](reports/22nov-2026/). Prior dated evidence and `LIVE_QA_REPORT.md`/`QA_PUBLIC_RESULTS.json` are historical. Both public sites were read on 1 December and still identify 15Nov; **22Nov is local only, pending publication**. No remote Git operation or deployment occurred.

Application directory: `/home/user/workspace/it-leadership-dashboard`. Optional static production preview, port **4174**, accepts any Host:

```sh
python -m http.server 4174 --bind 0.0.0.0 --directory /home/user/workspace/it-leadership-dashboard
```

Rebuild and verify source (commands work from any directory):

```sh
python /home/user/workspace/it-leadership-dashboard/scripts/refresh_dashboard.py '/home/user/workspace/IT & Technology Project_Portfolios_2026_v1.0 (Week of 22Nov2026 PST).xlsx' --report-date 2026-11-22
python /home/user/workspace/it-leadership-dashboard/scripts/audit_workbook.py '/home/user/workspace/IT & Technology Project_Portfolios_2026_v1.0 (Week of 22Nov2026 PST).xlsx' --output /home/user/workspace/it-leadership-dashboard/reports/22nov-2026
python /home/user/workspace/it-leadership-dashboard/scripts/review_22nov.py '/home/user/workspace/IT & Technology Project_Portfolios_2026_v1.0 (Week of 22Nov2026 PST).xlsx' --output /home/user/workspace/it-leadership-dashboard/reports/22nov-2026
python -m unittest discover -s /home/user/workspace/it-leadership-dashboard/scripts -p 'test_*.py'
```

The 15Nov extraction and independent source/browser QA are reused. `scripts/qa_15nov.sh` remains historical; `scripts/qa_22nov.sh` sets the current source metadata for the same runner. Python Playwright 1.64.0 and installed Chromium are required. For a running local server, pass `http://127.0.0.1:4174/` as the first argument. After publication, independently run:

```sh
/home/user/workspace/it-leadership-dashboard/scripts/qa_22nov.sh 'https://esaonc-ai.github.io/it-leadership-dashboard/' /tmp/github-pages-22nov-live-qa
```

This fails if the reporting week, source fields, styles or workbook bytes are stale. All service requests are reads; uploads remain inside fresh anonymous browser contexts. Stop and wait for any temporary local server after verification. No server is left running from this refresh.
