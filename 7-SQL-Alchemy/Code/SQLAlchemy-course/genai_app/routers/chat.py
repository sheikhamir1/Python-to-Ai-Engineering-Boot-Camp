from fastapi import APIRouter , Depends , HTTPException
from sqlalchemy.orm import Session

from genai_app import schemas , crud
from genai_app.database import  get_db

# 1. Create the router
# The 'prefix' means we don't have to type "/records" on every single route below!
router = APIRouter(
    prefix="/records",
    tags=["Chat History"] 
)

@router.post("/", response_model=schemas.ChatRecordResponse)
def create_record(record: schemas.ChatRecordCreate, db: Session = Depends(get_db)):
    return crud.create_chat_record(db=db, record=record)

@router.get("/", response_model=list[schemas.ChatRecordResponse])
def read_records(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return crud.get_all_records(db, skip=skip, limit=limit)

@router.get("/{record_id}", response_model=schemas.ChatRecordResponse)
def read_record(record_id: int, db: Session = Depends(get_db)):
    db_record = crud.get_chat_record(db, record_id=record_id)
    if db_record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return db_record

@router.put("/{record_id}", response_model=schemas.ChatRecordResponse)
def update_record(record_id: int, tokens: int, db: Session = Depends(get_db)):
    db_record = crud.update_chat_record(db, record_id=record_id, new_tokens=tokens)
    if db_record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return db_record

@router.delete("/{record_id}")
def delete_record(record_id: int, db: Session = Depends(get_db)):
    db_record = crud.delete_chat_record(db, record_id=record_id)
    if db_record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return {"message": "Record successfully deleted"}

