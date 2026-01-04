from sqlalchemy import Column, Integer, JSON, DateTime, ForeignKey, Text, Boolean, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base

class FolderAnalysis(Base):
    __tablename__ = "folder_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"), unique=True)
    analysis_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Track missing and completed tests
    missing_tests = Column(JSON, nullable=False)  # List of required tests not yet uploaded
    completed_tests = Column(JSON, nullable=False)  # List of tests that have been uploaded
    
    # Underwriter Analysis
    has_adverse_history = Column(Boolean, default=False)  # Flag for adverse medical history
    underwriter_comments = Column(Text, nullable=True)  # Consolidated analysis for underwriter
    risk_assessment = Column(Text, nullable=True)  # Overall risk assessment
    recommendation = Column(Text, nullable=True)  # Recommendation for application processing
    
    # Token Usage Information
    model_id = Column(String, nullable=True)  # Model used for analysis
    total_tokens = Column(Integer, nullable=True)  # Total tokens used
    input_tokens = Column(Integer, nullable=True)  # Input tokens
    output_tokens = Column(Integer, nullable=True)  # Output tokens
    
    # Relationship
    applicant = relationship("Applicant", back_populates="folder_analysis") 