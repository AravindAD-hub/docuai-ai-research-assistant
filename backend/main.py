from pathlib import Path
from typing import List, Optional

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from fastapi import Depends, Header

from .config import MAX_UPLOAD_MB
from .retrieval.vector_store import VectorStore
from .ingestion.embedder import Embedder
from .services.document_service import DocumentService
from .services.chat_service import ChatService
from .services.auth_service import AuthError, AuthService


app = FastAPI(
    title="AI PDF Research Assistant",
    description="A document-grounded retrieval-augmented generation API.",
    version="1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

vector_store = VectorStore()
embedder = Embedder()
document_service = DocumentService(
    vector_store=vector_store,
    embedder=embedder,
)
chat_service = ChatService(document_service=document_service)
auth_service = AuthService()


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    document_ids: List[str] = Field(default_factory=list)
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[dict]
    insufficient_context: bool
    conversation_id: str
    timing: dict


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(max_length=128)


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)


def require_user(authorization: Optional[str] = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication is required.")
    token = authorization[7:].strip()
    try:
        return auth_service.get_user_by_token(token)
    except AuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@app.post("/auth/register")
def register(request: RegisterRequest):
    try:
        return auth_service.register(
            request.full_name,
            request.email,
            request.password,
        )
    except AuthError as exc:
        raise HTTPException(status_code=409 if "exists" in str(exc) else 400,
                            detail=str(exc)) from exc


@app.post("/auth/login")
def login(request: LoginRequest):
    try:
        return auth_service.login(request.email, request.password)
    except AuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@app.get("/auth/me")
def auth_me(user: dict = Depends(require_user)):
    return {"user": user}


@app.post("/auth/logout")
def logout(authorization: Optional[str] = Header(default=None)):
    if authorization and authorization.startswith("Bearer "):
        auth_service.logout(authorization[7:].strip())
    return {"logged_out": True}


@app.get("/health")
def health():
    return {
        "status": "ok",
        "documents": len(document_service.list_documents()),
        "vector_count": vector_store.count(),
    }


@app.post("/documents/upload")
def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    user: dict = Depends(require_user),
):
    filename = Path(file.filename or "document.pdf").name
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    first_bytes = file.file.read(5)
    file.file.seek(0)
    if first_bytes != b"%PDF-":
        raise HTTPException(status_code=400, detail="The file is not a valid PDF.")

    size = 0
    while True:
        chunk = file.file.read(1024 * 1024)
        if not chunk:
            break
        size += len(chunk)
        if size > MAX_UPLOAD_MB * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail=f"The PDF exceeds the configured {MAX_UPLOAD_MB} MB limit.",
            )
    file.file.seek(0)

    document = document_service.create_document(filename)
    document_service.save_upload(document, file.file)
    background_tasks.add_task(document_service.process_document, document["document_id"])
    return {
        "document_id": document["document_id"],
        "filename": filename,
        "status": "processing",
        "chunks_created": 0,
    }


@app.get("/documents")
def list_documents(user: dict = Depends(require_user)):
    return {"documents": document_service.list_documents()}


@app.get("/documents/{document_id}")
def get_document(document_id: str, user: dict = Depends(require_user)):
    document = document_service.get_document(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")
    return document


@app.post("/documents/{document_id}/reindex")
def reindex_document(
    document_id: str,
    background_tasks: BackgroundTasks,
    user: dict = Depends(require_user),
):
    document = document_service.get_document(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")
    background_tasks.add_task(document_service.process_document, document_id)
    return {"document_id": document_id, "status": "processing", "chunks_created": 0}


@app.delete("/documents/{document_id}")
def delete_document(document_id: str, user: dict = Depends(require_user)):
    if not document_service.delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"document_id": document_id, "deleted": True}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, user: dict = Depends(require_user)):
    try:
        return chat_service.answer(
            question=request.question.strip(),
            document_ids=request.document_ids,
            conversation_id=request.conversation_id,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/chat/history/{conversation_id}")
def chat_history(
    conversation_id: str,
    user: dict = Depends(require_user),
):
    history = chat_service.get_history(conversation_id)
    if not history:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return history


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8010, reload=True)
