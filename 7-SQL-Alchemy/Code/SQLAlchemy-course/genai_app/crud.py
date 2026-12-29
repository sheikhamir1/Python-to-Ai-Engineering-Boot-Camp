from sqlalchemy.orm import Session
from genai_app import schemas , models

# CREATE
def create_chat_record(db: Session , record:schemas.ChatRecordCreate):
    db_record = models.ChatRecord(
        user_prompt = record.user_prompt,
        ai_response=record.ai_response,
        model_used=record.model_used,
        tokens_used=record.tokens_used
    )

    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    return db_record


# READ (Single)
def get_chat_record(db: Session, record_id: int):
    return db.query(models.ChatRecord).filter(models.ChatRecord.id == record_id).first()


# READ (Multiple)
def get_all_records(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.ChatRecord).offset(skip).limit(limit).all()


# UPDATE
def update_chat_record(db: Session, record_id: int, new_tokens: int):
    db_record = get_chat_record(db, record_id)
    if db_record:
        db_record.tokens_used = new_tokens
        db.commit()
        db.refresh(db_record)
    return db_record


# DELETE
def delete_chat_record(db: Session, record_id: int):
    db_record = get_chat_record(db, record_id)
    if db_record:
        db.delete(db_record)
        db.commit()
    return db_record


