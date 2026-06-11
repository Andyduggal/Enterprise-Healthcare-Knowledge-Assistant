"""Streamlit interface for the Enterprise Healthcare CSR Assistant."""

import json
import html
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterator, Optional

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator.workflow_orchestrator import WorkflowOrchestrator


PAGE_TITLE = "Enterprise Healthcare CSR Assistant"
STREAM_DELAY_SECONDS = 0.025
RECENT_ACTIVITY_LIMIT = 8
SUPERVISOR_HISTORY_LIMIT = 25

DETAIL_FIELDS = [
    "member_id",
    "status",
    "plan_name",
    "service",
    "covered",
    "copay",
    "coinsurance",
    "deductible_applies",
    "requires_prior_auth",
    "limitations",
    "claim_id",
    "prior_auth_id",
    "service_description",
    "submitted_amount",
    "approved_amount",
    "paid_amount",
    "denial_reason",
    "primary",
    "secondary",
    "tertiary",
    "source",
]


def configure_page() -> None:
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=":hospital:",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        :root {
            --eh-border: #d9e2ec;
            --eh-text: #1f2937;
            --eh-muted: #64748b;
            --eh-panel: #ffffff;
            --eh-soft: #f5f8fb;
            --eh-blue: #1d4e89;
            --eh-green: #18794e;
            --eh-amber: #b7791f;
            --eh-red: #b42318;
        }

        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2rem;
            max-width: 1420px;
        }

        [data-testid="stSidebar"] {
            background: #f8fafc;
            border-right: 1px solid var(--eh-border);
        }

        h1, h2, h3 {
            color: var(--eh-text);
            letter-spacing: 0;
        }

        .eh-header {
            border-bottom: 1px solid var(--eh-border);
            margin-bottom: 1rem;
            padding-bottom: .85rem;
        }

        .eh-kicker {
            color: var(--eh-muted);
            font-size: .86rem;
            font-weight: 700;
            letter-spacing: .04em;
            text-transform: uppercase;
        }

        .eh-title {
            color: #102a43;
            font-size: 2rem;
            font-weight: 750;
            line-height: 1.15;
            margin: .2rem 0;
        }

        .eh-subtitle {
            color: var(--eh-muted);
            font-size: .98rem;
            margin: 0;
        }

        .eh-panel {
            background: var(--eh-panel);
            border: 1px solid var(--eh-border);
            border-radius: 8px;
            padding: 1rem;
        }

        .eh-answer {
            background: #f8fafc;
            border-left: 4px solid var(--eh-blue);
            border-radius: 6px;
            color: #0f172a;
            font-size: 1.05rem;
            line-height: 1.55;
            padding: 1rem;
        }

        .eh-badge {
            border: 1px solid var(--eh-border);
            border-radius: 999px;
            color: #334155;
            display: inline-block;
            font-size: .82rem;
            font-weight: 650;
            margin-right: .35rem;
            padding: .18rem .55rem;
        }

        .eh-badge.ok {
            background: #ecfdf3;
            border-color: #abefc6;
            color: var(--eh-green);
        }

        .eh-badge.warn {
            background: #fffaeb;
            border-color: #fedf89;
            color: var(--eh-amber);
        }

        .eh-badge.danger {
            background: #fef3f2;
            border-color: #fecdca;
            color: var(--eh-red);
        }

        .eh-empty {
            background: var(--eh-soft);
            border: 1px dashed #cbd5e1;
            border-radius: 8px;
            color: var(--eh-muted);
            padding: 1.25rem;
        }

        div[data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid var(--eh-border);
            border-radius: 8px;
            padding: .8rem 1rem;
        }

        .stButton > button {
            border-radius: 7px;
            font-weight: 650;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_orchestrator() -> WorkflowOrchestrator:
    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = WorkflowOrchestrator()
    return st.session_state.orchestrator


def init_state() -> None:
    defaults = {
        "last_result": None,
        "conversation_history": [],
        "member_id": "MEM001",
        "dob": "1985-03-15",
        "dos": "",
        "question": "",
        "stream_answer_run_id": None,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def page_header() -> None:
    st.markdown(
        """
        <div class="eh-header">
            <div class="eh-kicker">Healthcare Operations Workbench</div>
            <div class="eh-title">Enterprise Healthcare CSR Assistant</div>
            <p class="eh-subtitle">
                Deterministic workflow routing for eligibility, COB, benefits, claims,
                prior authorization, and supervisor review.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar() -> str:
    with st.sidebar:
        st.markdown("### Workspace")
        role = st.radio("Role", ["CSR", "Supervisor"], horizontal=False)
        st.markdown("---")
        st.markdown("### Demo Members")
        st.caption("Use these examples for fast validation.")
        st.code(
            "MEM001 / 1985-03-15\n"
            "MEM002 / 1990-07-22\n"
            "MEM003 / 1978-11-30",
            language="text",
        )
        st.markdown("### Workflow IDs")
        st.code("CLM001\nPA001", language="text")
    return role


def render_input_panel(orchestrator: WorkflowOrchestrator) -> None:
    st.markdown("#### Request")
    st.text_input("Member ID", key="member_id", placeholder="MEM001")
    st.text_input("Date of birth", key="dob", placeholder="1985-03-15")
    st.text_input("Date of service", key="dos", placeholder="Optional")
    st.text_area(
        "CSR question",
        key="question",
        height=125,
        placeholder="Ask about eligibility, benefits, claims, COB, or prior auth.",
    )

    run_col, clear_col = st.columns([2, 1])
    with run_col:
        run = st.button("Run Assistant", type="primary", use_container_width=True)
    with clear_col:
        clear = st.button("Clear", use_container_width=True)

    if clear:
        st.session_state.last_result = None
        st.session_state.stream_answer_run_id = None
        st.session_state.question = ""
        st.session_state.dos = ""
        st.rerun()

    if run:
        if not st.session_state.question.strip():
            st.error("Enter a CSR question before running the workflow.")
            return

        result = run_assistant(orchestrator)
        st.session_state.last_result = result
        st.session_state.stream_answer_run_id = result.get("run_id")
        append_conversation_history(result)


def run_assistant(orchestrator: WorkflowOrchestrator) -> Dict[str, Any]:
    """Run the orchestrator using sanitized form state."""
    with st.spinner("Routing and running workflow..."):
        return orchestrator.process_question(
            member_id=st.session_state.member_id.strip() or None,
            date_of_birth=st.session_state.dob.strip() or None,
            question=st.session_state.question.strip(),
            date_of_service=st.session_state.dos.strip() or None,
            csr_id="CSR-DEMO",
        )


def append_conversation_history(result: Dict[str, Any]) -> None:
    st.session_state.conversation_history.append(
        {
            "timestamp": datetime.now(),
            "run_id": result.get("run_id"),
            "member_id": st.session_state.member_id.strip(),
            "question": st.session_state.question.strip(),
            "intent": result["intent"],
            "human_review_needed": result["human_review_needed"],
        }
    )


def status_badge(label: str, value: str, state: str = "") -> None:
    cls = f"eh-badge {state}".strip()
    st.markdown(
        f'<span class="{cls}">{label}: {value}</span>',
        unsafe_allow_html=True,
    )


def render_streaming_answer(text: str, run_id: Optional[int]) -> None:
    should_stream = (
        run_id is not None
        and st.session_state.get("stream_answer_run_id") == run_id
    )
    if not should_stream:
        st.markdown(
            f'<div class="eh-answer">{html.escape(text)}</div>',
            unsafe_allow_html=True,
        )
        return

    placeholder = st.empty()
    for rendered in stream_words(text):
        placeholder.markdown(
            f'<div class="eh-answer">{html.escape(rendered)}</div>',
            unsafe_allow_html=True,
        )

    st.session_state.stream_answer_run_id = None


def stream_words(text: str) -> Iterator[str]:
    """Yield progressively longer text chunks for a readable streaming effect."""
    rendered = ""
    for word in text.split():
        rendered = f"{rendered} {word}".strip()
        yield rendered
        time.sleep(STREAM_DELAY_SECONDS)


def render_result(
    result: Optional[Dict[str, Any]],
    orchestrator: WorkflowOrchestrator,
) -> None:
    st.markdown("#### Assistant Result")
    if not result:
        st.markdown(
            """
            <div class="eh-empty">
                Run a workflow to see the CSR answer, evidence, audit trail, and export.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    response = result.get("response") or {}
    review_state = "danger" if result.get("human_review_needed") else "ok"
    review_label = "Required" if result.get("human_review_needed") else "Not required"

    meta_cols = st.columns(4)
    with meta_cols[0]:
        status_badge("Run", str(result.get("run_id", "N/A")))
    with meta_cols[1]:
        status_badge("Intent", format_label(result.get("intent")))
    with meta_cols[2]:
        status_badge("Workflow", response.get("workflow", "Standard"))
    with meta_cols[3]:
        status_badge("Review", review_label, review_state)

    render_streaming_answer(
        result.get("csr_ready", "No answer available."),
        result.get("run_id"),
    )

    if result.get("human_review_needed"):
        st.warning("This case has been added to the supervisor review queue.")

    tab_summary, tab_evidence, tab_audit, tab_feedback = st.tabs(
        ["Details", "Evidence", "Audit", "Feedback"]
    )

    with tab_summary:
        render_detail_grid(response)

    with tab_evidence:
        evidence = response.get("evidence") or []
        if not evidence:
            st.info("No policy evidence was returned for this workflow.")
        for item in evidence:
            with st.container(border=True):
                st.markdown(f"**{item.get('section', 'Policy evidence')}**")
                st.caption(
                    f"Source: {item.get('source', 'N/A')} | "
                    f"Mode: {item.get('retrieval_mode', 'lookup')} | "
                    f"Score: {item.get('score', 'N/A')}"
                )
                st.write(item.get("citation", ""))

    with tab_audit:
        st.json(
            {
                "run_id": result.get("run_id"),
                "intent": result.get("intent"),
                "human_review_needed": result.get("human_review_needed"),
                "response": response,
            },
            expanded=False,
        )
        st.download_button(
            "Download case summary",
            build_case_summary(result),
            file_name=f"case_summary_{result.get('run_id', 'latest')}.md",
            mime="text/markdown",
        )

    with tab_feedback:
        run_id = result.get("run_id")
        helpful = st.radio(
            "Was this answer helpful?",
            ["Helpful", "Not helpful"],
            horizontal=True,
            key=f"feedback_choice_{run_id}",
        )
        notes = st.text_area(
            "Feedback notes",
            key=f"feedback_notes_{run_id}",
            height=90,
            placeholder="Optional notes for model/workflow improvement.",
        )
        if st.button("Save feedback", key=f"feedback_save_{run_id}"):
            if not run_id:
                st.error("This response does not have a run ID.")
            else:
                orchestrator.persistence_service.save_feedback(
                    run_id=run_id,
                    was_helpful=helpful == "Helpful",
                    feedback_text=notes,
                )
                st.success("Feedback saved.")


def render_detail_grid(response: Dict[str, Any]) -> None:
    rows = []
    for key in DETAIL_FIELDS:
        value = response.get(key)
        if value not in (None, "", []):
            rows.append({"Field": format_label(key), "Value": value})

    if rows:
        st.table(rows)
    else:
        st.info("No additional detail fields were returned.")


def render_recent_activity(orchestrator: WorkflowOrchestrator) -> None:
    st.markdown("#### Recent Activity")
    member_filter = st.session_state.member_id.strip() or None
    runs = orchestrator.persistence_service.get_recent_runs(
        member_id=member_filter,
        limit=RECENT_ACTIVITY_LIMIT,
    )
    if not runs:
        st.caption("No persisted activity for this member yet.")
        return

    table = [
        {
            "Run": item["run_id"],
            "Time": item["created_at"],
            "Intent": format_label(item["intent"]),
            "Review": "Yes" if item["human_review_needed"] else "No",
            "Question": item["question"],
        }
        for item in runs
    ]
    st.dataframe(table, hide_index=True, use_container_width=True)


def supervisor_view(orchestrator: WorkflowOrchestrator) -> None:
    summary = orchestrator.persistence_service.get_observability_summary()
    st.markdown("### Supervisor Console")

    metric_cols = st.columns(5)
    metric_cols[0].metric("Total runs", summary["total_runs"])
    metric_cols[1].metric("Open reviews", summary["open_reviews"])
    metric_cols[2].metric(
        "Review rate", f"{summary['human_review_rate'] * 100:.1f}%"
    )
    metric_cols[3].metric("Feedback", summary["feedback_total"])
    metric_cols[4].metric("Helpful rate", f"{summary['helpful_rate'] * 100:.1f}%")

    queue_tab, metrics_tab, history_tab = st.tabs(
        ["Review Queue", "Workflow Metrics", "Recent Runs"]
    )

    with queue_tab:
        queue = orchestrator.persistence_service.get_human_review_queue()
        if not queue:
            st.success("No pending review cases.")
        for case in queue:
            with st.expander(
                f"Review {case['review_id']} | {format_label(case['intent'])} | "
                f"{case['question'][:80]}"
            ):
                left, right = st.columns([2, 1])
                with left:
                    st.write(f"**Member:** {case.get('member_id') or 'N/A'}")
                    st.write(f"**Question:** {case['question']}")
                    st.write(f"**Reason:** {case.get('reason') or 'Manual review'}")
                    st.caption(f"Created: {case['created_at']}")
                with right:
                    reviewer = st.text_input(
                        "Reviewer",
                        value="Supervisor",
                        key=f"reviewer_{case['review_id']}",
                    )
                    notes = st.text_area(
                        "Resolution notes",
                        key=f"notes_{case['review_id']}",
                        height=85,
                    )
                    if st.button("Resolve", key=f"resolve_{case['review_id']}"):
                        orchestrator.persistence_service.resolve_review_case(
                            case["review_id"], reviewer, notes
                        )
                        st.success("Review case resolved.")
                        st.rerun()

    with metrics_tab:
        by_intent = summary["runs_by_intent"]
        if by_intent:
            st.bar_chart(
                {"count": {format_label(row["intent"]): row["count"] for row in by_intent}}
            )
            st.dataframe(by_intent, hide_index=True, use_container_width=True)
        else:
            st.info("No workflow metrics yet.")

    with history_tab:
        recent = orchestrator.persistence_service.get_recent_runs(
            limit=SUPERVISOR_HISTORY_LIMIT
        )
        if not recent:
            st.info("No recent runs yet.")
        else:
            st.dataframe(
                [
                    {
                        "Run": item["run_id"],
                        "Created": item["created_at"],
                        "Member": item.get("member_id") or "N/A",
                        "Intent": format_label(item["intent"]),
                        "Review": "Yes" if item["human_review_needed"] else "No",
                        "Question": item["question"],
                    }
                    for item in recent
                ],
                hide_index=True,
                use_container_width=True,
            )


def format_label(value: Optional[str]) -> str:
    if value is None:
        return "N/A"
    return str(value).replace("_", " ").title()


def build_case_summary(result: Dict[str, Any]) -> str:
    response = result.get("response") or {}
    lines = [
        "# CSR Case Summary",
        "",
        f"- Run ID: {result.get('run_id', 'N/A')}",
        f"- Intent: {format_label(result.get('intent'))}",
        f"- Workflow: {response.get('workflow', 'Standard')}",
        f"- Human review needed: {result.get('human_review_needed')}",
        "",
        "## Answer",
        "",
        result.get("csr_ready", "No answer available."),
        "",
        "## Response Data",
        "",
        "```json",
        json.dumps(response, indent=2),
        "```",
    ]
    return "\n".join(lines)


def csr_view(orchestrator: WorkflowOrchestrator) -> None:
    left, right = st.columns([0.95, 1.45], gap="large")
    with left:
        render_input_panel(orchestrator)
        st.divider()
        render_recent_activity(orchestrator)
    with right:
        render_result(st.session_state.last_result, orchestrator)


def main() -> None:
    configure_page()
    init_state()
    orchestrator = get_orchestrator()
    page_header()
    role = sidebar()

    if role == "CSR":
        csr_view(orchestrator)
    else:
        supervisor_view(orchestrator)


if __name__ == "__main__":
    main()
