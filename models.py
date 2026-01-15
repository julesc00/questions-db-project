from sqlalchemy import Boolean, Column, ForeignKey, Integer, String

from database import Base, engine


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(String, index=True)


class Choice(Base):
    __tablename__ = "choices"

    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    choice_text = Column(String, index=True)
    is_correct = Column(Boolean, default=False)