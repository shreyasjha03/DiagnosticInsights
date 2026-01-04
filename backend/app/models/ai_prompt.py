from sqlalchemy import Column, Integer, String, Text
from app.db.session import Base

class AIPrompt(Base):
    __tablename__ = "ai_prompts"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    prompt_text = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    version = Column(String, nullable=False, default="1.0") 