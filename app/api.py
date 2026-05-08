from fastapi import FastAPI
from pydantic import BaseModel

from embedding import (
    generate_embedding,
    generate_answer
)

from vector_store import search_similar_chunks

app = FastAPI()


class QuestionRequest(BaseModel):
    question: str


@app.post("/ask")
def ask_question(data: QuestionRequest):

    query_embedding = generate_embedding(
        data.question
    )

    top_chunks = search_similar_chunks(
        query_embedding=query_embedding,
        top_k=3
    )

    context = "\n\n".join([
        chunk["chunk_text"]
        for chunk in top_chunks
    ])

    answer = generate_answer(
        data.question,
        context
    )

    return {
        "question": data.question,
        "answer": answer,
        "sources": top_chunks
    }
