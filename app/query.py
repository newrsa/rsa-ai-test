from embedding import (
    generate_embedding,
    generate_answer
)

from vector_store import search_similar_chunks


def ask_question(question):

    query_embedding = generate_embedding(question)

    top_chunks = search_similar_chunks(
        query_embedding=query_embedding,
        top_k=3
    )

    context = "\n\n".join([
        chunk["chunk_text"]
        for chunk in top_chunks
    ])

    answer = generate_answer(
        question,
        context
    )

    print("\n===== TOP MATCHES =====\n")

    for chunk in top_chunks:

        print(f"File: {chunk['file_name']}")
        print(f"Score: {chunk['score']}")
        print(chunk["chunk_text"][:300])
        print("\n----------------\n")

    print("\n===== FINAL ANSWER =====\n")

    print(answer)


if __name__ == "__main__":

    question = input("Enter your question: ")

    ask_question(question)
