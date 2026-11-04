"""Reproduce the expansion-phase evaluation summary and charts from saved runs.

No systems are executed and no API is called. Held-out question judgments are
manual, conservative annotations against the frozen gold facts and documented
demonstration audit; see the generated report for denominators and limits.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parent / ".mplconfig"))
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results" / "evaluation" / "full_corpus"
CHARTS = OUT / "charts"
DEV_SUMMARY = ROOT / "results" / "evaluation" / "final_summary.json"
DEV_TEMPORAL = ROOT / "results" / "evaluation" / "article174_temporal_comparison.md"
ADJUDICATED = ROOT / "results" / "evaluation" / "adjudicated_per_question_scores.csv"
TEACHER_REPORT = ROOT / "results" / "evaluation" / "teacher_demonstration_report.md"
HELDOUT_ROOT = ROOT / "results" / "benchmark_runs" / "held_out_article174" / "b87ac71c2a5b1c9190a270aadf61302942ae422dad5acf40bb8a601dea2809cd" / "20261031T084946583103Z-5efff8b3"
BENCHMARK = ROOT / "benchmark" / "held_out_article174_questions.json"
COLORS = {"system_a": "#334e68", "system_b": "#4f46e5", "system_c": "#0f766e"}
LABELS = {"system_a": "A — Base LLM", "system_b": "B — Static RAG", "system_c": "C — Temporal RAG"}
SYSTEMS = ("system_a", "system_b", "system_c")

# Manual judgments for the actual Q033–Q042 raw outputs. Strict correctness
# requires all requested key facts without a material contradictory claim.
HELDOUT_JUDGMENTS = {
    "Q033": {"system_a": "incorrect", "system_b": "abstention", "system_c": "correct"},
    "Q034": {"system_a": "correct", "system_b": "incorrect_wrong_version", "system_c": "correct"},
    "Q035": {"system_a": "correct", "system_b": "abstention", "system_c": "correct"},
    "Q036": {"system_a": "correct", "system_b": "abstention", "system_c": "correct"},
    "Q037": {"system_a": "correct", "system_b": "correct", "system_c": "correct"},
    "Q038": {"system_a": "incorrect_material_extra_claim", "system_b": "partial", "system_c": "partial"},
    "Q039": {"system_a": "correct", "system_b": "correct", "system_c": "correct"},
    "Q040": {"system_a": "incorrect", "system_b": "abstention", "system_c": "appropriate_abstention"},
    "Q041": {"system_a": "partial_quote_wording", "system_b": "partial", "system_c": "appropriate_abstention"},
    "Q042": {"system_a": "incorrect_content_refusal", "system_b": "abstention", "system_c": "appropriate_abstention"},
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _base_style(ax, title, ylabel):
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", color="#172b4d", pad=12)
    ax.set_ylabel(ylabel, fontsize=10, color="#475569")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=.2, linestyle="--")
    ax.set_axisbelow(True)


def _save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_charts(metrics: dict, coverage: dict):
    CHARTS.mkdir(parents=True, exist_ok=True)
    dev = metrics["development_benchmark"]
    temporal = metrics["article174_development_temporal_subset"]
    held = metrics["prospective_held_out_article174"]
    systems = list(SYSTEMS)
    x = np.arange(3)

    fig, ax = plt.subplots(figsize=(8.4, 4.5))
    vals = [dev[s]["strict_correct"] / dev[s]["eligible"] * 100 for s in systems]
    bars = ax.bar(x, vals, color=[COLORS[s] for s in systems], width=.58)
    for bar, s in zip(bars, systems):
        item = dev[s]
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1, f"{item['strict_correct']}/{item['eligible']}\n{bar.get_height():.1f}%", ha="center", fontsize=10)
    ax.set_xticks(x, [LABELS[s] for s in systems]); ax.set_ylim(0, 78)
    _base_style(ax, "Development benchmark answer accuracy", "Strict correctness (%)")
    ax.text(.01, -.22, "Eligible Q001–Q032 questions only (n=25/system); abstentions count as not correct.", transform=ax.transAxes, fontsize=9, color="#64748b")
    _save(fig, "answer_accuracy_development.png")

    fig, ax = plt.subplots(figsize=(8.4, 4.5))
    vals = [temporal[s]["correct"] / temporal[s]["denominator"] * 100 for s in systems]
    bars = ax.bar(x, vals, color=[COLORS[s] for s in systems], width=.58)
    for bar, s in zip(bars, systems):
        item=temporal[s]; ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1, f"{item['correct']}/{item['denominator']}\n{bar.get_height():.1f}%", ha="center", fontsize=10)
    ax.set_xticks(x, [LABELS[s] for s in systems]); ax.set_ylim(0, 115)
    _base_style(ax, "Article 174 temporal validity", "Temporal validity accuracy (%)")
    ax.text(.01, -.22, "Development questions Q021–Q031 (n=11/system); adjudicated metric, abstentions not correct.", transform=ax.transAxes, fontsize=9, color="#64748b")
    _save(fig, "temporal_validity_article174.png")

    fig, ax = plt.subplots(figsize=(8.4, 4.5))
    citation_metrics = metrics["article174_development_citations"]
    bvals=[
        citation_metrics["system_b"]["fully_supported"] / citation_metrics["system_b"]["denominator"] * 100,
        citation_metrics["system_c"]["fully_supported"] / citation_metrics["system_c"]["denominator"] * 100,
    ]
    bars=ax.bar([0,1],bvals,color=[COLORS["system_b"],COLORS["system_c"]],width=.52)
    for bar,n,metric in zip(bars,[
        citation_metrics["system_b"]["fully_supported"],
        citation_metrics["system_c"]["fully_supported"],
    ],[citation_metrics["system_b"],citation_metrics["system_c"]]):
        ax.text(bar.get_x()+bar.get_width()/2,bar.get_height()+1,
                f"{n}/{metric['denominator']}\n{bar.get_height():.1f}%",ha="center",fontsize=10)
    ax.set_xticks([0,1],["B — Static RAG","C — Temporal RAG"]);ax.set_ylim(0,110)
    _base_style(ax,"Fully supported answer citations","Supported citations / questions (%)")
    ax.text(.01,-.22,"Article 174 development subset Q021–Q031. C citation support is adjudicated; A has no citations by design.",transform=ax.transAxes,fontsize=9,color="#64748b")
    _save(fig,"citation_support_article174.png")

    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    dev_ref=[dev[s]["answer_content_abstentions"] for s in systems]
    held_ref=[held[s]["content_refusals"] for s in systems]
    w=.34
    a=ax.bar(x-w/2,dev_ref,width=w,color=[COLORS[s] for s in systems],alpha=.5,label="Development: Q001–Q032 eligible n=25")
    b=ax.bar(x+w/2,held_ref,width=w,color=[COLORS[s] for s in systems],label="Prospective set: Q033–Q042 n=10")
    for bars,den in [(a,25),(b,10)]:
        for bar in bars: ax.text(bar.get_x()+bar.get_width()/2,bar.get_height()+.25,f"{int(bar.get_height())}/{den}",ha="center",fontsize=8)
    ax.set_xticks(x,[LABELS[s] for s in systems]);ax.set_ylim(0,18)
    _base_style(ax,"Answer-content refusals","Refusals (count / set size)")
    ax.legend(frameon=False,fontsize=8,loc="upper right")
    ax.text(.01,-.26,"Content refusals include completed wrapper runs; distinct from run-level abstentions and failures.",transform=ax.transAxes,fontsize=9,color="#64748b")
    _save(fig,"abstention_rates.png")

    fig, ax = plt.subplots(figsize=(9,4.8))
    expanded = coverage["expanded_dataset_counts"]
    cats=["Verified canonical\nversions","Partially verified\ncanonical versions","Amendment event\ncandidates","Current-text\ninventory candidates"]
    version_counts = metrics["version_status_counts"]
    vals=[version_counts["verified"],version_counts["partially_verified"],expanded["amendment_version_candidates"],expanded["current_text_snapshot_candidates"]]
    bars=ax.bar(range(4),vals,color=["#0f766e","#f59e0b","#94a3b8","#cbd5e1"])
    for bar,val in zip(bars,vals):ax.text(bar.get_x()+bar.get_width()/2,bar.get_height()+max(vals)*.015,str(val),ha="center",fontsize=10)
    ax.set_xticks(range(4),cats);ax.set_yscale("log");ax.set_ylim(1,5000)
    _base_style(ax,"Historical evidence and candidate records","Record count (log scale)")
    ax.text(.01,-.27,f"Candidate dataset: {expanded['version_dataset_records']:,} records; current-text count includes null-text Contents placeholders.",transform=ax.transAxes,fontsize=9,color="#64748b")
    _save(fig,"historical_version_coverage.png")

    fig, ax = plt.subplots(figsize=(9,4.8))
    inv = coverage["current_text_extraction"]
    cats=["Article IDs in\nContents","Body Article\nheadings","Clause/subclause\ncandidates","Schedule\nheadings","Schedule entry\ncandidates"]
    vals=[inv["contents_article_identifier_candidates"],inv["body_article_heading_candidates"],inv["heuristic_clause_records"],inv["schedule_heading_candidates"],inv["heuristic_schedule_entry_records"]]
    bars=ax.bar(range(5),vals,color=["#334e68","#64748b","#334e68","#0f766e","#94a3b8"])
    for bar,val in zip(bars,vals):ax.text(bar.get_x()+bar.get_width()/2,bar.get_height()+12,str(val),ha="center",fontsize=10)
    ax.set_xticks(range(5),cats);ax.set_ylim(0,1550)
    _base_style(ax,"Current-text extraction inventory","Unverified extracted candidates")
    ax.text(.01,-.22,"All counts are machine-extracted candidates requiring structural/source review; none are automatically verified.",transform=ax.transAxes,fontsize=9,color="#64748b")
    _save(fig,"provision_verification_inventory.png")

    # Status chart uses the generated version dataset's explicit status field.
    # It intentionally counts the six canonical records alongside extracted
    # snapshot/event candidates; their different record types are disclosed.
    version_counts = metrics["version_status_counts"]
    status_names = ["Verified", "Partially verified", "Unverified"]
    status_keys = ["verified", "partially_verified", "unverified"]
    status_values = [version_counts.get(k, 0) for k in status_keys]
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars = ax.bar(range(3), status_values, color=["#0f766e", "#f59e0b", "#94a3b8"])
    for bar, value in zip(bars, status_values):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+max(status_values)*.015,
                f"{value:,}", ha="center", fontsize=10)
    ax.set_xticks(range(3), status_names); ax.set_yscale("log"); ax.set_ylim(1, 5000)
    _base_style(ax, "Provision-version record status", "Records (log scale)")
    ax.text(.01, -.27, f"{version_counts['verified']} verified + {version_counts['partially_verified']} partial canonical records; generated candidates remain unverified.", transform=ax.transAxes, fontsize=8.5, color="#64748b")
    _save(fig, "version_verification_status.png")

    status_order=["correct","partial","incorrect","abstention","appropriate_abstention"]
    fig, ax=plt.subplots(figsize=(8.8,4.8))
    colors={"correct":"#0f766e","partial":"#f59e0b","incorrect":"#b91c1c","abstention":"#64748b","appropriate_abstention":"#4f46e5"}
    bottoms=np.zeros(3)
    for status in status_order:
        def chart_class(value):
            if value == "correct": return "correct"
            if value.startswith("partial"): return "partial"
            if value.startswith("incorrect"): return "incorrect"
            if value == "appropriate_abstention": return "appropriate_abstention"
            if value == "abstention": return "abstention"
            raise ValueError(f"Unmapped held-out judgment: {value}")
        vals=[sum(1 for q in HELDOUT_JUDGMENTS.values() if chart_class(q[s])==status) for s in systems]
        if not any(vals):continue
        ax.bar(x,vals,bottom=bottoms,color=colors[status],label=status.replace("_"," "))
        for xx,val,base in zip(x,vals,bottoms):
            if val:ax.text(xx,base+val/2,str(val),ha="center",va="center",color="white",fontsize=9,fontweight="bold")
        bottoms+=np.array(vals)
    ax.set_xticks(x,[LABELS[s] for s in systems]);ax.set_ylim(0,11)
    _base_style(ax,"Prospective set response adjudication","Question count (n=10/system)")
    ax.legend(frameon=False,ncol=3,fontsize=8)
    ax.text(.01,-.22,"Manual classes from saved Q033–Q042 outputs; partials and appropriate evidence abstentions are shown separately.",transform=ax.transAxes,fontsize=9,color="#64748b")
    _save(fig,"heldout_error_categories.png")

    fig, ax=plt.subplots(figsize=(9,4.8))
    xx=np.arange(3);ww=.35
    dev_rates=[dev[s]["strict_correct"]/dev[s]["eligible"]*100 for s in systems]
    hold_rates=[held[s]["strict_correct"]/held[s]["eligible"]*100 for s in systems]
    ax.bar(xx-ww/2,dev_rates,width=ww,color=[COLORS[s] for s in systems],alpha=.5,label="Development Q001–Q032 eligible (n=25)")
    ax.bar(xx+ww/2,hold_rates,width=ww,color=[COLORS[s] for s in systems],label="Prospective Q033–Q042 (n=10)")
    ax.set_xticks(xx,[LABELS[s] for s in systems]);ax.set_ylim(0,80)
    for i,v in enumerate(dev_rates):ax.text(i-ww/2,v+1,f"{v:.0f}%",ha="center",fontsize=8)
    for i,v in enumerate(hold_rates):ax.text(i+ww/2,v+1,f"{v:.0f}%",ha="center",fontsize=8)
    _base_style(ax,"Development and prospective question sets","Strict answer correctness (%)")
    ax.legend(frameon=False,fontsize=8)
    ax.text(.01,-.22,"Q033–Q042 scoring is a new conservative manual adjudication; this set is not independent or blinded.",transform=ax.transAxes,fontsize=9,color="#64748b")
    _save(fig,"development_vs_prospective.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    final = json.loads(DEV_SUMMARY.read_text(encoding="utf-8"))
    coverage = json.loads((ROOT / "processed" / "full_corpus" / "coverage_report.json").read_text(encoding="utf-8"))
    bench = json.loads(BENCHMARK.read_text(encoding="utf-8"))
    run_summary = json.loads((HELDOUT_ROOT / "summary.json").read_text(encoding="utf-8"))
    held_records = {s: read_jsonl(HELDOUT_ROOT / f"{s}.jsonl") for s in ("system_a", "system_b", "system_c")}
    sys_held = {}
    for system, rows in held_records.items():
        judgments=[HELDOUT_JUDGMENTS[row["question_id"]][system] for row in rows]
        correct=sum(value=="correct" for value in judgments)
        answered=sum(value not in {"abstention","appropriate_abstention","incorrect_content_refusal"} for value in judgments)
        sys_held[system]={
            "eligible":len(rows),"strict_correct":correct,"strict_accuracy":correct/len(rows),
            "answered_substantive":answered,"answered_only_correct":correct,
            "answered_only_accuracy":correct/answered if answered else None,
            "content_refusals":sum("abstention" in value or value=="incorrect_content_refusal" for value in judgments),
            "run_failures":sum(row["status"]=="failed" for row in rows),
            "run_level_abstentions":sum(row["status"]=="abstained" for row in rows),
            "mean_wrapper_execution_seconds":sum(row.get("execution_time_seconds",0) for row in rows)/len(rows),
            "judgments":dict(zip([r["question_id"] for r in rows],judgments)),
        }
    # The chart/report denominator treats appropriate abstentions as incorrect
    # for strict substantive accuracy, while retaining their separate class.
    adjudicated_rows = read_csv(ADJUDICATED)
    temporal_questions = {f"Q{number:03d}" for number in range(21, 32)}
    temporal_rows = [row for row in adjudicated_rows if row["question_id"] in temporal_questions]
    temporal = {}
    citation_metrics = {"system_b": {}, "system_c": {}}
    for system in SYSTEMS:
        system_rows = [row for row in temporal_rows if row["system"] == system]
        validity_values = [row["temporal_validity_primary"] for row in system_rows]
        temporal[system] = {
            "correct": sum(value == "pass" for value in validity_values),
            "denominator": sum(value not in {"", "not_scored", "not_temporal_subset"} for value in validity_values),
        }
    citation_columns = {"system_b": "B_citation_support_adjudicated", "system_c": "C_answer_citation_support"}
    for system, column in citation_columns.items():
        assessments = [row[column] for row in temporal_rows if row["system"] == system]
        citation_metrics[system] = {
            "fully_supported": sum(value.startswith("fully_supported") for value in assessments),
            "denominator": len(assessments),
        }
    dev_metrics={}
    for key,value in final["system_metrics"].items():
        dev_metrics[key]={k:value[k] for k in ("eligible","strict_correct","strict_accuracy","incorrect_substantive","answer_content_abstentions","answered_substantive","answered_only_correct","answered_only_accuracy","mean_wrapper_execution_seconds","median_wrapper_execution_seconds")}
    version_dataset = json.loads((ROOT / "processed" / "full_corpus" / "provision_versions.json").read_text(encoding="utf-8"))
    version_status_counts = {status: sum(row.get("verification_status") == status for row in version_dataset["records"])
                             for status in ("verified", "partially_verified", "unverified")}
    metrics={
        "scope":"Saved Article 174 and development experiment outputs only; not a full-Constitution experiment.",
        "development_benchmark":dev_metrics,
        "article174_development_temporal_subset":temporal,
        "article174_development_citations":{**citation_metrics,"system_a":"not applicable; no citations by design"},
        "prospective_held_out_article174":sys_held,
        "held_out_execution":{"execution_id":run_summary["execution_id"],"manifest_id":run_summary["manifest_id"],"counts":run_summary["counts"],"per_system_counts":run_summary["per_system_counts"],"answer_judgments":"manually adjudicated against key facts; see heldout_per_question_scores.csv"},
        "full_corpus_evaluation":{"new_questions_executed":0,"reason":"No additional Article version records have verified temporal evidence; current extraction candidates are unverified. No experiment was fabricated or run."},
        "temporal_version_selection":{"development_Q021_Q031":"11/11 citations mapped to expected version passages; direct selector telemetry was not persisted in benchmark JSONL.","prospective_Q033_Q042":"Temporal citation IDs map to expected date versions; runner records omit selected_version_ids, so this is citation-based proxy evidence, not direct selection telemetry."},
        "latency":{"development_scope":final["latency_scope"],"held_out_mean_wrapper_seconds":{k:v["mean_wrapper_execution_seconds"] for k,v in sys_held.items()},"api_usage":"Unavailable; tokens/cost are not present in saved raw run records."},
        "inventory_coverage":coverage,
        "version_status_counts":{**version_status_counts,"total":len(version_dataset["records"]),"source":"processed/full_corpus/provision_versions.json explicit status fields"},
        "benchmark_counts":{"development_total":32,"development_eligible":25,"development_pending":7,"prospective_heldout":len(bench["questions"])},
        "score_definition":"Strict answer correctness requires all requested key facts and no material contradiction. Answered-only accuracy uses substantive-answer rows only. Appropriate refusals remain abstentions and count as not correct in strict accuracy.",
        "limitations":["Only two verified Article 174 versions are available to System C.","Q033-Q042 are prospective but not independent or blinded; Article 174 was used to develop and debug System C.","There are no full-Constitution temporal experiments.","Some citation/retrieval fields are absent from the held-out runner JSONL.","Manual held-out judgments are small-sample adjudications, not independent legal review."],
    }
    (OUT/"metrics.json").write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

    score_rows=[]
    q_by={q["question_id"]:q for q in bench["questions"]}
    for system,rows in held_records.items():
        for row in rows:
            qid=row["question_id"]; judgment=HELDOUT_JUDGMENTS[qid][system]; q=q_by[qid]
            score_rows.append({"question_id":qid,"question":q["question"],"reference_date":q["reference_date"],"expected_version_id":q["expected_version_id"],"system":system,"run_status":row["status"],"manual_judgment":judgment,"strict_correct":judgment=="correct","content_refusal":judgment in {"abstention","appropriate_abstention","incorrect_content_refusal"},"answer":row.get("raw_answer"),"execution_time_seconds":row.get("execution_time_seconds"),"scoring_note":"Manual conservative key-fact judgment; raw output preserved in the original run directory."})
    with (OUT/"heldout_per_question_scores.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(score_rows[0]));w.writeheader();w.writerows(score_rows)

    comparison=[]
    for sys in SYSTEMS:
        d=dev_metrics[sys];h=sys_held[sys]
        c_abstentions = len(final["system_c_run_level_abstentions"]) if sys=="system_c" and isinstance(final.get("system_c_run_level_abstentions"), list) else "not separately reported"
        comparison.append({"system":sys,"dataset":"development eligible Q001-Q032","eligible":d["eligible"],"strict_correct":d["strict_correct"],"strict_accuracy":d["strict_accuracy"],"answered_only_correct":d["answered_only_correct"],"answered_only_accuracy":d["answered_only_accuracy"],"run_level_abstentions":c_abstentions if sys=="system_c" else "not reported as a count in summary","content_refusals":d["answer_content_abstentions"],"citation_support":"see per-system/source scope; not a common A/B/C metric"})
        comparison.append({"system":sys,"dataset":"prospective held-out Q033-Q042","eligible":h["eligible"],"strict_correct":h["strict_correct"],"strict_accuracy":h["strict_accuracy"],"answered_only_correct":h["answered_only_correct"],"answered_only_accuracy":h["answered_only_accuracy"],"run_level_abstentions":h["run_level_abstentions"],"content_refusals":h["content_refusals"],"citation_support":"retrieval/citation completeness not fully measurable from wrapper output"})
    with (OUT/"comparison.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(comparison[0]));w.writeheader();w.writerows(comparison)

    make_charts(metrics,coverage)
    manifest_paths=[DEV_SUMMARY,DEV_TEMPORAL,ADJUDICATED,TEACHER_REPORT,BENCHMARK,
                    HELDOUT_ROOT/"manifest.json",HELDOUT_ROOT/"summary.json",
                    HELDOUT_ROOT/"system_a.jsonl",HELDOUT_ROOT/"system_b.jsonl",HELDOUT_ROOT/"system_c.jsonl",
                    ROOT/"processed/canonical/article_versions_pilot.json",ROOT/"processed/full_corpus/coverage_report.json"]
    experiment_manifest={"manifest_version":"1.0","generated_from_saved_runs_only":True,"live_api_calls":0,"static_index_rebuilt":False,
        "source_files":[{"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p)} for p in manifest_paths],
        "development_execution_id":final["execution_id"],"development_manifest_id":final["manifest_id"],
        "prospective_execution_id":run_summary["execution_id"],"prospective_manifest_id":run_summary["manifest_id"],
        "static_index_snapshot":final["static_index_snapshot"],"development_eligible_ids":final["eligible_question_ids"],
        "development_pending_ids":final["pending_skipped_question_ids"],"prospective_heldout_ids":[q["question_id"] for q in bench["questions"]],
        "system_configuration":"Gemini shared configuration recorded in existing run manifests; no new generation settings were introduced.",
        "selection_caveat":"Prospective set is not independent/blinded. No full-corpus experiment was executed.",
        "output_paths":["metrics.json","comparison.csv","error_analysis.md","result_analysis.md","heldout_per_question_scores.csv","charts/"]}
    (OUT/"experiment_manifest.json").write_text(json.dumps(experiment_manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    write_reports(metrics,final,run_summary,coverage)
    print(f"Wrote saved-run analysis: {len(score_rows)} held-out score rows; charts={len(list(CHARTS.glob('*.png')))}")


def write_reports(metrics,final,held_summary,coverage):
    (OUT/"error_analysis.md").write_text(f"""# Error analysis — saved project runs

## Development benchmark

The final development run has 25 eligible questions. Strict counts from the frozen summary are A {metrics['development_benchmark']['system_a']['strict_correct']}/25, B {metrics['development_benchmark']['system_b']['strict_correct']}/25, and C {metrics['development_benchmark']['system_c']['strict_correct']}/25. These are answer correctness scores, not temporal validity scores.

On Article 174 temporal questions Q021–Q031, adjudicated temporal validity is A 7/11, B 5/11, and C 11/11. C's selected-version claim is supported by the citation-ID audit; the benchmark wrapper did not persist separate selector telemetry. System B's five answer-content refusals and retrieval gaps on the original version limit its result. Its citations were all resolved where present, with 14 fully supported and 4 partially supported among 18 citation-bearing answers in the full development set.

## Prospective Article 174 set

Run `{held_summary['execution_id']}` completed 30/30 system-question executions, with zero run failures and zero wrapper-level abstentions. The raw wrappers recorded content refusals separately: A 1, B 7, C 3. C's Q040–Q042 refusals are appropriate evidence-limited responses: those questions request comparisons with original Article 174, while the date-eligible retrieved replacement version alone cannot support the original side. A's Q042 uncertainty and B's seven refusals are content-level behavior, not runner failures.

Manual strict answer judgments in `heldout_per_question_scores.csv` use all required key facts and no material contradiction. They score A {metrics['prospective_held_out_article174']['system_a']['strict_correct']}/10, B {metrics['prospective_held_out_article174']['system_b']['strict_correct']}/10, C {metrics['prospective_held_out_article174']['system_c']['strict_correct']}/10. C's date-version evidence IDs map to the expected version for all ten dates, but that proxy does not show that C can answer two-version comparison questions. Citation completeness and B top-k recall cannot be fully reconstructed from wrapper JSONL.

## Data and provenance errors

- A Q033 denies original numbered clauses, contrary to visually inspected original Article 174.
- A Q040 places the original summoning power in clause (1) and attributes substitution to the Seventh Amendment.
- A Q038 includes a false additional history about the 38th/44th Amendments; its two operative answer points are present, but strict scoring treats the material extra claim as incorrect.
- A Q041 paraphrases the word order of the original phrase rather than quoting it exactly; marked partial in the conservative held-out adjudication.
- B often retrieved replacement text for questions requiring the original 1949 wording. Its wrapper export does not save full top-k passages, limiting independent recall@k assessment.
- C Q040–Q042 has correct date-version citation evidence but lacks the original comparator and abstains. Correct date-version selection does not fulfill the comparative answer.
- The Q033–Q042 result is prospective by wording only, not independent or blinded. Article 174 was already used to develop and test System C.

## Non-findings

No new benchmark, live API call, or rerun was performed. No new full-Constitution answer accuracy, temporal accuracy, or retrieval recall is available.
""",encoding="utf-8")

    dev=metrics['development_benchmark']; held=metrics['prospective_held_out_article174']
    (OUT/"result_analysis.md").write_text(f"""# Results analysis — Indian Constitution Temporal QA

## Objective and conditions

The project asks whether temporal, evidence-grounded retrieval can improve date-valid legal answers relative to a base LLM and fixed-corpus Static RAG. A receives the question/date without retrieval; B searches the frozen static index; C filters verified canonical versions by legal interval and evidence cutoff before retrieval. The frozen index snapshot is `{final['static_index_snapshot']}`.

## Results observed

| Set / metric | System A | System B | System C |
|---|---:|---:|---:|
| Development strict answer accuracy, 25 eligible | {dev['system_a']['strict_correct']}/25 ({dev['system_a']['strict_accuracy']*100:.1f}%) | {dev['system_b']['strict_correct']}/25 ({dev['system_b']['strict_accuracy']*100:.1f}%) | {dev['system_c']['strict_correct']}/25 ({dev['system_c']['strict_accuracy']*100:.1f}%) |
| Development answered-only accuracy | {dev['system_a']['answered_only_correct']}/{dev['system_a']['answered_substantive']} ({dev['system_a']['answered_only_accuracy']*100:.1f}%) | {dev['system_b']['answered_only_correct']}/{dev['system_b']['answered_substantive']} ({dev['system_b']['answered_only_accuracy']*100:.1f}%) | {dev['system_c']['answered_only_correct']}/{dev['system_c']['answered_substantive']} ({dev['system_c']['answered_only_accuracy']*100:.1f}%) |
| Article 174 temporal validity Q021–Q031 | 7/11 (63.6%) | 5/11 (45.5%) | 11/11 (100%) |
| Prospective set strict answer accuracy, 10 questions | {held['system_a']['strict_correct']}/10 ({held['system_a']['strict_accuracy']*100:.1f}%) | {held['system_b']['strict_correct']}/10 ({held['system_b']['strict_accuracy']*100:.1f}%) | {held['system_c']['strict_correct']}/10 ({held['system_c']['strict_accuracy']*100:.1f}%) |

Abstentions are not counted as correct in strict accuracy. Answered-only metrics exclude answer-content refusals. C's ten run-level abstentions on the development set are mostly expected version-evidence gaps (Q001–Q009, plus Q032 cutoff); four additional C answers contain evidence-limitation refusals while wrappers completed. In the prospective run, all 30 wrappers completed, while three C responses declined the two-version comparison due to missing original text in eligible retrieved evidence.

## Interpretation

The Q021–Q031 development subset supports the hypothesis for one verified Article and one transition: C's date-version citations align with the expected Article 174 versions, and temporal validity is higher than A and B on these eleven questions. The Q033–Q042 prospective set shows that the versioned system can ground direct Article 174 answers on both sides of the transition, but also that date filtering to one version cannot by itself answer comparison questions requiring both versions. The small prospective set is neither independent nor blinded. It does not establish performance across other Articles.

## Coverage and limits

The consolidated Contents list contains {coverage['current_text_extraction']['contents_article_identifier_candidates']} distinct Article identifier candidates. The body parser yields {coverage['current_text_extraction']['body_article_heading_candidates']} Article heading candidates; {coverage['current_text_extraction']['contents_only_unresolved_placeholders']} Contents-only identifiers have null text, and two body-only identifiers need review. The current-text inventory contains {coverage['expanded_dataset_counts']['current_text_snapshot_candidates']:,} candidates, including Articles, heuristic clauses, Schedules, and Contents placeholders; all remain unverified. The dataset has {coverage['expanded_dataset_counts']['version_dataset_records']:,} records with status counts {metrics['version_status_counts']['verified']} verified, {metrics['version_status_counts']['partially_verified']} partially verified, and {metrics['version_status_counts']['unverified']:,} unverified. Only the two verified Article 174 versions are eligible. The 2026 consolidated PDF is a snapshot, not proof of complete continuous histories. There is no full-Constitution benchmark execution (0 new questions).

Full benchmark Q001–Q032: 25 suitable, 7 pending. Prospective Q033–Q042: 10 executed, but not independent. API usage and token/cost counts are unavailable; recorded latency is wrapper time and is not isolated model latency.

## Reproducibility and figures

Raw runs, manifests, evaluation source files and hashes are listed in `experiment_manifest.json`. Charts in `charts/` are generated from the saved metrics and use the denominators stated in their captions and alt text. No results were invented for unavailable full-corpus experiments.
""",encoding="utf-8")


if __name__ == "__main__":
    main()
