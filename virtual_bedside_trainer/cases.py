import json
import os
from typing import List
from schemas import Case

BUILT_IN_CASES_DATA = [
    {
        "case_id": "gerd_chest_discomfort",
        "title": "Chest discomfort: reflux vs cardiac red flags",
        "symptom": "Chest discomfort",
        "specialty": "Internal Medicine",
        "ward": "General Medicine Clinic",
        "difficulty": "Beginner",
        "setting": "Primary care clinic",
        "estimated_time_minutes": 10,
        "learner_facing_intro": "A 46-year-old man presents with chest discomfort. Take a focused history and decide which causes are most likely while ruling out dangerous cardiac features.",
        "learner_task": "Build a differential for chest discomfort. Identify reflux-like features, but first screen for must-not-miss cardiac red flags.",
        "patient_demographics": {
            "age": 46,
            "sex": "male"
        },
        "opening_statement": "“I’ve been getting this uncomfortable burning feeling in my chest.”",
        "hidden_diagnosis": "Gastroesophageal reflux disease",
        "must_not_miss_diagnoses": [
            "Acute coronary syndrome",
            "Stable angina",
            "Aortic dissection if severe tearing pain",
            "Pulmonary embolism if dyspnea/pleuritic symptoms"
        ],
        "expected_differential": [
            "GERD",
            "Acute coronary syndrome",
            "Stable angina",
            "Musculoskeletal chest pain",
            "Anxiety-related chest discomfort",
            "Esophageal spasm"
        ],
        "symptoms": [
            "Burning chest discomfort",
            "Worse after large meals",
            "Worse when lying down",
            "Sour taste in mouth",
            "Burping",
            "Improves with antacids"
        ],
        "negative_symptoms": [
            "No crushing pressure",
            "No exertional trigger",
            "No radiation to left arm or jaw",
            "No shortness of breath",
            "No sweating",
            "No syncope",
            "No hemoptysis",
            "No severe tearing pain"
        ],
        "past_medical_history": [
            "Mild hypertension"
        ],
        "medications": [
            "Amlodipine"
        ],
        "allergies": [
            "No known drug allergies"
        ],
        "family_history": [
            "Father had hypertension",
            "No known early heart attack"
        ],
        "social_history": [
            "Non-smoker",
            "Drinks coffee daily",
            "Occasional alcohol",
            "Sedentary work",
            "Recent weight gain"
        ],
        "ideas_concerns_expectations": [
            "Worried it could be heart-related",
            "Wonders if spicy food is involved",
            "Wants to know if it is serious"
        ],
        "default_personality": "Slightly anxious but cooperative",
        "default_health_literacy": "Average",
        "learning_objectives": [
            "Differentiate reflux-like chest discomfort from cardiac chest pain.",
            "Ask must-not-miss red flag questions.",
            "Avoid premature closure.",
            "Use symptom characterization to test the differential."
        ],
        "key_discriminators": [
            "Relation to meals",
            "Worse lying down",
            "Sour taste",
            "Antacid relief",
            "Absence of exertional symptoms",
            "Absence of radiation",
            "Absence of dyspnea",
            "Absence of diaphoresis"
        ],
        "red_flags_to_rule_out": [
            "Exertional chest pain",
            "Radiation to arm, jaw, neck, or back",
            "Shortness of breath",
            "Sweating",
            "Syncope",
            "Severe tearing pain",
            "Hemoptysis",
            "Known coronary artery disease"
        ],
        "ready_made_question_bank": {
            "Opening": [
                "Can you tell me more about the chest discomfort?"
            ],
            "Symptom characterization": [
                "Where exactly do you feel it?",
                "What does it feel like: burning, pressure, sharp, or tight?",
                "How long does it last?",
                "How severe is it from 0 to 10?"
            ],
            "Red flags": [
                "Does it happen when you walk or climb stairs?",
                "Does it spread to your arm, jaw, neck, or back?",
                "Do you feel short of breath, sweaty, dizzy, or faint?"
            ],
            "GI discriminators": [
                "Is it related to meals?",
                "Is it worse when lying down?",
                "Do you get a sour taste or acid coming up?",
                "Does anything like antacids help?"
            ],
            "Risk factors": [
                "Do you smoke?",
                "Do you have diabetes, high cholesterol, or heart disease?"
            ]
        },
        "pitfalls": [
            "Diagnosing GERD too early",
            "Forgetting exertional symptoms",
            "Forgetting radiation",
            "Forgetting dyspnea, diaphoresis, or syncope",
            "Giving treatment advice before adequate history"
        ],
        "teaching_pearl": "Burning post-meal chest discomfort suggests reflux, but chest discomfort history should first screen for dangerous cardiac features such as exertional pain, radiation, dyspnea, diaphoresis, syncope, and major risk factors."
    },
    {
        "case_id": "migraine_headache",
        "title": "Headache: migraine vs dangerous secondary headache",
        "symptom": "Headache",
        "specialty": "Neurology",
        "ward": "Urgent Care",
        "difficulty": "Intermediate",
        "setting": "Urgent care",
        "estimated_time_minutes": 10,
        "learner_facing_intro": "A 29-year-old woman presents with a severe headache. Take a focused headache history and screen for dangerous secondary causes.",
        "learner_task": "Identify migraine features while ruling out thunderclap headache, neurologic deficits, infection, trauma, pregnancy/postpartum risk, and major change from prior headaches.",
        "patient_demographics": {
            "age": 29,
            "sex": "female"
        },
        "opening_statement": "“My head has been pounding since this morning, and the light is really bothering me.”",
        "hidden_diagnosis": "Migraine without aura",
        "must_not_miss_diagnoses": [
            "Subarachnoid hemorrhage",
            "Meningitis",
            "Stroke",
            "Intracranial mass",
            "Cerebral venous sinus thrombosis",
            "Pregnancy/postpartum headache emergency"
        ],
        "expected_differential": [
            "Migraine",
            "Tension-type headache",
            "Cluster headache",
            "Subarachnoid hemorrhage",
            "Meningitis",
            "Intracranial mass",
            "Sinusitis"
        ],
        "symptoms": [
            "Right-sided throbbing headache",
            "Nausea",
            "Photophobia",
            "Worse with movement",
            "Similar headaches before",
            "Stress and missed meals can trigger it",
            "Sleep helps"
        ],
        "negative_symptoms": [
            "Not thunderclap onset",
            "Not worst headache of life",
            "No fever",
            "No neck stiffness",
            "No confusion",
            "No weakness",
            "No numbness",
            "No vision loss",
            "No head trauma",
            "Not pregnant",
            "Not postpartum"
        ],
        "past_medical_history": [
            "Similar headaches twice in the last year"
        ],
        "medications": [
            "Occasional ibuprofen"
        ],
        "allergies": [
            "No known drug allergies"
        ],
        "family_history": [
            "Mother has migraines"
        ],
        "social_history": [
            "Busy schedule",
            "Often skips meals during stressful periods",
            "No recreational drug use"
        ],
        "ideas_concerns_expectations": [
            "Wants relief",
            "Worried because this headache is severe",
            "Concerned about missing work or school"
        ],
        "default_personality": "Uncomfortable, light-sensitive, mildly irritable",
        "default_health_literacy": "Average",
        "learning_objectives": [
            "Recognize migraine features.",
            "Screen for secondary headache red flags.",
            "Ask whether this headache is new, sudden, or different.",
            "Avoid missing neurologic deficits or meningitis features."
        ],
        "key_discriminators": [
            "Unilateral throbbing quality",
            "Photophobia",
            "Nausea",
            "Worse with movement",
            "Prior similar headaches",
            "No thunderclap onset",
            "No neurologic deficit",
            "No fever or neck stiffness"
        ],
        "red_flags_to_rule_out": [
            "Thunderclap onset",
            "Worst headache of life",
            "Neurologic deficit",
            "Fever or meningismus",
            "Pregnancy/postpartum",
            "Cancer or immunosuppression",
            "Trauma",
            "New headache after age 50",
            "Major change from prior headache pattern"
        ],
        "ready_made_question_bank": {
            "Opening": [
                "Can you describe the headache for me?"
            ],
            "Characterization": [
                "Where is the pain?",
                "What does it feel like?",
                "How quickly did it start?",
                "How severe is it from 0 to 10?"
            ],
            "Migraine features": [
                "Do you feel nauseated?",
                "Does light or sound bother you?",
                "Is it worse when you move around?"
            ],
            "Red flags": [
                "Did it reach maximum intensity suddenly?",
                "Is this the worst headache of your life?",
                "Any weakness, numbness, confusion, fainting, or vision loss?",
                "Any fever or neck stiffness?",
                "Any recent head injury?",
                "Are you pregnant or recently postpartum?"
            ],
            "Prior history": [
                "Have you had headaches like this before?",
                "Is this different from your usual headaches?"
            ]
        },
        "pitfalls": [
            "Calling it migraine before ruling out thunderclap onset",
            "Missing neurologic symptoms",
            "Not asking fever or neck stiffness",
            "Forgetting pregnancy/postpartum status",
            "Forgetting whether this is new or different"
        ],
        "teaching_pearl": "Migraine is suggested by recurrent unilateral throbbing headache with nausea and photophobia, but acute headache evaluation must screen for thunderclap onset, neurologic deficits, fever, meningismus, trauma, pregnancy/postpartum state, and major change from prior headaches."
    },
    {
        "case_id": "viral_uri_cough",
        "title": "Cough and fever: viral URI vs pneumonia warning signs",
        "symptom": "Cough / fever",
        "specialty": "Family Medicine",
        "ward": "Telehealth",
        "difficulty": "Beginner",
        "setting": "Telehealth visit",
        "estimated_time_minutes": 10,
        "learner_facing_intro": "A 34-year-old man reports cough, sore throat, and low-grade fever. Take a focused respiratory history and identify warning signs that require urgent or in-person care.",
        "learner_task": "Decide whether this sounds like uncomplicated viral upper respiratory infection while screening for pneumonia or severe illness warning signs.",
        "patient_demographics": {
            "age": 34,
            "sex": "male"
        },
        "opening_statement": "“I started coughing a couple days ago, and my throat feels scratchy.”",
        "hidden_diagnosis": "Viral upper respiratory infection",
        "must_not_miss_diagnoses": [
            "Pneumonia",
            "COVID/influenza complications",
            "Asthma/COPD exacerbation if history suggests",
            "Pulmonary embolism if symptoms suggest",
            "Sepsis if systemic symptoms suggest"
        ],
        "expected_differential": [
            "Viral URI",
            "COVID or influenza-like illness",
            "Acute bronchitis",
            "Pneumonia",
            "Allergic rhinitis",
            "Sinusitis"
        ],
        "symptoms": [
            "Dry cough",
            "Sore throat",
            "Runny nose",
            "Low-grade fever",
            "Mild fatigue",
            "Sick contact at work"
        ],
        "negative_symptoms": [
            "No shortness of breath",
            "No chest pain",
            "No coughing blood",
            "No confusion",
            "No blue lips",
            "No persistent high fever",
            "No severe dehydration",
            "No immunosuppression",
            "No asthma or COPD"
        ],
        "past_medical_history": [
            "No chronic lung disease",
            "No immunosuppression"
        ],
        "medications": [
            "None regularly"
        ],
        "allergies": [
            "No known drug allergies"
        ],
        "family_history": [
            "Noncontributory"
        ],
        "social_history": [
            "Non-smoker",
            "Coworker was sick last week",
            "Lives with partner"
        ],
        "ideas_concerns_expectations": [
            "Wants to know if he needs antibiotics",
            "Worried about missing work",
            "Wants to know whether he should be seen in person"
        ],
        "default_personality": "Tired but calm",
        "default_health_literacy": "Average",
        "learning_objectives": [
            "Identify uncomplicated viral URI features.",
            "Ask respiratory warning signs.",
            "Distinguish mild upper respiratory symptoms from pneumonia or severe illness.",
            "Practice telehealth triage history."
        ],
        "key_discriminators": [
            "Dry cough",
            "Rhinorrhea and sore throat",
            "Low-grade fever only",
            "No dyspnea",
            "No chest pain",
            "No hemoptysis",
            "No severe systemic illness",
            "Sick contact"
        ],
        "red_flags_to_rule_out": [
            "Shortness of breath",
            "Chest pain",
            "Hemoptysis",
            "Persistent high fever",
            "Confusion",
            "Cyanosis",
            "Dehydration",
            "Immunosuppression",
            "Worsening after initial improvement"
        ],
        "ready_made_question_bank": {
            "Opening": [
                "Can you tell me more about your cough and fever?"
            ],
            "Characterization": [
                "When did the symptoms start?",
                "Is the cough dry or are you bringing up phlegm?",
                "How high has your temperature been?"
            ],
            "Associated symptoms": [
                "Do you have a runny nose or sore throat?",
                "Any body aches?"
            ],
            "Red flags": [
                "Are you short of breath?",
                "Do you have chest pain?",
                "Have you coughed up blood?",
                "Any confusion, blue lips, or severe weakness?",
                "Are you able to drink fluids and urinate normally?"
            ],
            "Risk": [
                "Do you have asthma, COPD, cancer treatment, transplant medicines, or immune problems?",
                "Any sick contacts or COVID/flu exposure?"
            ]
        },
        "pitfalls": [
            "Giving reassurance without asking about dyspnea or chest pain",
            "Not asking fever severity",
            "Not asking about hemoptysis",
            "Not asking risk factors",
            "Not triaging telehealth safety"
        ],
        "teaching_pearl": "Viral URI often presents with cough, sore throat, rhinorrhea, low-grade fever, and mild fatigue. Respiratory complaints require screening for dyspnea, chest pain, hemoptysis, persistent high fever, confusion, immunosuppression, dehydration, or worsening after initial improvement."
    }
]

def load_cases() -> List[Case]:
    cases = []
    for case_data in BUILT_IN_CASES_DATA:
        cases.append(Case(**case_data))

    local_cases_path = "cases_local.json"
    if os.path.exists(local_cases_path):
        try:
            with open(local_cases_path, "r", encoding="utf-8") as f:
                local_data = json.load(f)
                for case_data in local_data:
                    cases.append(Case(**case_data))
        except Exception as e:
            print(f"Error loading local cases: {e}")

    return cases

def save_local_case(updated_case: Case):
    local_cases_path = "cases_local.json"
    local_data = []

    if os.path.exists(local_cases_path):
        try:
            with open(local_cases_path, "r", encoding="utf-8") as f:
                local_data = json.load(f)
        except Exception:
            pass

    # Check if case exists in local edits, update it or append
    found = False
    for i, case_dict in enumerate(local_data):
        if case_dict["case_id"] == updated_case.case_id:
            local_data[i] = updated_case.model_dump()
            found = True
            break

    if not found:
        local_data.append(updated_case.model_dump())

    with open(local_cases_path, "w", encoding="utf-8") as f:
        json.dump(local_data, f, indent=4)

def duplicate_case(case_to_duplicate: Case):
    import uuid
    new_case_data = case_to_duplicate.model_dump()
    new_case_data["case_id"] = f"{case_to_duplicate.case_id}_copy_{uuid.uuid4().hex[:6]}"
    new_case_data["title"] = f"Copy of {case_to_duplicate.title}"
    new_case = Case(**new_case_data)
    save_local_case(new_case)
