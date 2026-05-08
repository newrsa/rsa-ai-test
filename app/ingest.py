import os
import pandas as pd

from pypdf import PdfReader
from docx import Document

from chunking import chunk_text
from embedding import generate_embedding
from vector_store import store_embedding

DOCUMENTS_PATH = "../documents"


def extract_text(file_path):

    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".txt":

        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    elif ext == ".pdf":

        reader = PdfReader(file_path)

        text = ""

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text

        return text

    elif ext == ".docx":

        doc = Document(file_path)

        return "\n".join([p.text for p in doc.paragraphs])

    elif ext == ".csv":

        df = pd.read_csv(file_path)

        return df.to_string()

    else:
        return ""


def process_documents():

    files = os.listdir(DOCUMENTS_PATH)

    for file_name in files:

        file_path = os.path.join(
            DOCUMENTS_PATH,
            file_name
        )

        print(f"Processing: {file_name}")

        text = extract_text(file_path)

        if not text:
            continue

        chunks = chunk_text(text)

        for idx, chunk in enumerate(chunks):

            embedding = generate_embedding(
                        chunk,
                        input_type="passage"
                        )

            store_embedding(
                file_name=file_name,
                chunk_index=idx,
                chunk_text=chunk,
                embedding=embedding
            )

        print(f"Completed: {file_name}")


if __name__ == "__main__":

    process_documents()
