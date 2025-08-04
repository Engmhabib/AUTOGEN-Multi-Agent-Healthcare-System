"""
EHR Tool - Mock Electronic Health Record System
Simulates healthcare data integration for the multi-agent workflow demo
"""


def get_patient_data(patient_id: str) -> dict:
    """
    Simulates querying an Electronic Health Record (EHR) system to retrieve patient data.
    In a real-world scenario, this would connect to a database or an EHR API.

    """
    mock_ehr_data = {
        "patient_123": {
            "patient_id": "patient_123",
            "name": "Habib Doe",
            "demographics": {
                "name": "John Doe",
                "dob": "1980-01-15",
                "age": 45,
                "gender": "Male",
                "mrn": "MRN-001-123",
                "insurance": "Blue Cross Blue Shield",
            },
            "admission_date": "2025-07-01",
            "discharge_date": "2025-07-05",
            "length_of_stay": 4,
            "diagnosis": {
                "primary": "Acute Bronchitis (J20.9)",
                "secondary": ["Mild Dehydration", "Tobacco Use Disorder"],
            },
            "procedures": ["Chest X-ray", "Arterial Blood Gas", "Sputum Culture"],
            "medications": {
                "discharge": [
                    "Amoxicillin 500mg TID x 7 days",
                    "Albuterol inhaler PRN",
                ],
                "held": ["None"],
            },
            "lab_results": {
                "WBC": "10.5 K/uL (Normal: 4.5-11.0)",
                "CRP": "5.2 mg/L (Elevated)",
                "O2_saturation": "96% on room air",
            },
            "vital_signs": {
                "bp": "128/82",
                "hr": "88",
                "temp": "98.6°F",
                "resp_rate": "18",
            },
            "discharge_instructions": "Complete full course of antibiotics, rest, adequate hydration, smoking cessation counseling provided, follow up with PCP in 7 days or sooner if symptoms worsen.",
        },
        "patient_456": {
            "patient_id": "patient_456",
            "name": "Alina Ben Smith",
            "demographics": {
                "name": "Jane Smith",
                "dob": "1992-03-20",
                "age": 33,
                "gender": "Female",
                "mrn": "MRN-002-456",
                "insurance": "Aetna",
            },
            "admission_date": "2025-06-28",
            "discharge_date": "2025-07-03",
            "length_of_stay": 5,
            "diagnosis": {
                "primary": "Community-Acquired Pneumonia (J15.9)",
                "secondary": ["Acute Respiratory Failure", "Hypertension"],
            },
            "procedures": ["CT Scan Chest", "Blood Cultures", "Echocardiogram"],
            "medications": {
                "discharge": [
                    "Azithromycin 250mg daily x 5 days",
                    "Prednisone 20mg daily x 3 days",
                    "Lisinopril 10mg daily",
                ],
                "held": ["ACE inhibitor held during acute illness"],
            },
            "lab_results": {
                "WBC": "12.1 K/uL (Elevated)",
                "CRP": "8.9 mg/L (Elevated)",
                "Procalcitonin": "0.8 ng/mL (Elevated)",
                "O2_saturation": "94% on 2L NC",
            },
            "vital_signs": {
                "bp": "142/88",
                "hr": "92",
                "temp": "99.1°F",
                "resp_rate": "20",
            },
            "discharge_instructions": "Complete antibiotic course, gradual weaning of oxygen as tolerated, avoid strenuous activity for 2 weeks, monitor blood pressure, return immediately if fever >101°F or worsening shortness of breath. Follow up with pulmonologist in 1 week.",
        },
        "patient_789": {
            "patient_id": "patient_789",
            "name": "Robert Johnson",
            "demographics": {
                "name": "Robert Johnson",
                "dob": "1955-11-08",
                "age": 69,
                "gender": "Male",
                "mrn": "MRN-003-789",
                "insurance": "Medicare",
            },
            "admission_date": "2025-07-03",
            "discharge_date": "2025-07-08",
            "length_of_stay": 5,
            "diagnosis": {
                "primary": "Acute Myocardial Infarction (I21.9)",
                "secondary": [
                    "Diabetes Mellitus Type 2",
                    "Hyperlipidemia",
                    "Chronic Kidney Disease Stage 3",
                ],
            },
            "procedures": [
                "Cardiac Catheterization",
                "PCI with Stent Placement",
                "Echocardiogram",
            ],
            "medications": {
                "discharge": [
                    "Aspirin 81mg daily",
                    "Clopidogrel 75mg daily",
                    "Atorvastatin 80mg daily",
                    "Metoprolol 25mg BID",
                    "Metformin 1000mg BID",
                ],
                "held": ["None"],
            },
            "lab_results": {
                "Troponin": "15.2 ng/mL (Elevated)",
                "Creatinine": "1.4 mg/dL (Elevated)",
                "HbA1c": "8.2% (Elevated)",
                "LDL": "145 mg/dL (Elevated)",
            },
            "vital_signs": {
                "bp": "118/72",
                "hr": "68",
                "temp": "98.4°F",
                "resp_rate": "16",
            },
            "discharge_instructions": "Strict adherence to cardiac medications, cardiac rehabilitation enrollment, diabetic diet, weight monitoring, no driving for 1 week, follow up with cardiologist in 3-5 days and PCP in 1 week. Call 911 for chest pain, shortness of breath, or concerning symptoms.",
        },
    }

    patient_data = mock_ehr_data.get(patient_id, {})

    if not patient_data:
        # Return a template for unknown patients
        return {
            "patient_id": patient_id,
            "error": f"Patient {patient_id} not found in EHR system",
            "available_patients": list(mock_ehr_data.keys()),
        }

    return patient_data


def get_available_patients() -> list:
    """Return list of available patient IDs for testing"""
    return ["patient_123", "patient_456", "patient_789"]


def validate_patient_id(patient_id: str) -> bool:
    """Validate if patient ID exists in the mock EHR system"""
    return patient_id in get_available_patients()
