import streamlit as st
import json
from typing import Dict, Any, List
import schemas
import storage

def render_safety_disclaimer():
    st.warning("⚠️ **For education and simulation only. Not for diagnosis, treatment, or medical decision-making. Do not enter real patient information.**")

def render_lm_studio_settings():
    st.sidebar.header("LM Studio Settings")
    st.session_state.lm_studio_url = st.sidebar.text_input("Base URL", st.session_state.get("lm_studio_url", "http://localhost:1234/v1"))
    st.session_state.lm_studio_model = st.sidebar.text_input("Model ID", st.session_state.get("lm_studio_model", "medgemma-4b-it"))
    st.session_state.lm_studio_temp = st.sidebar.slider("Temperature", 0.0, 1.0, st.session_state.get("lm_studio_temp", 0.7), 0.1)
    st.session_state.lm_studio_max_tokens = st.sidebar.number_input("Max Tokens", 100, 4096, st.session_state.get("lm_studio_max_tokens", 1024))

    st.session_state.auto_save_enabled = st.sidebar.checkbox("Enable Auto-Save", value=st.session_state.get("auto_save_enabled", True))

    if st.sidebar.button("Test Connection"):
        import requests
        try:
            resp = requests.get(f"{st.session_state.lm_studio_url}/models")
            if resp.status_code == 200:
                models = resp.json().get("data", [])
                if models:
                    model_ids = [m["id"] for m in models]
                    st.sidebar.success(f"Connected! Available models: {', '.join(model_ids)}")
                else:
                    st.sidebar.warning("Connected, but no models found.")
            else:
                st.sidebar.error(f"Error {resp.status_code}: Could not fetch models.")
        except Exception as e:
            st.sidebar.error("Could not connect to LM Studio. Start LM Studio → Developer tab → Start Server.")

def render_case_selection(cases: List[schemas.Case]) -> schemas.Case:
    st.header("Case Selection")

    # Simple filters
    col1, col2, col3 = st.columns(3)

    specialties = list(set([c.specialty for c in cases]))
    difficulties = list(set([c.difficulty for c in cases]))

    selected_specialty = col1.selectbox("Filter by Specialty", ["All"] + specialties)
    selected_difficulty = col2.selectbox("Filter by Difficulty", ["All"] + difficulties)

    filtered_cases = cases
    if selected_specialty != "All":
        filtered_cases = [c for c in filtered_cases if c.specialty == selected_specialty]
    if selected_difficulty != "All":
        filtered_cases = [c for c in filtered_cases if c.difficulty == selected_difficulty]

    case_titles = [c.title for c in filtered_cases]

    if not case_titles:
        st.info("No cases match your filters.")
        return None

    selected_title = st.selectbox("Select a Case", case_titles)
    selected_case = next(c for c in filtered_cases if c.title == selected_title)

    st.markdown("### Case Brief")
    st.write(f"**Setting:** {selected_case.setting}")
    st.write(f"**Difficulty:** {selected_case.difficulty}")
    st.write(f"**Estimated Time:** {selected_case.estimated_time_minutes} minutes")
    st.info(selected_case.learner_facing_intro)

    return selected_case

def render_patient_settings():
    st.sidebar.header("Patient Settings")
    st.session_state.patient_personality = st.sidebar.selectbox(
        "Personality",
        ["Cooperative", "Anxious", "Vague", "Talkative", "Grumpy", "Embarrassed", "Low-detail", "High-detail"],
        index=0
    )
    st.session_state.health_literacy = st.sidebar.selectbox(
        "Health Literacy",
        ["Average", "Low", "High"],
        index=0
    )
    st.session_state.patient_language = st.sidebar.selectbox(
        "Language Style",
        ["English (Default)", "Medical Jargon (Doctor patient)", "Simple English"],
        index=0
    )

def render_chat_history():
    st.markdown("### Patient Encounter")
    for msg in st.session_state.visible_chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

def render_suggested_questions():
    st.markdown("### Suggested Next Questions")
    if not st.session_state.get("suggested_questions"):
        st.info("Ask your first question to get suggestions.")
        return

    for idx, suggestion in enumerate(st.session_state.suggested_questions[:6]): # Limit to 6
        with st.expander(f"**{suggestion.get('priority', 'medium').upper()}**: {suggestion.get('question', '')}"):
            st.write(f"**Category:** {suggestion.get('category', '')}")
            st.write(f"**Why it matters:** {suggestion.get('why_it_matters', '')}")
            # we can't easily prefill st.chat_input, so we use a button that sets a session state variable to trigger sending
            if st.button("Ask this", key=f"ask_sugg_{idx}"):
                st.session_state.pending_question_to_ask = suggestion.get('question')
                st.rerun()

def render_progress_dashboard():
    st.markdown("### Progress Dashboard")

    turns = len([m for m in st.session_state.visible_chat_history if m["role"] == "user"])
    st.write(f"**Questions Asked:** {turns}")

    state = st.session_state.get("case_state", {})
    if state:
        st.progress(state.get("information_revealed_percent", 0) / 100, text="Information Revealed")
        st.progress(state.get("red_flag_completion_percent", 0) / 100, text="Red Flags Checked")

        if state.get("possible_premature_closure"):
            st.warning("Warning: Possible premature closure detected.")
        if state.get("repeated_question_detected"):
            st.warning("Warning: You asked a repeated question.")

def render_clinical_reasoning_map():
    st.markdown("### Clinical Reasoning Map")
    state = st.session_state.get("case_state", {})
    if not state:
        st.info("Start the interview to build the map.")
        return

    st.write("**Learner's Differentials (Estimated):**")
    for diff in state.get("learner_possible_differentials", []):
        st.write(f"- {diff}")

    st.write("**Must-Not-Miss Status:**")
    for status in state.get("must_not_miss_status", []):
        icon = "🔴" if status.get("status") == "not_assessed" else ("🟡" if status.get("status") == "partially_assessed" else "🟢")
        st.write(f"{icon} {status.get('diagnosis')}: {status.get('status').replace('_', ' ').title()}")

def render_checkpoint_tab():
    st.header("Reasoning Checkpoint")
    st.info("Take a moment to reflect on the case before continuing or submitting your final answer.")

    with st.form("checkpoint_form"):
        st.session_state.checkpoint_q1 = st.text_area("1. What are your top 3 differential diagnoses?")
        st.session_state.checkpoint_q2 = st.text_input("2. What dangerous diagnosis must you not miss?")
        st.session_state.checkpoint_q3 = st.text_area("3. What evidence supports your leading diagnosis?")
        st.session_state.checkpoint_q4 = st.text_area("4. What evidence would argue against it?")
        st.session_state.checkpoint_q5 = st.text_input("5. What key question would you ask next?")

        submitted = st.form_submit_button("Submit Checkpoint")
        if submitted:
            return {
                "top_differentials": st.session_state.checkpoint_q1,
                "must_not_miss": st.session_state.checkpoint_q2,
                "evidence_for": st.session_state.checkpoint_q3,
                "evidence_against": st.session_state.checkpoint_q4,
                "next_question": st.session_state.checkpoint_q5
            }
    return None

def render_final_answer_tab():
    st.header("Final Answer")
    st.warning("Submitting this will end the interview and generate your feedback report.")

    with st.form("final_answer_form"):
        st.session_state.final_q1 = st.text_input("Most likely diagnosis:")
        st.session_state.final_q2 = st.text_area("Top 3 differentials:")
        st.session_state.final_q3 = st.text_input("Must-not-miss diagnosis:")
        st.session_state.final_q4 = st.text_area("Evidence supporting your answer:")
        st.session_state.final_q5 = st.text_area("Evidence against alternatives:")
        st.session_state.final_q6 = st.text_area("Red flags ruled out:")
        st.session_state.final_q7 = st.text_area("Next best action (in educational terms):")
        st.session_state.final_q8 = st.slider("Confidence level (%)", 0, 100, 50)
        st.session_state.final_q9 = st.text_input("One thing you would ask if you had one more question:")

        submitted = st.form_submit_button("Submit Final Answer")
        if submitted:
            return {
                "likely_diagnosis": st.session_state.final_q1,
                "differentials": st.session_state.final_q2,
                "must_not_miss": st.session_state.final_q3,
                "evidence_for": st.session_state.final_q4,
                "evidence_against": st.session_state.final_q5,
                "red_flags_ruled_out": st.session_state.final_q6,
                "next_action": st.session_state.final_q7,
                "confidence": st.session_state.final_q8,
                "one_more_question": st.session_state.final_q9
            }
    return None

def format_feedback_report_md(report: dict) -> str:
    md = "# Feedback Report\n\n"

    plan = report.get("personalized_learning_plan", {})
    md += "## PERSONALIZED LEARNING PLAN\n\n"
    md += f"**Main pattern noticed:** {plan.get('main_pattern_noticed', '')}\n\n"

    md += "**Top Learning Priorities:**\n"
    for p in plan.get("top_3_learning_priorities", []):
        md += f"- {p}\n"
    md += "\n"

    md += "**Question templates to practice:**\n"
    for q in plan.get("question_templates_to_practice", []):
        md += f"- {q}\n"
    md += "\n"

    md += f"**Recommended next case type:** {plan.get('recommended_next_case_type', '')}\n\n"
    md += f"**Specific drill for next session:** {plan.get('specific_drill_for_next_session', '')}\n\n"
    md += f"**Reflection prompt:** {plan.get('reflection_prompt', '')}\n\n"

    md += "---\n\n"

    md += f"## Final Score: {report.get('final_score_percent', 0)}%\n\n"

    md += "### Subscores\n"
    subs = report.get("subscores", {})
    for k, v in subs.items():
        md += f"- **{k.replace('_', ' ').title()}:** {v}%\n"
    md += "\n"

    md += f"**Hidden Diagnosis:** {report.get('hidden_diagnosis', '')}\n\n"
    md += "**Expected Differential:** " + ", ".join(report.get("expected_differential", [])) + "\n\n"
    md += "**Must-Not-Miss Diagnoses:** " + ", ".join(report.get("must_not_miss_diagnoses", [])) + "\n\n"

    md += f"**Learner Assessment:** {report.get('learner_final_answer_assessment', '')}\n\n"

    md += "### Reasoning Matrix\n"
    for r in report.get("reasoning_matrix", []):
        md += f"#### {r.get('diagnosis', '')}\n"
        md += f"- **Evidence For:** {', '.join(r.get('evidence_for', []))}\n"
        md += f"- **Evidence Against:** {', '.join(r.get('evidence_against', []))}\n"
        md += f"- **Missed Discriminators:** {', '.join(r.get('missed_discriminators', []))}\n\n"

    md += "### Feedback Details\n"
    md += "**What went well:**\n"
    for w in report.get("what_went_well", []):
        md += f"- {w}\n"
    md += "\n"

    md += "**Missed Key Questions:**\n"
    for m in report.get("missed_key_questions", []):
        md += f"- {m}\n"
    md += "\n"

    md += "**Missed Red Flags:**\n"
    for m in report.get("missed_red_flags", []):
        md += f"- {m}\n"
    md += "\n"

    md += f"**Premature Closure Feedback:** {report.get('premature_closure_feedback', '')}\n\n"

    md += "**Suggested Better Question Sequence:**\n"
    for s in report.get("suggested_better_question_sequence", []):
        md += f"1. {s}\n"
    md += "\n"

    md += f"### Teaching Pearl\n{report.get('teaching_pearl', '')}\n\n"
    md += f"*{report.get('limitations_reminder', '')}*\n"

    return md

def render_feedback_report_tab():
    if not st.session_state.get("final_report"):
        st.info("Submit your final answer to see the feedback report.")
        return

    report = st.session_state.final_report
    md_content = format_feedback_report_md(report)

    st.markdown(md_content)

    st.download_button(
        label="Download Report as Markdown",
        data=md_content,
        file_name="feedback_report.md",
        mime="text/markdown"
    )

    st.download_button(
        label="Download Report as JSON",
        data=json.dumps(report, indent=2),
        file_name="feedback_report.json",
        mime="application/json"
    )

def render_history_tab():
    st.header("Saved Sessions")
    sessions = storage.list_sessions()

    if not sessions:
        st.info("No saved sessions found.")
        return

    for s in sessions:
        with st.expander(f"{s.get('started_at', 'Unknown Time')} - {s.get('case_title', 'Unknown Case')}"):
            st.write(f"**Stage:** {s.get('stage')}")
            st.write(f"**Turns:** {s.get('turns')}")
            if s.get('score'):
                st.write(f"**Score:** {s.get('score')}%")

            col1, col2 = st.columns(2)
            if col1.button("Load Read-Only", key=f"load_{s['filename']}"):
                st.session_state.view_only_session = storage.load_session(s['filepath'])
            if col2.button("Delete Session", key=f"del_{s['filename']}"):
                storage.delete_session(s['filepath'])
                st.rerun()

def render_view_only_session():
    st.header("View Only Session")
    if st.button("Close View Only Mode"):
        st.session_state.view_only_session = None
        st.rerun()

    data = st.session_state.view_only_session
    if not data:
        return

    st.write(f"**Case:** {data.get('case_info', {}).get('title', '')}")
    st.write(f"**Started At:** {data.get('started_at', '')}")

    st.markdown("### Transcript")
    for msg in data.get("transcript", []):
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if data.get("final_report"):
        st.markdown("### Final Report")
        st.markdown(format_feedback_report_md(data["final_report"]))

def render_debug_tab():
    st.header("Debug Information")
    if not st.session_state.get("debug_logs"):
        st.info("No debug logs yet.")
        return

    for log in st.session_state.debug_logs:
        with st.expander(f"{log.get('agent')} - Attempt {log.get('attempt')}"):
            if "error" in log:
                st.error(log["error"])
            if "raw" in log:
                st.text(log["raw"])

def render_admin_tab(all_cases: List[schemas.Case]):
    st.header("Admin / Case Editor")

    st.markdown("### Manage Cases")

    col1, col2 = st.columns(2)
    with col1:
        case_to_edit_title = st.selectbox("Select Case to Edit", [c.title for c in all_cases], key="admin_case_select")
    with col2:
        if st.button("Duplicate Selected Case", key="admin_dup_btn"):
            selected = next(c for c in all_cases if c.title == case_to_edit_title)
            import cases
            cases.duplicate_case(selected)
            st.rerun()

    selected_case = next(c for c in all_cases if c.title == case_to_edit_title)

    st.markdown("### Edit Case Details")

    with st.form("edit_case_form"):
        edited_title = st.text_input("Title", value=selected_case.title)
        edited_symptom = st.text_input("Symptom", value=selected_case.symptom)
        edited_specialty = st.text_input("Specialty", value=selected_case.specialty)
        edited_ward = st.text_input("Ward", value=selected_case.ward)
        edited_difficulty = st.selectbox("Difficulty", ["Beginner", "Intermediate", "Advanced"], index=["Beginner", "Intermediate", "Advanced"].index(selected_case.difficulty) if selected_case.difficulty in ["Beginner", "Intermediate", "Advanced"] else 0)
        edited_intro = st.text_area("Learner Facing Intro", value=selected_case.learner_facing_intro)

        st.markdown("#### Patient Details")
        edited_hidden_dx = st.text_input("Hidden Diagnosis", value=selected_case.hidden_diagnosis)
        edited_symptoms_str = st.text_area("Symptoms (comma separated)", value=", ".join(selected_case.symptoms))

        st.markdown("#### Educational Config")
        edited_red_flags_str = st.text_area("Red Flags to Rule Out (comma separated)", value=", ".join(selected_case.red_flags_to_rule_out))
        edited_pearl = st.text_area("Teaching Pearl", value=selected_case.teaching_pearl)

        if st.form_submit_button("Save Case"):
            import cases
            updated_case_data = selected_case.model_dump()
            updated_case_data["title"] = edited_title
            updated_case_data["symptom"] = edited_symptom
            updated_case_data["specialty"] = edited_specialty
            updated_case_data["ward"] = edited_ward
            updated_case_data["difficulty"] = edited_difficulty
            updated_case_data["learner_facing_intro"] = edited_intro
            updated_case_data["hidden_diagnosis"] = edited_hidden_dx
            updated_case_data["symptoms"] = [s.strip() for s in edited_symptoms_str.split(",") if s.strip()]
            updated_case_data["red_flags_to_rule_out"] = [s.strip() for s in edited_red_flags_str.split(",") if s.strip()]
            updated_case_data["teaching_pearl"] = edited_pearl

            try:
                updated_case = schemas.Case(**updated_case_data)
                cases.save_local_case(updated_case)
                st.success("Case saved locally!")
                st.rerun()
            except Exception as e:
                st.error(f"Validation Error: {e}")

    st.markdown("### Export / Import")
    st.download_button(
        "Export Selected Case JSON",
        data=selected_case.model_dump_json(indent=2),
        file_name=f"{selected_case.case_id}.json",
        mime="application/json"
    )

    st.markdown("---")
    if st.button("Reset Built-in Cases (Deletes Local Edits)"):
        import os
        if os.path.exists("cases_local.json"):
            os.remove("cases_local.json")
        st.success("Local edits removed.")
        st.rerun()
