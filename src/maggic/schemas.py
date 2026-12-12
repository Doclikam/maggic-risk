#import libraries 

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool


class PatientInput(BaseModel):
    """
    Validated input data for the MAGGIC heart failure risk calculator.

    This model checks the structure and basic validity of the input.
    It does not calculate the MAGGIC risk score.
    """

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
        )

    # Demographic information
    age_years: int = Field(
        ge=18,
        description="Patient's age in completed years.",
    )
    sex: Literal["male", "female"] = Field(
        description="Sex category used by the supplied MAGGIC scoring chart.",
    )

    # Clinical history
    current_smoker: StrictBool
    diabetes: StrictBool
    copd: StrictBool
    hf_diagnosis_months_ago: float = Field(
        ge=0,
        description="Months since the first heart failure diagnosis.",
    )

    # Current treatment
    on_beta_blocker: StrictBool
    on_acei_arb: StrictBool

    # Clinical measurements
    ejection_fraction_percent: float = Field(
        ge=0,
        le=100,
        description="Left ventricular ejection fraction, expressed as a percentage.",
    )
    nyha_class: Literal[1, 2, 3, 4]
    serum_creatinine_umol_l: float = Field(
        gt=0,
        description="Serum creatinine in micromoles per litre (µmol/L).",
    )
    bmi_kg_m2: float = Field(
        gt=0,
        description="Body mass index in kg/m².",
    )
    systolic_bp_mmhg: float = Field(
        gt=0,
        description="Systolic blood pressure in mmHg.",
    )
