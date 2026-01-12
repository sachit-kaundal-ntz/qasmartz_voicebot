from datetime import datetime
from src.models.models import CSVProcessing
from sqlalchemy.orm import Session
 
from datetime import datetime
 
def save_csv_processing(
    db: Session,
    csv_name: str,
    records: int,
    status: str
) -> CSVProcessing:
    print("saving data")
    now = datetime.now()
 
    entry = CSVProcessing(
        csv_name=csv_name,
        date=now.strftime("%d %b %Y"),
        time=now.strftime("%I:%M %p"),
        records=records,
        status=status
    )
 
    db.add(entry)
    db.commit()
    db.refresh(entry)
 
    return entry