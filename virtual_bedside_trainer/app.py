import streamlit as st
import json
from datetime import datetime
import ui
import storage
import cases
import agents

st.set_page_config(
    page_title="Local Virtual Bedside Trainer",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# SESSION STATE INITIALIZATION
# ==============================================================================

def init_session_state():
    if "session_id" not in st.session_state:
        st.session_state.session_id = storage.generate_session_id()
    if "started_at" not in st.session_state:
        st.session_state.started_at = datetime.now().isoformat()
    if "stage" not in st.session_state:
        st.session_state.stage = "not_started"
    if "visible_chat_history" not in st.session_state:
        st.session_state.visible_chat_history = []
    if "agent_memory" not in st.session_state:
        st.session_state.agent_memory = [] # Full internal transcript
    if "case_state" not in st.session_state:
        st.session_state.case_state = {}
    if "suggested_questions" not in st.session_state:
        st.session_state.suggested_questions = []
    if "debug_logs" not in st.session_state:
        st.session_state.debug_logs = []
    if "view_only_session" not in st.session_state:
        st.session_state.view_only_session = None

init_session_state()
storage.init_storage()

# ==============================================================================
# HELPER: SAVE SESSION
# ==============================================================================

def save_current_session():
    if st.session_state.stage == "not_started":
        return

    case_info = None
    if "active_case" in st.session_state:
        case_info = {
            "title": st.session_state.active_case.title,
            "id": st.session_state.active_case.case_id
        }

    data = {
        "session_id": st.session_state.session_id,
        "case_id": st.session_state.get("active_case", cases.Case(**cases.BUILT_IN_CASES_DATA[0])).case_id,
        "started_at": st.session_state.started_at,
        "stage": st.session_state.stage,
        "case_info": case_info,
        "patient_settings": {
            "personality": st.session_state.get("patient_personality"),
            "health_literacy": st.session_state.get("health_literacy"),
            "language": st.session_state.get("patient_language")
        },
        "transcript": st.session_state.visible_chat_history,
        "case_state": st.session_state.case_state,
        "suggested_questions": [q for q in st.session_state.suggested_questions] if isinstance(st.session_state.suggested_questions, list) else [],
        "checkpoint_answers": st.session_state.get("checkpoint_answers"),
        "final_answer": st.session_state.get("final_answer"),
        "final_report": st.session_state.get("final_report")
    }
    storage.save_session(data)

# ==============================================================================
# ORCHESTRATOR LOGIC
# ==============================================================================

def get_history_context(num_turns=8):
    """Gets the last N turns for the Patient Agent's memory window."""
    history = st.session_state.visible_chat_history
    recent_history = history[-(num_turns*2):] if len(history) > (num_turns*2) else history
    return "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in recent_history])

def get_full_transcript():
    """Gets the entire transcript for State Agent and others."""
    return "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in st.session_state.visible_chat_history])

import re



def is_inappropriate(text: str) -> bool:

    bad_words = {"fuck", "shit", "bitch", "ass", "cunt", "dick", "cock", "pussy", "bastard", "whore", "slut"}

    allowlist = {

        "breast", "nipple", "penis", "testicle", "vagina", "vaginal", "anal", "rectal",

        "stool", "urine", "blood", "sexual", "pregnancy"

    }

    words = set(re.findall(r"\b\w+\b", text.lower()))

    # Check if there is intersection between bad words and the text, but ignore allowlisted words

    found_bad = words.intersection(bad_words)

    return len(found_bad) > 0


def handle_doctor_message(doctor_msg: str):
    if not doctor_msg.strip():
        return

    if is_inappropriate(doctor_msg):
        st.warning("Professionalism warning: Please use appropriate medical language during the simulation.")
        # Optional: could return here if we want to block it entirely, but requirements say "Patient remains in character."

    st.session_state.visible_chat_history.append({"role": "user", "content": doctor_msg})
    save_current_session()

    case = st.session_state.active_case
    personality = st.session_state.patient_personality
    hl = st.session_state.health_literacy
    lang = st.session_state.patient_language

    # 1. Patient Agent
    with st.spinner("Patient is responding..."):
        history_context = get_history_context()
        patient_out = agents.run_patient_agent(case, personality, hl, lang, history_context)

        if not patient_out:
            st.error("Patient agent failed to respond or parse correctly.")
            st.session_state.visible_chat_history.append({"role": "assistant", "content": "I'm sorry, I didn't quite catch that. Could you ask in another way?"})
            return

        st.session_state.visible_chat_history.append({"role": "assistant", "content": patient_out.patient_reply})
        save_current_session()

    # Start background analysis
    with st.spinner("Analyzing reasoning..."):
        full_transcript = get_full_transcript()

        # 2. State Agent
        state_out = agents.run_state_agent(case, full_transcript)
        if state_out:
            st.session_state.case_state = state_out.model_dump()

        # 3. Evaluator Agent
        latest_exchange = f"Doctor: {doctor_msg}\nPatient: {patient_out.patient_reply}"
        eval_out = agents.run_evaluator_agent(case, latest_exchange, "") # Empty visible summary for now

        # 4. Coach Agent
        if eval_out and state_out:
            # We don't display coach directly in chat usually, but we could show a toast or sidebar tip
            coach_out = agents.run_coach_agent(case, eval_out.model_dump_json(), state_out.model_dump_json(), "")
            if coach_out and coach_out.hint_level in ["gentle", "direct"] and coach_out.should_reveal_hint:
                 st.toast(f"💡 Coach Tip: {coach_out.learner_feedback}", icon="💡")

        # 5. Question Generator Agent
        recent_qs = "\n".join([m["content"] for m in st.session_state.visible_chat_history if m["role"] == "user"][-3:])
        if state_out:
            q_out = agents.run_question_generator_agent(case, state_out.model_dump_json(), recent_qs)
            if q_out:
                st.session_state.suggested_questions = [s.model_dump() for s in q_out.suggestions]

        # Checkpoint logic
        turns = len([m for m in st.session_state.visible_chat_history if m["role"] == "user"])
        if turns >= 5 and st.session_state.stage == "interview":
            st.session_state.stage = "checkpoint_ready"

    save_current_session()
    st.rerun()

# ==============================================================================
# MAIN APP LAYOUT
# ==============================================================================

ui.render_safety_disclaimer()

st.title("Local Virtual Bedside Trainer")
st.markdown("Clinical reasoning practice with local LLM virtual patients.")

if st.session_state.view_only_session:
    ui.render_view_only_session()
    st.stop()

# Load all cases
all_cases = cases.load_cases()

# Sidebar
with st.sidebar:
    ui.render_lm_studio_settings()
    if st.session_state.stage == "not_started":
        ui.render_patient_settings()

    if st.button("Reset Session / Start Over"):
        keys = list(st.session_state.keys())
        for k in keys:
            del st.session_state[k]
        st.rerun()

# Tabs
tabs = st.tabs(["Practice", "Checkpoint", "Final Answer", "Feedback Report", "Saved Sessions", "Admin / Case Editor", "Debug"])

with tabs[0]: # Practice
    if st.session_state.stage == "not_started":
        selected_case = ui.render_case_selection(all_cases)
        if st.button("Start Encounter", type="primary"):
            st.session_state.active_case = selected_case
            st.session_state.stage = "interview"
            # Add initial patient message based on opening statement
            st.session_state.visible_chat_history.append({"role": "assistant", "content": selected_case.opening_statement})
            save_current_session()
            st.rerun()

    elif st.session_state.stage in ["interview", "checkpoint_ready", "checkpoint_submitted", "final_ready"]:

        col_main, col_right = st.columns([2, 1])

        with col_main:
            # Case Brief Card
            with st.expander("Case Brief", expanded=False):
                st.write(f"**Setting:** {st.session_state.active_case.setting}")
                st.info(st.session_state.active_case.learner_facing_intro)

            ui.render_chat_history()

            # Handle pending question from suggestions
            pending_q = st.session_state.get("pending_question_to_ask")
            if pending_q:
                st.session_state.pending_question_to_ask = None
                handle_doctor_message(pending_q)

            # Chat input
            user_input = st.chat_input("Ask the patient a question...")
            if user_input:
                handle_doctor_message(user_input)

            if st.session_state.stage == "checkpoint_ready":
                st.info("You have gathered enough initial information. Please proceed to the Checkpoint tab.")

        with col_right:
            ui.render_progress_dashboard()
            ui.render_suggested_questions()
            ui.render_clinical_reasoning_map()

with tabs[1]: # Checkpoint
    if st.session_state.stage in ["checkpoint_ready", "checkpoint_submitted", "final_ready", "completed"]:
        if "checkpoint_answers" not in st.session_state:
            answers = ui.render_checkpoint_tab()
            if answers:
                with st.spinner("Coach is reviewing your checkpoint..."):
                    case = st.session_state.active_case
                    state_summary = json.dumps(st.session_state.get("case_state", {}))
                    checkpoint_out = agents.run_checkpoint_agent(case, answers, state_summary)

                    st.session_state.checkpoint_answers = answers
                    if checkpoint_out:
                        st.session_state.checkpoint_feedback = checkpoint_out.model_dump()
                    st.session_state.stage = "final_ready"
                    save_current_session()
                    st.rerun()
        else:
            st.success("Checkpoint submitted.")
            st.write("**Your Answers:**", st.session_state.checkpoint_answers)
            if "checkpoint_feedback" in st.session_state:
                st.markdown("### Coach Feedback")
                st.info(st.session_state.checkpoint_feedback.get("feedback"))
                st.write("**Strengths:**", ", ".join(st.session_state.checkpoint_feedback.get("strengths", [])))
                st.write("**Gaps:**", ", ".join(st.session_state.checkpoint_feedback.get("gaps", [])))
                st.write("**Recommended Next Focus:**", st.session_state.checkpoint_feedback.get("recommended_next_focus"))

            if st.session_state.stage != "completed":
                st.info("You can continue practicing in the Practice tab, or move to the Final Answer tab when ready.")
    else:
        st.info("The checkpoint will unlock after you ask a few initial questions.")

with tabs[2]: # Final Answer
    if st.session_state.stage in ["final_ready", "completed"] or (st.session_state.stage != "not_started" and len(st.session_state.visible_chat_history) > 2):
        if "final_answer" not in st.session_state:
            final_ans = ui.render_final_answer_tab()
            if final_ans:
                with st.spinner("Generating final feedback report... This may take a minute."):
                    st.session_state.final_answer = final_ans
                    st.session_state.stage = "completed"

                    # Prepare full context
                    full_context = {
                        "transcript": st.session_state.visible_chat_history,
                        "case_truth": st.session_state.active_case.model_dump(),
                        "final_answer": final_ans,
                        "checkpoint_answers": st.session_state.get("checkpoint_answers"),
                        "state_summary": st.session_state.get("case_state")
                    }

                    report_out = agents.run_final_report_agent(st.session_state.active_case, full_context)

                    if report_out:
                        st.session_state.final_report = report_out.model_dump()
                        # Save session data
                        save_current_session()

                        # Prepare session_data for markdown save
                        session_data = {
                            "session_id": st.session_state.session_id,
                            "case_id": st.session_state.active_case.case_id,
                            "started_at": st.session_state.started_at
                        }
                        storage.save_final_report_md(session_data, ui.format_feedback_report_md(st.session_state.final_report))

                    st.rerun()
        else:
            st.success("Final answer submitted.")
            st.write(st.session_state.final_answer)
    else:
        st.info("Conduct the interview first.")

with tabs[3]: # Feedback Report
    ui.render_feedback_report_tab()

with tabs[4]: # Saved Sessions
    ui.render_history_tab()

with tabs[6]: # Debug
    ui.render_debug_tab()

with tabs[5]: # Admin / Case Editor
    ui.render_admin_tab(all_cases)
