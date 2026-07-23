#!/usr/bin/env python3
"""Generate deterministic synthetic reporting-operations data and analysis outputs."""
import csv
import random
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "analysis" / "outputs"
IMG = ROOT / "docs" / "images"
random.seed(240723)

clients = [(f"C{i:02d}", f"Client {i:02d}", ["Growth", "Enterprise", "Strategic"][i % 3], 18 + (i % 4) * 7) for i in range(1, 13)]
reports = [("R01", "Delivery Health", "ERP", "weekly"), ("R02", "Financial Reconciliation", "Finance", "weekly"), ("R03", "Pipeline Forecast", "CRM", "weekly"), ("R04", "Service Operations", "ITSM", "weekly")]

def write(name, fields, rows):
    with (DATA / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

def svg(path, title, subtitle, body):
    path.write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="540" viewBox="0 0 1100 540">
<rect width="1100" height="540" fill="#f8fafc"/><rect x="24" y="22" width="1052" height="496" rx="14" fill="white" stroke="#dbe3ee"/>
<text x="56" y="70" font-family="Arial" font-size="27" font-weight="700" fill="#0f172a">{title}</text>
<text x="56" y="98" font-family="Arial" font-size="15" fill="#64748b">{subtitle}</text>{body}
</svg>''')

engagement_rows = [{"client_id": c[0], "client_name": c[1], "engagement_tier": c[2], "team_size": c[3], "delivery_region": "Southwest" if i < 7 else "National"} for i, c in enumerate(clients)]
catalog_rows = [{"report_id": r[0], "report_name": r[1], "primary_source": r[2], "cadence": r[3], "report_owner": "Analytics Operations"} for r in reports]
refreshes, checks, usage = [], [], []
start = datetime(2026, 3, 2, 8)
for week in range(18):
    cycle = start + timedelta(days=week * 7)
    for ci, c in enumerate(clients):
        for ri, r in enumerate(reports):
            key = f"{week+1:02d}-{c[0]}-{r[0]}"
            scheduled = cycle + timedelta(hours=ri)
            late_bias = 48 if (ci + ri + week) % 13 == 0 else 0
            minutes = max(8, int(random.gauss(24 + late_bias, 16)))
            actual = scheduled + timedelta(minutes=minutes)
            refreshes.append({"refresh_id": "RF-"+key, "client_id": c[0], "report_id": r[0], "cycle_date": cycle.date(), "scheduled_at": scheduled.isoformat(), "completed_at": actual.isoformat(), "duration_minutes": minutes, "refresh_status": "completed"})
            source_rows = random.randint(9000, 38000)
            defect_bias = .018 if (ci * 3 + ri + week) % 17 == 0 else .004
            exceptions = int(source_rows * max(.0003, random.gauss(defect_bias, .002)))
            checks.append({"check_id": "QC-"+key, "refresh_id": "RF-"+key, "client_id": c[0], "report_id": r[0], "source_system": r[2], "source_rows": source_rows, "reconciled_rows": source_rows-exceptions, "open_exceptions": exceptions, "exception_owner": ["Data Engineering", "BI Analyst", "Source Owner"][ri % 3], "check_status": "review" if exceptions/source_rows > .009 else "passed"})
            views = max(2, int(random.gauss(c[3] * (.52 + ri*.07), 3)))
            for vi in range(views):
                usage.append({"usage_id": f"U-{key}-{vi:02d}", "client_id": c[0], "report_id": r[0], "viewed_at": (actual+timedelta(hours=vi)).isoformat(), "viewer_role": ["Sponsor", "Manager", "Analyst"][vi % 3], "interaction_count": random.randint(1, 11)})

write("client_engagements.csv", list(engagement_rows[0]), engagement_rows)
write("report_catalog.csv", list(catalog_rows[0]), catalog_rows)
write("refresh_events.csv", list(refreshes[0]), refreshes)
write("quality_checks.csv", list(checks[0]), checks)
write("report_usage.csv", list(usage[0]), usage)

views = defaultdict(set)
for u in usage: views[(u["client_id"], u["report_id"])].add(u["usage_id"])
team = {c[0]: c[3] for c in clients}
rows = []
for r, q in zip(refreshes, checks):
    late = max(0, r["duration_minutes"]-30)
    recon = q["reconciled_rows"] / q["source_rows"]
    adoption = min(1, len(views[(r["client_id"], r["report_id"])]) / team[r["client_id"]] / 18)
    score = round(min(100, late/75*35 + (1-recon)*100*40 + (1-adoption)*15 + min(q["open_exceptions"]/250,1)*10), 1)
    rows.append({"client_id":r["client_id"], "report_id":r["report_id"], "cycle_date":r["cycle_date"], "minutes_late":late, "reconciliation_rate":round(recon,4), "open_exceptions":q["open_exceptions"], "adoption_rate":round(adoption,3), "priority_score":score})
rows.sort(key=lambda x:x["priority_score"], reverse=True)
write_path = OUT / "ranked_exception_queue.csv"
with write_path.open("w", newline="") as f:
    w=csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
weekly = defaultdict(list)
for x in rows: weekly[x["cycle_date"]].append(x)
weekly_rows=[]
for d, vals in sorted(weekly.items()):
    weekly_rows.append({"cycle_date":d, "late_refresh_rate":round(sum(v["minutes_late"]>0 for v in vals)/len(vals),3), "avg_reconciliation_rate":round(sum(v["reconciliation_rate"] for v in vals)/len(vals),4), "avg_priority_score":round(sum(v["priority_score"] for v in vals)/len(vals),1)})
with (OUT/"weekly_reliability_metrics.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(weekly_rows[0]));w.writeheader();w.writerows(weekly_rows)
summary = f"# Generated Executive Summary\n\n- Source-style rows generated: {len(refreshes)+len(checks)+len(usage):,}.\n- Weekly client-report cycles assessed: {len(rows):,}.\n- Top triage item score: {rows[0]['priority_score']}.\n- Cycles above priority 35: {sum(r['priority_score']>=35 for r in rows)}.\n\nSee `ranked_exception_queue.csv` for components and review context.\n"
(OUT/"executive_summary.md").write_text(summary)

points = " ".join(f"{70+i*53},{420-int(w['avg_reconciliation_rate']*220)}" for i,w in enumerate(weekly_rows))
bars = "".join(f'<rect x="{100+i*210}" y="{430-int(sum(len(views[(c[0], reports[i][0])]) for c in clients)/40)}" width="100" height="{int(sum(len(views[(c[0], reports[i][0])]) for c in clients)/40)}" fill="#2563eb"/><text x="{104+i*210}" y="462" font-family="Arial" font-size="12" fill="#334155">{reports[i][1][:12]}</text>' for i in range(4))
table = "".join(f'<text x="70" y="{155+i*52}" font-family="Arial" font-size="16" fill="#1e293b">{i+1}. {x["client_id"]} / {x["report_id"]} — score {x["priority_score"]}, reconciliation {x["reconciliation_rate"]:.1%}, late {x["minutes_late"]}m</text>' for i,x in enumerate(rows[:6]))
svg(IMG/"weekly_reliability_trend.svg", "Weekly reliability trend", "Reconciliation rate across 18 reporting cycles", f'<line x1="65" y1="420" x2="1040" y2="420" stroke="#cbd5e1"/><polyline points="{points}" fill="none" stroke="#0f766e" stroke-width="5"/><text x="70" y="465" font-family="Arial" font-size="14" fill="#64748b">Week 1</text><text x="990" y="465" font-family="Arial" font-size="14" fill="#64748b">Week 18</text><text x="70" y="135" font-family="Arial" font-size="16" fill="#0f766e">Higher is better</text>')
svg(IMG/"exception_priority_matrix.svg", "Ranked exception queue", "Transparent components support analyst triage, not automatic action", table)
svg(IMG/"report_adoption.svg", "Report adoption by product", "Synthetic viewer events aggregated across 18 weekly cycles", f'<line x1="70" y1="430" x2="1020" y2="430" stroke="#cbd5e1"/>{bars}<text x="70" y="135" font-family="Arial" font-size="16" fill="#64748b">Bar height represents total synthetic report-view events</text>')
print(f"Generated {len(refreshes)} refreshes, {len(checks)} checks, {len(usage)} usage events and analysis outputs.")
