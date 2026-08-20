from typing import Any
from typing import Dict
from typing import List

from fastapi import FastAPI
from pydantic import BaseModel
from pydantic import Field


class AssessmentRequest(BaseModel):
    execution_id: str = Field(alias="executionId")
    rule_version: str = Field(alias="ruleVersion")
    logs: List[Dict[str, Any]]
    w13: str


class AssessmentResponse(BaseModel):
    site: str
    version: str
    warnings: List[str]
    file_url: str = Field(alias="fileUrl")


app = FastAPI(title="Tellabs Assessment API", version="4.2")


@app.post("/assessment/v42", response_model=AssessmentResponse)
def run_assessment(payload: AssessmentRequest) -> AssessmentResponse:
    # Placeholder URL until report generation is wired.
    file_url = f"https://files.example.local/assessment/{payload.execution_id}.xlsx"

    return AssessmentResponse(
        site="BFC",
        version=payload.rule_version,
        warnings=[],
        fileUrl=file_url,
    )
