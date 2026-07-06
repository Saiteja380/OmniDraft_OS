from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import SessionLocal, AgentExecution
from agent import run_autonomous_agent
from datetime import timedelta

app = FastAPI(title="Fluid AI - Autonomous Agent API")

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class AgentRequest(BaseModel):
    request: str

# ==========================================
# ENDPOINT 1: Trigger Document Generation
# ==========================================
@app.post("/agent")
def trigger_agent(payload: AgentRequest, db: Session = Depends(get_db)):
    if not payload.request.strip():
        raise HTTPException(status_code=400, detail="Request cannot be empty.")
    
    # 1. Log the incoming request as pending
    db_record = AgentExecution(user_request=payload.request, status="pending")
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    
    try:
        # 2. Trigger the CrewAI agent synchronously
        agent_output = run_autonomous_agent(payload.request)
        
        # 3. Update the database record upon success
        db_record.status = "completed"
        db_record.agent_summary = agent_output
        db.commit()
        
        return {
            "status": "success", 
            "task_id": db_record.id,
            "agent_summary": agent_output
        }
        
    except Exception as e:
        # 4. Handle errors and log failure
        db_record.status = "failed"
        db_record.agent_summary = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# ENDPOINT 2: Fetch Execution History
# ==========================================
@app.get("/history")
def get_history(db: Session = Depends(get_db)):
    # Fetch the 10 most recent agent executions from the SQLite database
    records = db.query(AgentExecution).order_by(AgentExecution.created_at.desc()).limit(10).all()
    
    # Format the data and convert UTC to IST (+5 hours, 30 minutes)
    return [
        {
            "Task ID": r.id, 
            "Request": r.user_request, 
            "Status": r.status, 
            "Timestamp": (r.created_at + timedelta(hours=5, minutes=30)).strftime("%Y-%m-%d %H:%M:%S")
        } 
        for r in records
    ]