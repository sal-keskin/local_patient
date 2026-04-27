from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# ==============================================================================
# CASE DEFINITION SCHEMAS
# ==============================================================================

class Case(BaseModel):
    case_id: str
    title: str
    symptom: str
    specialty: str
    ward: str
    difficulty: str
    setting: str
    estimated_time_minutes: int
    learner_facing_intro: str
    learner_task: str
    patient_demographics: Dict[str, Any]
    opening_statement: str
    hidden_diagnosis: str
    must_not_miss_diagnoses: List[str]
    expected_differential: List[str]
    symptoms: List[str]
    negative_symptoms: List[str]
    past_medical_history: List[str]
    medications: List[str]
    allergies: List[str]
    family_history: List[str]
    social_history: List[str]
    ideas_concerns_expectations: List[str]
    default_personality: str
    default_health_literacy: str
    learning_objectives: List[str]
    key_discriminators: List[str]
    red_flags_to_rule_out: List[str]
    ready_made_question_bank: Dict[str, List[str]]
    pitfalls: List[str]
    teaching_pearl: str

# ==============================================================================
# AGENT OUTPUT SCHEMAS
# ==============================================================================

class PatientAgentOutput(BaseModel):
    patient_reply: str
    revealed_information: List[str]
    still_hidden_information: List[str]
    emotional_tone: str
    patient_behavior: str
    safety_flag: str

class MustNotMissStatus(BaseModel):
    diagnosis: str
    status: str
    missing_questions: List[str]

class StateAgentOutput(BaseModel):
    revealed_facts: List[str]
    unrevealed_facts: List[str]
    covered_domains: List[str]
    missed_domains: List[str]
    red_flags_checked: List[str]
    red_flags_not_checked: List[str]
    key_discriminators_found: List[str]
    key_discriminators_missing: List[str]
    learner_possible_differentials: List[str]
    must_not_miss_status: List[MustNotMissStatus]
    possible_premature_closure: bool
    repeated_question_detected: bool
    hallucinated_or_unverified_facts: List[str]
    case_progress: str
    information_revealed_percent: int
    red_flag_completion_percent: int
    differential_readiness_percent: int
    final_readiness_percent: int

class EvaluatorAgentOutput(BaseModel):
    score: int
    question_type: str
    clinical_value: str
    reasoning_value: str
    good_points: List[str]
    missed_opportunities: List[str]
    detected_problem: str
    suggested_next_focus: str
    brief_feedback: str

class CoachAgentOutput(BaseModel):
    learner_feedback: str
    next_learning_goal: str
    hint_level: str
    should_reveal_hint: bool
    motivation_message: str
    personalized_micro_plan: List[str]
    avoid_revealing_diagnosis: bool

class QuestionSuggestion(BaseModel):
    category: str
    question: str
    why_it_matters: str
    priority: str
    targets_domain: str
    screens_for_red_flag: bool
    diagnosis_leak_risk: str

class QuestionGeneratorOutput(BaseModel):
    suggestions: List[QuestionSuggestion]
    overall_strategy: str

class CheckpointOutput(BaseModel):
    feedback: str
    strengths: List[str]
    gaps: List[str]
    reasoning_assessment: str
    recommended_next_focus: str
    suggested_next_questions: List[str]
    do_not_reveal_final_diagnosis: bool

class ChecklistResult(BaseModel):
    checklist_item: str
    domain: str
    performance_evidence: str
    score: float
    max_score: float
    feedback: str

class ReasoningMatrixItem(BaseModel):
    diagnosis: str
    evidence_for: List[str]
    evidence_against: List[str]
    missed_discriminators: List[str]

class PersonalizedLearningPlan(BaseModel):
    main_pattern_noticed: str
    top_3_learning_priorities: List[str]
    question_templates_to_practice: List[str]
    recommended_next_case_type: str
    specific_drill_for_next_session: str
    reflection_prompt: str

class Subscores(BaseModel):
    history_structure: int
    red_flags: int
    clinical_reasoning: int
    differential_diagnosis: int
    communication: int
    case_closure: int

class FinalReportOutput(BaseModel):
    final_score_percent: int
    subscores: Subscores
    hidden_diagnosis: str
    expected_differential: List[str]
    must_not_miss_diagnoses: List[str]
    learner_final_answer_assessment: str
    checklist_results: List[ChecklistResult]
    reasoning_matrix: List[ReasoningMatrixItem]
    what_went_well: List[str]
    missed_key_questions: List[str]
    missed_red_flags: List[str]
    premature_closure_feedback: str
    suggested_better_question_sequence: List[str]
    personalized_learning_plan: PersonalizedLearningPlan
    teaching_pearl: str
    limitations_reminder: str
