from dotenv import load_dotenv

load_dotenv()


CHROMA_DIR = "./chroma_db"
COLLECTION_NAME = "company_documents"

ROLE_ACCESS = {
    "employee": ["public"],
    "hr": ["public", "hr"],
    "finance": ["public", "finance"],
    "engineering": ["public", "engineering"],
    "admin": ["public", "hr", "finance", "engineering"],
}