from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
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
    contractor_id = Column(String)
    reviews = Column(Text)

    # From GAF profile page enrichment
    company_website = Column(String)
    years_in_business = Column(Integer)
    contacted = Column(Boolean, default=False)
    enriched_at = Column(DateTime)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    research = relationship("ContractorResearch", back_populates="contractor", uselist=False)


class ContractorResearch(Base):
    __tablename__ = "contractor_research"

    id = Column(Integer, primary_key=True, autoincrement=True)
    contractor_id = Column(Integer, ForeignKey("contractors.id"), unique=True, nullable=False)
    researched_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    model = Column(String, default="sonar-deep-research")

    owner_name = Column(String)
    founded_year = Column(Integer)
    company_description = Column(Text)
    specialties = Column(Text)        # JSON list
    service_areas = Column(Text)      # JSON list
    certifications = Column(Text)     # JSON list
    recent_news = Column(Text)
    bbb_rating = Column(String)
    bbb_accredited = Column(Boolean)
    employees_estimate = Column(String)
    revenue_estimate = Column(String)
    talking_points = Column(Text)        # JSON list
    best_time_to_call = Column(String)
    priority_score = Column(Float)
    priority_reasoning = Column(Text)
    sales_brief = Column(Text)           # OpenAI-generated 4-sentence pitch
    recommended_products = Column(Text)  # OpenAI-generated JSON list of GAF products

    contractor = relationship("Contractor", back_populates="research")
