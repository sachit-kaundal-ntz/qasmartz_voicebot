from fastapi import APIRouter, Form,HTTPException,status,UploadFile,File
# from src.utils.mail import send_summary_email_client
# from src.config.config import settings
from src.utils.logger import log_info
import aiohttp
import csv
from io import StringIO
import asyncio
from fastapi import UploadFile, File, HTTPException, status
from io import StringIO, BytesIO
import csv
import pandas as pd
import asyncio
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from io import BytesIO, StringIO
import csv
from sqlalchemy import func
import asyncio
from src.database.database import SessionLocal
 
from src.database.database import get_db
from sqlalchemy.orm import Session
from src.service.csv_processing import save_csv_processing
from src.service.auth_service import get_current_user_bearer
from sqlalchemy import select
from src.models.models import CSVProcessing , User
import aiohttp
from src.service.call_monitor_service import handle_single_contact
 
router = APIRouter(prefix="/csv", tags=['CSV File'])
 
def validate_csv_content(content: bytes) -> None:
    try:
        decoded_content = content.decode('utf-8')
        csv_reader = csv.DictReader(StringIO(decoded_content))
       
        actual_columns = [col.strip().title() for col in csv_reader.fieldnames] if csv_reader.fieldnames else []
        expected_columns = ["Country Code", "Phone Number", "Name", "Email Address"]
       
        if sorted(actual_columns) != sorted(expected_columns):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid CSV structure! Expected columns: {expected_columns}, Got: {actual_columns}"
            )
 
        column_mapping = {original: normalized
                         for original, normalized in zip(csv_reader.fieldnames, actual_columns)}
 
        for row in csv_reader:
            errors = []
           
            if not row[column_mapping["Country Code"]].strip():
                errors.append("Country Code is missing")
               
            if not row[column_mapping["Phone Number"]].strip():
                errors.append("Phone Number is missing")
               
            if not row[column_mapping["Name"]].strip():
                errors.append("Name is missing")
           
            if errors:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"{', '.join(errors)} in the CSV file"
                   
                )
 
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file encoding. Please ensure the file is UTF-8 encoded."
        )
 



@router.post("/initiate_csv_calls")
async def initiate_csv_calls(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_bearer)
):
    try:
        filename = file.filename.lower()
        content = await file.read()
 
        if filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(BytesIO(content))
            csv_text = df.to_csv(index=False)
 
        elif filename.endswith(".csv"):
            csv_text = content.decode("utf-8")
 
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file format! Upload CSV or Excel only"
            )
 
        validate_csv_content(csv_text.encode("utf-8"))
 
        csv_reader = csv.DictReader(StringIO(csv_text))
        contacts = []
 
        column_mapping = {col: col.strip().title() for col in csv_reader.fieldnames}
 
        for row in csv_reader:
            country_code = phone_number = name = email = None
 
            for original_col, normalized_col in column_mapping.items():
                value = row.get(original_col, "").strip()
 
                if normalized_col == "Country Code":
                    country_code = value
                elif normalized_col == "Phone Number":
                    phone_number = value
                elif normalized_col == "Name":
                    name = value
                elif normalized_col in ("Email", "Email Address"):
                    email = value
 
            if not country_code or not phone_number:
                continue
 
            contacts.append({
                "name": name,
                "phone_number": f"+{country_code}{phone_number}",
                "email": email or ""
            })
 
        # Move the exception check OUTSIDE the loop
        if not contacts:
            print("No contacts")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No valid contacts found in file"
            )
 
        entry = save_csv_processing(
            db=db,
            csv_name=file.filename,
            records=len(contacts),
            status="PROCESSING"
        )
 
        asyncio.create_task(
            process_calls_background(contacts, entry.id)
        )
       
        return {
            "message": "Calling has started",
            "total_contacts": len(contacts),
            "csv_process_id": entry.id
        }
 
    except HTTPException:
        raise
 
    except Exception as e:
        log_info(f"Error processing file: {str(e)}", extra={"call_log": True})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
 
 
async def process_calls_background(contacts, csv_process_id: int):
    log_info(f"Starting background calls for {len(contacts)} contacts")
 
    timeout = aiohttp.ClientTimeout(total=15)
    db = SessionLocal()
 
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
 
            tasks = [
                asyncio.create_task(
                    handle_single_contact(session, contact, csv_process_id)
                )
                for contact in contacts
            ]
 
            await asyncio.gather(*tasks)
 
        csv_entry = db.query(CSVProcessing).filter(
            CSVProcessing.id == csv_process_id
        ).first()
 
        if csv_entry:
            csv_entry.status = "COMPLETED"
            db.commit()
 
        log_info(f"All calls completed for csv_process_id={csv_process_id}")
 
    except Exception as e:
        csv_entry = db.query(CSVProcessing).filter(
            CSVProcessing.id == csv_process_id
        ).first()
 
        if csv_entry:
            csv_entry.status = "FAILED"
            db.commit()
 
        log_info(f"Background task failed: {e}")
 
    finally:
        db.close()
 
 
@router.get("/csv_list")
def list_uploaded_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_bearer)
):
    """
    List all uploaded CSVs and return total count
    """
 
    # Fetch all CSV records (latest first using id)
    csv_entries = (
        db.query(CSVProcessing)
        .order_by(CSVProcessing.id.desc())
        .all()
    )
 
    # Total CSV count
    total_csvs = db.query(func.count(CSVProcessing.id)).scalar()
 
    csv_list = []
    for csv in csv_entries:
        csv_list.append({
            "csv_process_id": csv.id,
            "csv_name": csv.csv_name,
            "date": csv.date,      
            "time": csv.time,      
            "records": csv.records,
            "status": csv.status
        })
 
    return {
        "total_csv_uploaded": total_csvs,
        "csv_list": csv_list
    }