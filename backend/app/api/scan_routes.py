from fastapi import APIRouter

from app.schemas.scan_schema import TextScanRequest
from app.schemas.security_report import SecurityReport
from app.security.security_pipeline import analyze_text_security

router=APIRouter(
    prefix="/scan",
    tags=["Scan"]
)

@router.post("/text",response_model=SecurityReport)
def scan_text_endpoint(request: TextScanRequest):
    return analyze_text_security(request.input_text)