from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime, timezone

Base = declarative_base()


class Contractor(Base):
    __tablename__ = "contractors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    phone = Column(String)
    address = Column(String)
    city = Column(String)
    state = Column(String)
    zip = Column(String)
    distance_miles = Column(Float)
    rating = Column(Float)
    review_count = Column(Integer)
    certification_tier = Column(String)
    specialties = Column(Text)
    gaf_profile_url = Column(String)

    owner_name = Column(String)
    company_website = Column(String)
    years_in_business = Column(Integer)
    company_description = Column(Text)
    recent_news = Column(Text)
    priority_score = Column(Float)
    priority_reasoning = Column(Text)
    sales_brief = Column(Text)
    talking_points = Column(Text)
    recommended_products = Column(Text)
    best_time_to_call = Column(String)

    contacted = Column(Boolean, default=False)
    enriched_at = Column(DateTime)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
