from sqlalchemy.orm import Session
import models

def get_master_data(db: Session, email: str):
    return db.query(models.MasterData).filter(models.MasterData.work_email_id == email).first()

def get_all_master_data(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.MasterData).offset(skip).limit(limit).all()

def create_master_data(db: Session, data: models.MasterDataCreate):
    db_data = models.MasterData(**data.model_dump())
    db.add(db_data)
    db.commit()
    db.refresh(db_data)
    return db_data

def update_master_data(db: Session, email: str, data: models.MasterDataUpdate):
    db_data = db.query(models.MasterData).filter(models.MasterData.work_email_id == email).first()
    if db_data:
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_data, key, value)
        db.commit()
        db.refresh(db_data)
    return db_data

def delete_master_data(db: Session, email: str):
    db_data = db.query(models.MasterData).filter(models.MasterData.work_email_id == email).first()
    if db_data:
        db.delete(db_data)
        db.commit()
    return db_data
