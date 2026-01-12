from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from src.database.database import get_db
from src.service.auth_service import get_current_user_bearer
from src.models.models import CSVProcessing, CallRecord

router = APIRouter(prefix="/csv", tags=["CSV Results"])

@router.get("/results/{csv_process_id}")
async def get_csv_results(
    csv_process_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user_bearer)
):

    csv_entry = db.query(CSVProcessing).filter(
        CSVProcessing.id == csv_process_id
    ).first()

    if not csv_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CSV process not found"
        )

    call_records = db.query(CallRecord).filter(
        CallRecord.csv_process_id == csv_process_id
    ).all()

    response = {
        "csv_process_id": csv_entry.id,
        "csv_name": csv_entry.csv_name,
        "status": csv_entry.status,
        "total_records": csv_entry.records,
        "calls": [
            {
                "call_id": call.call_id,
                "name": call.name,
                "phone_number": call.phone_number,
                "email": call.email,
                "was_answered": call.was_answered,
                "status": call.status,
                "recording_url": call.recording_url,
                "summary": call.summary
            }
            for call in call_records
        ],
    }

    return response
