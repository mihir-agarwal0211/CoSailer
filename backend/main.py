import sys
import os
import json
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import nullslast
from typing import Optional, List
from pydantic import BaseModel

from backend.database.db import SessionLocal
from backend.database.models import Contractor, ContractorResearch

app = FastAPI(title="CoSailor Sales Intelligence API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Pydantic schemas ──────────────────────────────────────────────────────────

class ContractorListItem(BaseModel):
    id: int
    name: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    certification_tier: Optional[str] = None
    rating: Optional[float] = None
    review_count: Optional[int] = None
    distance_miles: Optional[float] = None
    contacted: Optional[bool] = None
    # from research
    priority_score: Optional[float] = None
    sales_brief: Optional[str] = None
    best_time_to_call: Optional[str] = None

    class Config:
        from_attributes = True


class ContractorDetail(BaseModel):
    id: int
    name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    distance_miles: Optional[float] = None
    rating: Optional[float] = None
    review_count: Optional[int] = None
    certification_tier: Optional[str] = None
    specialties: Optional[str] = None
    gaf_profile_url: Optional[str] = None
    company_website: Optional[str] = None
    years_in_business: Optional[int] = None
    contacted: Optional[bool] = None
    # from research
    owner_name: Optional[str] = None
    founded_year: Optional[int] = None
    company_description: Optional[str] = None
    employees_estimate: Optional[str] = None
    revenue_estimate: Optional[str] = None
    bbb_rating: Optional[str] = None
    bbb_accredited: Optional[bool] = None
    recent_news: Optional[str] = None
    certifications: Optional[str] = None
    service_areas: Optional[str] = None
    talking_points: Optional[str] = None
    recommended_products: Optional[str] = None
    best_time_to_call: Optional[str] = None
    priority_score: Optional[float] = None
    priority_reasoning: Optional[str] = None
    sales_brief: Optional[str] = None

    class Config:
        from_attributes = True


def _merge(c: Contractor, r: Optional[ContractorResearch]) -> dict:
    """Merge contractor + research into a flat dict for Pydantic."""
    d = {
        "id": c.id,
        "name": c.name,
        "phone": c.phone,
        "address": c.address,
        "city": c.city,
        "state": c.state,
        "zip": c.zip,
        "distance_miles": c.distance_miles,
        "rating": c.rating,
        "review_count": c.review_count,
        "certification_tier": c.certification_tier,
        "specialties": c.specialties,
        "gaf_profile_url": c.gaf_profile_url,
        "company_website": c.company_website,
        "years_in_business": c.years_in_business,
        "contacted": c.contacted,
    }
    if r:
        d.update({
            "owner_name": r.owner_name,
            "founded_year": r.founded_year,
            "company_description": r.company_description,
            "employees_estimate": r.employees_estimate,
            "revenue_estimate": r.revenue_estimate,
            "bbb_rating": r.bbb_rating,
            "bbb_accredited": r.bbb_accredited,
            "recent_news": r.recent_news,
            "certifications": r.certifications,
            "service_areas": r.service_areas,
            "talking_points": r.talking_points,
            "recommended_products": r.recommended_products,
            "best_time_to_call": r.best_time_to_call,
            "priority_score": r.priority_score,
            "priority_reasoning": r.priority_reasoning,
            "sales_brief": r.sales_brief,
        })
    return d


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/api/contractors", response_model=List[ContractorListItem])
def list_contractors(
    sort_by: str = "priority_score",
    tier: Optional[str] = None,
    contacted: Optional[bool] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = (
        db.query(Contractor, ContractorResearch)
        .outerjoin(ContractorResearch, Contractor.id == ContractorResearch.contractor_id)
    )

    if tier:
        q = q.filter(Contractor.certification_tier == tier)
    if contacted is not None:
        q = q.filter(Contractor.contacted == contacted)
    if search:
        q = q.filter(Contractor.name.ilike(f"%{search}%"))

    sort_map = {
        "priority_score": ContractorResearch.priority_score,
        "rating": Contractor.rating,
        "review_count": Contractor.review_count,
        "distance_miles": Contractor.distance_miles,
    }
    col = sort_map.get(sort_by, ContractorResearch.priority_score)
    if sort_by == "distance_miles":
        q = q.order_by(nullslast(col.asc()))
    else:
        q = q.order_by(nullslast(col.desc()))

    rows = q.all()
    return [ContractorListItem(**_merge(c, r)) for c, r in rows]


@app.get("/api/contractors/{contractor_id}", response_model=ContractorDetail)
def get_contractor(contractor_id: int, db: Session = Depends(get_db)):
    row = (
        db.query(Contractor, ContractorResearch)
        .outerjoin(ContractorResearch, Contractor.id == ContractorResearch.contractor_id)
        .filter(Contractor.id == contractor_id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Contractor not found")
    c, r = row
    return ContractorDetail(**_merge(c, r))


@app.patch("/api/contractors/{contractor_id}/contacted")
def toggle_contacted(contractor_id: int, db: Session = Depends(get_db)):
    c = db.query(Contractor).filter(Contractor.id == contractor_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Contractor not found")
    c.contacted = not bool(c.contacted)
    db.commit()
    return {"id": contractor_id, "contacted": c.contacted}
