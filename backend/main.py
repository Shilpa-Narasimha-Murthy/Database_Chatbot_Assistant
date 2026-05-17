import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from dotenv import load_dotenv

import models
import crud
from database import engine, get_db
import llm_agent

# Create tables if they don't exist
models.Base.metadata.create_all(bind=engine)

load_dotenv()

app = FastAPI(title="LLM CRUD API - Master Data")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

@app.get("/api/master-data", response_model=list[models.MasterDataInDB])
def read_data(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    data = crud.get_all_master_data(db, skip=skip, limit=limit)
    return data

@app.post("/api/master-data", response_model=models.MasterDataInDB)
def create_data(data: models.MasterDataCreate, db: Session = Depends(get_db)):
    return crud.create_master_data(db=db, data=data)

@app.put("/api/master-data/{email}", response_model=models.MasterDataInDB)
def update_data(email: str, data: models.MasterDataUpdate, db: Session = Depends(get_db)):
    db_data = crud.update_master_data(db=db, email=email, data=data)
    if db_data is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return db_data

@app.delete("/api/master-data/{email}", response_model=models.MasterDataInDB)
def delete_data(email: str, db: Session = Depends(get_db)):
    db_data = crud.delete_master_data(db=db, email=email)
    if db_data is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return db_data

@app.post("/api/chat", response_model=ChatResponse)
def chat_with_agent(request: ChatRequest, db: Session = Depends(get_db)):
    response_text = llm_agent.handle_chat(db, request.message)
    return ChatResponse(response=response_text)
