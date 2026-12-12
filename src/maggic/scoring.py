"""
The scoring engine will: 
1. Calculate the points for each of the 13 predictors.
2. Apply the two interaction tables: age × ejection fraction and systolic blood pressure × ejection fraction.
3. Return each contribution separately.
4. Calculate the total integer score.
"""

from dataclasses import dataclass

from maggic.schemas import PatientInput


@dataclass(frozen=True)
class ScoreBreakdown:
    """Individual MAGGIC point contributions and their total."""

    male: int
    current_smoker: int
    diabetes: int
    copd: int
    hf_duration: int
    not_on_beta_blocker: int
    not_on_acei_arb: int
    ejection_fraction: int
    nyha_class: int
    creatinine: int
    bmi: int
    systolic_bp_interaction: int
    age_interaction: int

    @property
    def total_score(self) -> int:
        """Return the sum of all individual point contributions."""
        return sum(self.__dict__.values())


def _ejection_fraction_group(ef: float) -> str:
    """Classify EF for the age and blood-pressure interaction tables."""

    if ef < 30:
        return "below_30"
    if ef < 40:
        return "30_to_39"
    return "40_or_above"


def _ejection_fraction_points(ef: float) -> int:
    """Return direct points for the ejection-fraction category."""

    if ef < 20:
        return 7
    if ef < 25:
        return 6
    if ef < 30:
        return 5
    if ef < 35:
        return 3
    if ef < 40:
        return 2
    return 0


def _nyha_points(nyha: int) -> int:
    """Return points for NYHA functional class."""

    return {
        1: 0,
        2: 2,
        3: 6,
        4: 8,
    }[nyha]


def _creatinine_points(creatinine: float) -> int:
    """Return points for serum creatinine in µmol/L."""

    if creatinine < 90:
        return 0
    if creatinine < 110:
        return 1
    if creatinine < 130:
        return 2
    if creatinine < 150:
        return 3
    if creatinine < 170:
        return 4
    if creatinine < 210:
        return 5
    if creatinine < 250:
        return 6
    return 8


def _bmi_points(bmi: float) -> int:
    """Return points for body mass index in kg/m²."""

    if bmi < 15:
        return 6
    if bmi < 20:
        return 5
    if bmi < 25:
        return 3
    if bmi < 30:
        return 2
    return 0


def _systolic_bp_interaction_points(
    systolic_bp: float,
    ef_group: str,
) -> int:
    """Return systolic blood-pressure points for the relevant EF group."""

    if ef_group == "below_30":
        if systolic_bp < 110:
            return 5
        if systolic_bp < 120:
            return 4
        if systolic_bp < 130:
            return 3
        if systolic_bp < 140:
            return 2
        if systolic_bp < 150:
            return 1
        return 0

    if ef_group == "30_to_39":
        if systolic_bp < 110:
            return 3
        if systolic_bp < 120:
            return 2
        if systolic_bp < 130:
            return 1
        if systolic_bp < 140:
            return 1
        return 0

    # EF 40% or above
    if systolic_bp < 110:
        return 2
    if systolic_bp < 120:
        return 1
    if systolic_bp < 130:
        return 1
    return 0


def _age_interaction_points(age: int, ef_group: str) -> int:

    age_points = {
        "below_30": {
            "under_55": 0,
            "55_59": 1,
            "60_64": 2,
            "65_69": 4,
            "70_74": 6,
            "75_79": 8,
            "80_plus": 10,
        },
        "30_to_39": {
            "under_55": 0,
            "55_59": 2,
            "60_64": 4,
            "65_69": 6,
            "70_74": 8,
            "75_79": 10,
            "80_plus": 13,
        },
        "40_or_above": {
            "under_55": 0,
            "55_59": 3,
            "60_64": 5,
            "65_69": 7,
            "70_74": 9,
            "75_79": 12,
            "80_plus": 15,
        },
    }

    if age < 55:
        band = "under_55"
    elif age < 60:
        band = "55_59"
    elif age < 65:
        band = "60_64"
    elif age < 70:
        band = "65_69"
    elif age < 75:
        band = "70_74"
    elif age < 80:
        band = "75_79"
    else:
        band = "80_plus"

    return age_points[ef_group][band]


def calculate_score(patient: PatientInput) -> ScoreBreakdown:
    """
    Calculate the integer MAGGIC score from validated patient input.

    This function calculates the score only. It does not calculate
    one-year or three-year mortality probabilities.
    """

    ef_group = _ejection_fraction_group(
        patient.ejection_fraction_percent
    )

    return ScoreBreakdown(
        male=1 if patient.sex == "male" else 0,
        current_smoker=1 if patient.current_smoker else 0,
        diabetes=3 if patient.diabetes else 0,
        copd=2 if patient.copd else 0,
        hf_duration=(
            2 if patient.hf_diagnosis_months_ago >= 18 else 0
        ),
        not_on_beta_blocker=(
            0 if patient.on_beta_blocker else 3
        ),
        not_on_acei_arb=(
            0 if patient.on_acei_arb else 1
        ),
        ejection_fraction=_ejection_fraction_points(
            patient.ejection_fraction_percent
        ),
        nyha_class=_nyha_points(patient.nyha_class),
        creatinine=_creatinine_points(
            patient.serum_creatinine_umol_l
        ),
        bmi=_bmi_points(patient.bmi_kg_m2),
        systolic_bp_interaction=_systolic_bp_interaction_points(
            patient.systolic_bp_mmhg,
            ef_group,
        ),
        age_interaction=_age_interaction_points(
            patient.age_years,
            ef_group,
        ),
    ) 
