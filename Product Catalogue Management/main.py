from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date
from lead_tracker_mini import LeadTracker

app = FastAPI()
tracker = LeadTracker()


class LeadCreate(BaseModel):
    prospect: str
    product: str
    last_contacted: date


@app.get("/leads")
def get_leads():
    return [lead.to_dict() for lead in tracker.view_all_leads()]


@app.get("/leads/{lead_id}")
def get_lead(lead_id: int):
    try:
        lead = tracker.get_lead(lead_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return lead.to_dict()

@app.post("/leads", status_code=201)
def create_lead(lead: LeadCreate):
    try:
        message = tracker.add_lead(lead.prospect, lead.product, lead.last_contacted)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": message}