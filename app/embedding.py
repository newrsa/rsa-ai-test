from openai import OpenAI

from config import OPENAI_API_KEY, BASE_URL

client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url=BASE_URL
)

EMBED_MODEL = "nvidia/nv-embedqa-e5-v5"

CHAT_MODEL = ""


def generate_embedding(text, input_type="query"):

    response = client.embeddings.create(
        input=[text],
        model=EMBED_MODEL,
        extra_body={
            "input_type": input_type
        }
    )

    return response.data[0].embedding


def generate_answer(question, context):

    prompt = f"""
Answer the question using only the provided context.

Context:
{context}

Question:
{question}
"""

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content