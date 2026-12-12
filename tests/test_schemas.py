
import pytest
from pydantic import ValidationError

from maggic.schemas import PatientInput


@pytest.fixture
def valid_patient_data():
    """Synthetic example data for testing input validation."""
    return {
        "age_years": 70,
        "sex": "male",
        "current_smoker": True,
        "diabetes": True,
        "copd": False,
        "hf_diagnosis_months_ago": 24,
        "on_beta_blocker": True,
        "on_acei_arb": True,
        "ejection_fraction_percent": 35,
        "nyha_class": 3,
        "serum_creatinine_umol_l": 120,
        "bmi_kg_m2": 24,
        "systolic_bp_mmhg": 115,
    }


def test_valid_patient_input_is_accepted(valid_patient_data):
    patient = PatientInput(**valid_patient_data)

    assert patient.age_years == 70
    assert patient.nyha_class == 3
    assert patient.ejection_fraction_percent == 35


def test_missing_required_field_is_rejected(valid_patient_data):
    del valid_patient_data["age_years"]

    with pytest.raises(ValidationError):
        PatientInput(**valid_patient_data)


def test_invalid_nyha_class_is_rejected(valid_patient_data):
    valid_patient_data["nyha_class"] = 5

    with pytest.raises(ValidationError):
        PatientInput(**valid_patient_data)


def test_ejection_fraction_above_100_is_rejected(valid_patient_data):
    valid_patient_data["ejection_fraction_percent"] = 105

    with pytest.raises(ValidationError):
        PatientInput(**valid_patient_data)


def test_negative_hf_duration_is_rejected(valid_patient_data):
    valid_patient_data["hf_diagnosis_months_ago"] = -2

    with pytest.raises(ValidationError):
        PatientInput(**valid_patient_data)


def test_unexpected_field_is_rejected(valid_patient_data):
    valid_patient_data["patient_name"] = "Example"

    with pytest.raises(ValidationError):
        PatientInput(**valid_patient_data)
