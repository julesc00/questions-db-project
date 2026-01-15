from pydantic import BaseModel
from typing import Annotated

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

import models
from database import engine, SessionLocal

app = FastAPI()

models.Base.metadata.create_all(bind=engine)


def get_db():
    """
    Dependency function to get database session.
    Use this with FastAPI's Depends.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


class ChoiceBase(BaseModel):
    choice_text: str
    is_correct: bool


class QuestionBase(BaseModel):
    question_text: str
    choices: list[ChoiceBase]


@app.get("/questions/{question_id}")
async def read_question(question_id: int, db: db_dependency):
    db_question = db.query(models.Question).filter(models.Question.id == question_id).first()
    if not db_question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    db_choices = db.query(models.Choice).filter(models.Choice.question_id == question_id).all()
    choices = [{"id": choice.id, "choice_text": choice.choice_text, "is_correct": choice.is_correct} for choice in db_choices]

    return {
        "id": db_question.id,
        "question_text": db_question.question_text,
        "choices": choices,
    }


@app.get("/choices/{question_id}")
async def read_choices(question_id: int, db: db_dependency):
    db_choices = db.query(models.Choice).filter(models.Choice.question_id == question_id).all()
    if not db_choices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Choices not found for the given question")

    return db_choices


@app.post("/questions/")
async def create_questions(question: QuestionBase, db: db_dependency):
    db_question = models.Question(question_text=question.question_text)
    db.add(db_question)
    db.commit()
    db.refresh(db_question)

    for choice in question.choices:
        db_choice = models.Choice(
            question_id=db_question.id,
            choice_text=choice.choice_text,
            is_correct=choice.is_correct,
        )
        db.add(db_choice)

    db.commit()
    return {"message": "Question and choices created successfully", "question_id": db_question.id}
