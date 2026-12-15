
from typing import Literal
from pydantic import BaseModel, Field, field_validator, model_validator


class QuizQuestion(BaseModel):
    question: str = Field(min_length=1)

    option_a: str = Field(min_length=1)
    option_b: str = Field(min_length=1)
    option_c: str = Field(min_length=1)
    option_d: str = Field(min_length=1)

    correct_answer: Literal["A", "B", "C", "D"]
    rationale: str = Field(min_length=1)

    @field_validator(
        "question",
        "option_a",
        "option_b",
        "option_c",
        "option_d",
        "rationale"
    )
    @classmethod
    def validate_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Text cannot be empty.")

        return value

    @model_validator(mode="after")
    def validate_options(self):
        options = [
            self.option_a,
            self.option_b,
            self.option_c,
            self.option_d
        ]

        if len(set(option.casefold() for option in options)) != 4:
            raise ValueError("All four options must be distinct.")

        return self


class KnowledgeOutput(BaseModel):
    key_takeaways: list[str] = Field(min_length=1)

    quiz: list[QuizQuestion] = Field(
        min_length=5,
        max_length=5
    )

    @field_validator("key_takeaways")
    @classmethod
    def validate_takeaways(cls, values):
        cleaned = [value.strip() for value in values]

        if any(not value for value in cleaned):
            raise ValueError("Key takeaways cannot be empty.")

        return cleaned

    @model_validator(mode="after")
    def validate_questions(self):
        questions = [
            item.question.casefold()
            for item in self.quiz
        ]

        if len(set(questions)) != 5:
            raise ValueError("Quiz questions must be distinct.")

        return self
