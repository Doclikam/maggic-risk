"""
synthetic patient to test
"""
    
    
from maggic.schemas import PatientInput
from maggic.scoring import calculate_score


def test_low_score_reference_case():
    """A synthetic profile designed to produce a score of zero."""

    patient = PatientInput(
        age_years=54,
        sex="female",
        current_smoker=False,
        diabetes=False,
        copd=False,
        hf_diagnosis_months_ago=12,
        on_beta_blocker=True,
        on_acei_arb=True,
        ejection_fraction_percent=40,
        nyha_class=1,
        serum_creatinine_umol_l=89,
        bmi_kg_m2=30,
        systolic_bp_mmhg=150,
    )

    result = calculate_score(patient)

    assert result.total_score == 0


def test_combined_reference_case():
    """A synthetic profile designed to produce a score of 40."""

    patient = PatientInput( 
        age_years=70,
        sex="male",
        current_smoker=True,
        diabetes=True,
        copd=True,
        hf_diagnosis_months_ago=24,
        on_beta_blocker=False,
        on_acei_arb=False,
        ejection_fraction_percent=25,
        nyha_class=3,
        serum_creatinine_umol_l=120,
        bmi_kg_m2=22,
        systolic_bp_mmhg=105,
    )

    result = calculate_score(patient)

    assert result.total_score == 40
    assert result.male == 1
    assert result.diabetes == 3
    assert result.ejection_fraction == 5
    assert result.age_interaction == 6
    assert result.systolic_bp_interaction == 5


def test_age_below_55_has_no_age_interaction():
    patient = PatientInput(
        age_years=54,
        sex="female",
        current_smoker=False,
        diabetes=False,
        copd=False,
        hf_diagnosis_months_ago=12,
        on_beta_blocker=True,
        on_acei_arb=True,
        ejection_fraction_percent=25,
        nyha_class=1,
        serum_creatinine_umol_l=89,
        bmi_kg_m2=30,
        systolic_bp_mmhg=150,
    )

    result = calculate_score(patient)

    assert result.age_interaction == 0


def test_age_55_uses_first_age_band():
    patient = PatientInput(
        age_years=55,
        sex="female",
        current_smoker=False,
        diabetes=False,
        copd=False,
        hf_diagnosis_months_ago=12,
        on_beta_blocker=True,
        on_acei_arb=True,
        ejection_fraction_percent=25,
        nyha_class=1,
        serum_creatinine_umol_l=89,
        bmi_kg_m2=30,
        systolic_bp_mmhg=150,
    )

    result = calculate_score(patient)

    assert result.age_interaction == 1