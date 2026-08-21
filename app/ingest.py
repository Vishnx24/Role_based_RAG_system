from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import CHROMA_DIR, COLLECTION_NAME


ROLE_MAP = {
    "public": ["employee", "hr", "finance", "engineering", "admin"],
    "hr": ["hr", "admin"],
    "finance": ["finance", "admin"],
    "engineering": ["engineering", "admin"],
}

def load_txt(document):
    loader = TextLoader(document, encoding="utf-8")
    return loader.load()

def load_documents():

    documents = []

    for file in Path("documents").rglob("*.txt"):

        department = file.parent.name

        loaded = load_txt(str(file))

        for document in loaded:

            document.metadata.update({
                "department": department,
                "filename": file.name,
                "allowed_roles": ",".join(
                    ROLE_MAP[department]
                )
            })

            documents.append(document)

    return documents


def ingest():

    documents = load_documents()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100
    )

    chunks = splitter.split_documents(documents)

    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001"
    )

    Chroma.from_documents(
        chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIR,
        collection_name=COLLECTION_NAME
    )

    print(f"Indexed {len(chunks)} chunks.")


if __name__ == "__main__":
    ingest()