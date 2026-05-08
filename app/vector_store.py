import json
import numpy as np

from sqlalchemy import create_engine, text
from sklearn.metrics.pairwise import cosine_similarity

from config import (
    MYSQL_HOST,
    MYSQL_USER,
    MYSQL_PASSWORD,
    MYSQL_DATABASE
)

DATABASE_URL = (
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
    f"@{MYSQL_HOST}/{MYSQL_DATABASE}"
)

engine = create_engine(DATABASE_URL)


def store_embedding(
    file_name,
    chunk_index,
    chunk_text,
    embedding
):

    with engine.connect() as conn:

        query = text("""
            INSERT INTO document_embeddings
            (
                file_name,
                chunk_index,
                chunk_text,
                embedding
            )
            VALUES
            (
                :file_name,
                :chunk_index,
                :chunk_text,
                :embedding
            )
        """)

        conn.execute(
            query,
            {
                "file_name": file_name,
                "chunk_index": chunk_index,
                "chunk_text": chunk_text,
                "embedding": json.dumps(embedding)
            }
        )

        conn.commit()


def search_similar_chunks(query_embedding, top_k=3):

    with engine.connect() as conn:

        query = text("""
            SELECT
                file_name,
                chunk_index,
                chunk_text,
                embedding
            FROM document_embeddings
        """)

        results = conn.execute(query).fetchall()

    similarities = []

    query_embedding = np.array(query_embedding).reshape(1, -1)

    for row in results:

        stored_embedding = np.array(
            json.loads(row.embedding)
        ).reshape(1, -1)

        similarity = cosine_similarity(
            query_embedding,
            stored_embedding
        )[0][0]

        similarities.append({
            "file_name": row.file_name,
            "chunk_text": row.chunk_text,
            "score": similarity
        })

    similarities.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return similarities[:top_k]
