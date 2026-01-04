from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"), nullable=False)
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    folder_name = Column(String, nullable=True)
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Document categorization
    test_types = Column(JSON, nullable=True)  # List of test types identified in the document
    
    # Document insights
    summary = Column(Text, nullable=True)
    abnormalities = Column(Text, nullable=True)
    risk_factors = Column(Text, nullable=True)
    table_data = Column(JSON, nullable=True)  # Structured test results with range analysis
    
    # LLM Analysis Details
    model_id = Column(String, nullable=True)  # Model used for analysis
    total_tokens = Column(Integer, nullable=True)  # Total tokens used
    input_tokens = Column(Integer, nullable=True)  # Input tokens
    output_tokens = Column(Integer, nullable=True)  # Output tokens
    analysis_date = Column(DateTime(timezone=True), nullable=True)  # When the analysis was performed
    
    # Use string reference for relationship
    applicant = relationship("Applicant", back_populates="documents") 