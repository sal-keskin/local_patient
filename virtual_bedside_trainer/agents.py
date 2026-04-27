import json
import re
from openai import OpenAI
from typing import Any, Dict, Optional, Tuple, Type
from pydantic import BaseModel, ValidationError
import traceback
import streamlit as st

import prompts
from schemas import (
    PatientAgentOutput,
    StateAgentOutput,
    EvaluatorAgentOutput,
    CoachAgentOutput,
    QuestionGeneratorOutput,
    CheckpointOutput,
    FinalReportOutput
)

def strip_markdown_fences(text: str) -> str:
    """Removes markdown formatting blocks like ```json ... ```"""
    text = re.sub(r"^```[a-zA-Z]*\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n```$", "", text, flags=re.MULTILINE)
    return text.strip()

def extract_json_object(text: str) -> str:
    """Attempts to extract the first JSON object from a string."""
    start_idx = text.find('{')
    end_idx = text.rfind('}')
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        return text[start_idx:end_idx + 1]
    return text

def safe_parse_json(raw_text: str, model_class: Type[BaseModel]) -> Tuple[Optional[BaseModel], Optional[str]]:
    """Attempts to parse JSON and validate with Pydantic."""
    cleaned_text = strip_markdown_fences(raw_text)
    extracted_json = extract_json_object(cleaned_text)

    try:
        data = json.loads(extracted_json)
        validated_data = model_class(**data)
        return validated_data, None
    except json.JSONDecodeError as e:
        return None, f"JSON Decode Error: {str(e)}\nRaw text: {raw_text}"
    except ValidationError as e:
        return None, f"Pydantic Validation Error: {str(e)}\nParsed data: {extracted_json}"
    except Exception as e:
        return None, f"Unexpected Error: {str(e)}"

def call_llm(system_prompt: str, user_payload: str) -> str:
    """Calls the local LM Studio instance."""
    base_url = st.session_state.get("lm_studio_url", "http://localhost:1234/v1")
    api_key = "lm-studio"
    model_name = st.session_state.get("lm_studio_model", "medgemma-4b-it")
    temperature = st.session_state.get("lm_studio_temp", 0.7)
    max_tokens = st.session_state.get("lm_studio_max_tokens", 1024)

    client = OpenAI(base_url=base_url, api_key=api_key)

    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_payload}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"Error calling LLM: {str(e)}")
        return ""

def call_agent_with_retry(system_prompt: str, user_payload: str, model_class: Type[BaseModel], retries: int = 1) -> Tuple[Optional[BaseModel], str]:
    """Calls an agent, attempts to parse JSON, and retries if needed."""
    for attempt in range(retries + 1):
        raw_output = call_llm(system_prompt, user_payload)

        # Log raw output for debug
        if "debug_logs" not in st.session_state:
            st.session_state.debug_logs = []
        st.session_state.debug_logs.append({
            "agent": model_class.__name__,
            "attempt": attempt + 1,
            "raw": raw_output
        })

        if not raw_output:
            continue

        validated_output, error = safe_parse_json(raw_output, model_class)

        if validated_output:
            return validated_output, raw_output

        # Log error
        st.session_state.debug_logs.append({
            "agent": model_class.__name__,
            "attempt": attempt + 1,
            "error": error
        })

        if attempt < retries:
            # Modify system prompt to enforce JSON on retry
            system_prompt += "\n\nCRITICAL: You MUST return ONLY valid JSON matching the schema. No explanations, no markdown fences."

    return None, raw_output

# ==============================================================================
# AGENT RUNNERS
# ==============================================================================

def run_patient_agent(case, personality, health_literacy, language, history_context) -> Optional[PatientAgentOutput]:
    prompt = prompts.get_patient_agent_prompt(case, personality, health_literacy, language)
    user_payload = f"Context of conversation so far:\n{history_context}"
    result, _ = call_agent_with_retry(prompt, user_payload, PatientAgentOutput)
    return result

def run_state_agent(case, full_transcript) -> Optional[StateAgentOutput]:
    prompt = prompts.get_state_agent_prompt(case)
    user_payload = f"Full Transcript:\n{full_transcript}"
    result, _ = call_agent_with_retry(prompt, user_payload, StateAgentOutput)
    return result

def run_evaluator_agent(case, latest_exchange, visible_summary) -> Optional[EvaluatorAgentOutput]:
    prompt = prompts.get_evaluator_agent_prompt(case)
    user_payload = f"Summary:\n{visible_summary}\n\nLatest Exchange:\n{latest_exchange}"
    result, _ = call_agent_with_retry(prompt, user_payload, EvaluatorAgentOutput)
    return result

def run_coach_agent(case, evaluator_output, state_summary, learner_progress) -> Optional[CoachAgentOutput]:
    prompt = prompts.get_coach_agent_prompt(case)
    user_payload = f"Evaluator Output: {evaluator_output}\nState Summary: {state_summary}\nLearner Progress: {learner_progress}"
    result, _ = call_agent_with_retry(prompt, user_payload, CoachAgentOutput)
    return result

def run_question_generator_agent(case, state_summary, recent_questions) -> Optional[QuestionGeneratorOutput]:
    prompt = prompts.get_question_generator_prompt(case)
    user_payload = f"State Summary: {state_summary}\nRecent Doctor Questions: {recent_questions}"
    result, _ = call_agent_with_retry(prompt, user_payload, QuestionGeneratorOutput)
    return result

def run_checkpoint_agent(case, checkpoint_answers, state_summary) -> Optional[CheckpointOutput]:
    prompt = prompts.get_checkpoint_reflection_prompt(case)
    user_payload = f"Checkpoint Answers: {json.dumps(checkpoint_answers)}\nState Summary: {state_summary}"
    result, _ = call_agent_with_retry(prompt, user_payload, CheckpointOutput)
    return result

def run_final_report_agent(case, full_context) -> Optional[FinalReportOutput]:
    prompt = prompts.get_final_report_prompt(case)
    user_payload = f"Full Context for Final Report: {json.dumps(full_context)}"
    result, _ = call_agent_with_retry(prompt, user_payload, FinalReportOutput)
    return result
