from langchain_chroma import Chroma
from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI
)
from langchain_core.prompts import ChatPromptTemplate

from app.config import (
    CHROMA_DIR,
    COLLECTION_NAME,
    ROLE_ACCESS
)


embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

vectorstore = Chroma(
    persist_directory=CHROMA_DIR,
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings
)

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)


PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are a secure company document assistant.

Answer ONLY using the supplied authorized context.

Never reveal information outside the user's role.

If the context does not contain enough information,
say:

I don't have enough authorized information to answer.

Always mention the source filename."""
    ),
    (
        "human",
        """Question:
{question}

Authorized Context:
{context}"""
    )
])


def search(question, role):

    allowed_departments = ROLE_ACCESS.get(role)

    if not allowed_departments:

        return {
            "answer": "Invalid role.",
            "sources": [],
            "blocked": True
        }

    candidates = vectorstore.similarity_search(
        question,
        k=15
    )

    authorized = []

    for document in candidates:

        department = document.metadata.get(
            "department"
        )

        allowed_roles = document.metadata.get(
            "allowed_roles",
            ""
        ).split(",")

        if (
            department in allowed_departments
            and role in allowed_roles
        ):
            authorized.append(document)

    authorized = authorized[:5]

    if not authorized:

        return {
            "answer":
            "I don't have enough authorized information to answer.",
            "sources": [],
            "blocked": True
        }

    context = "\n\n".join(
        f"[Source: {doc.metadata.get('filename')}]\n"
        f"{doc.page_content}"
        for doc in authorized
    )

    response = llm.invoke(
        PROMPT.format_messages(
            question=question,
            context=context
        )
    )

    sources = list({
        doc.metadata.get("filename")
        for doc in authorized
    })

    return {
        "answer": response.content,
        "sources": sources,
        "blocked": False
    }