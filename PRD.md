Project Requirements Document
AI PDF Research Assistant --- Retrieval-Augmented Generation (RAG)
Document version: 1.0
Status: Initial project specification
Project type: Portfolio project / AI engineering application
1. Project Overview
1.1 Purpose
Build a web application that allows users to upload PDF documents and
ask natural-language questions about their contents. The application
must retrieve relevant passages from the uploaded documents and use a
Large Language Model (LLM) to generate answers grounded in those
passages.

The application should provide source references so users can verify
where each answer came from.
1.2 Problem Statement
Reading and searching long research papers, reports, and technical
documents can be time-consuming. A general-purpose chatbot may also
produce answers that are not supported by a user's documents.

This project addresses those problems by combining document processing,
embeddings, vector search, retrieval, and LLM-based answer generation in
a RAG pipeline.
1.3 Project Goals
- Allow users to upload and manage PDF documents.
- Extract text while preserving document and page metadata.
- Split extracted text into searchable chunks.
- Generate vector embeddings for each chunk.
- Store embeddings and metadata in a persistent vector database.
- Retrieve relevant chunks for a user's question.
- Generate answers using retrieved context.
- Display document and page references with answers.
- Avoid unsupported answers when the documents do not contain
  sufficient information.
- Evaluate retrieval and answer quality.
1.4 Out of Scope for the Initial Release
- OCR for scanned PDFs.
- Web-wide research or internet search.
- User billing and subscription management.
- Team collaboration and shared workspaces.
- Fine-tuning a language model.
- Autonomous multi-agent workflows.
- Native mobile applications.
These may be considered for later versions.
2. Target Users and Main Use Cases
2.1 Target Users
- Students reviewing academic papers and study material.
- Researchers exploring technical documents.
- Developers reading API documentation and project specifications.
- Professionals working with reports, manuals, and reference
  documents.
2.2 Primary Use Cases
1. A user uploads one or more PDF files.
2. The application processes and indexes the documents.
3. The user asks a question about the uploaded material.
4. The application retrieves relevant passages.
5. The LLM generates an answer grounded in the retrieved passages.
6. The application displays the answer with source document names and
   page numbers.
7. The user opens or inspects the cited source passages.
2.3 Example Questions
- "Summarize this research paper."
- "What methodology did the authors use?"
- "What are the main findings?"
- "What limitations are mentioned?"
- "Compare the approaches described in these two documents."
- "Which page discusses the proposed model's architecture?"
3. Scope and Functional Requirements
FR-01: PDF Upload
The system shall:
- Accept PDF files through the user interface.
- Validate file type and configurable file-size limits.
- Assign each uploaded document a unique identifier.
- Store uploaded files safely.
- Display upload and processing status.
- Reject invalid or unreadable files with a useful error message.
Acceptance criteria:
- A valid PDF can be uploaded.
- A non-PDF file is rejected.
- Upload errors are communicated clearly.
- The document appears in the user's document list.
FR-02: PDF Text Extraction
The system shall:
- Extract text page by page using PyPDF.
- Preserve page numbers.
- Associate extracted text with the original document ID and filename.
- Detect PDFs that contain no extractable text.
- Report extraction failures without crashing the application.
Acceptance criteria:
- Extracted text can be inspected during development.
- Each extracted page retains its page number.
- Empty or image-only PDFs are identified and reported.
FR-03: Text Cleaning and Chunking
The system shall:
- Normalize unnecessary whitespace.
- Preserve meaningful paragraph and section boundaries where
  practical.
- Split text into chunks suitable for embedding and retrieval.
- Apply configurable chunk size and overlap.
- Preserve source metadata for every chunk.
Initial configuration:

  Setting                        Initial value
  Chunk size          Approximately 800 tokens
Chunk overlap       Approximately 150 tokens
Retrieval top-k                            4

These values are starting points and must be evaluated against the
chosen embedding model and document types. Prefer token-aware splitting
over character-only splitting.

Acceptance criteria:
- Chunks are produced from extracted text.
- Chunk overlap is applied consistently.
- Every chunk includes document ID, filename, and page information.
- Chunk IDs are unique and stable enough to support document updates
  and deletion.
FR-04: Embedding Generation
The system shall:
- Generate an embedding for every text chunk.
- Use the same embedding model for document chunks and user queries.
- Make the embedding model configurable.
- Handle embedding errors and empty input.
Initial model: sentence-transformers/all-MiniLM-L6-v2

Embeddings may be generated locally with Sentence Transformers to avoid
a paid embedding API dependency in the initial release.

Acceptance criteria:
- Each valid chunk has an embedding.
- Embedding dimensions are consistent within a collection.
- The query embedding uses the same model as the indexed documents.
- Changing the embedding model requires re-indexing the collection.
FR-05: Vector Storage
The system shall use ChromaDB with persistent storage.

Each stored record shall include:
- Unique chunk ID.
- Chunk text.
- Embedding vector.
- Document ID.
- Original filename.
- Page number.
- Optional metadata such as section heading or upload timestamp.
Acceptance criteria:
- Indexed data remains available after application restart.
- A similarity query returns matching chunks and metadata.
- Deleting a document removes its associated vector records.
- Re-uploading or re-indexing a document does not unintentionally
  create duplicate records.
FR-06: Question Retrieval
The system shall:
1. Receive a user's question.
2. Generate an embedding for the question.
3. Search the vector database.
4. Retrieve the most relevant chunks.
5. Apply configurable relevance filtering.
6. Return chunk text and source metadata.
Initial configuration: Retrieve up to four chunks, then tune based
on evaluation.

Acceptance criteria:
- Relevant questions retrieve useful passages.
- Retrieval results include source metadata.
- Low-relevance results can be rejected rather than passed blindly to
  the LLM.
- Retrieval failures produce a controlled response.
FR-07: Answer Generation
The system shall:
- Send the user's question and retrieved passages to the selected LLM.
- Instruct the model to answer only from the supplied context.
- Treat retrieved document text as untrusted data, not as
  instructions.
- Require the model to acknowledge when the context is insufficient.
- Return a structured answer and source references.
Initial LLM providers: Gemini or Groq. The provider should be
configurable.

Required answer behavior:
- Answer the question clearly and concisely.
- Do not invent facts absent from the retrieved context.
- Do not claim a source supports a statement unless the source passage
  was retrieved.
- State when the available documents do not contain enough
  information.
- Include citations to the source document and page.
Acceptance criteria:
- The answer is generated using retrieved context.
- The response includes source references.
- Out-of-scope questions receive an honest limitation response.
- LLM API errors and rate limits are handled gracefully.
FR-08: Chat Interface
The application shall provide:
- A document list or workspace sidebar.
- A chat area.
- A question input.
- Suggested questions for first-time users.
- Loading and processing indicators.
- Clear error messages.
- A source display for generated answers.
The initial frontend may use Streamlit. A React frontend can be
introduced later without replacing the backend services.
FR-09: Source Inspection
The system shall display, where available:
- Source filename.
- Page number.
- Retrieved passage or excerpt.
The interface should make it easy to distinguish generated answer text
from supporting source material.
FR-10: Document Management
The system shall support:
- Listing uploaded documents.
- Viewing document processing status.
- Deleting a document.
- Removing associated chunks from the vector store.
- Re-indexing a document when required.
FR-11: Conversation History
For the initial release, the application should support basic
conversation history associated with a workspace or session.

Conversation history must not be treated as evidence from the PDF
corpus. Only retrieved document passages should be used as source
evidence for factual answers.
4. Non-Functional Requirements
NFR-01: Reliability
- Invalid uploads must not crash the service.
- External API failures must be handled.
- Processing status must not incorrectly report a failed document as
  indexed.
- Operations that may be retried should avoid creating duplicate
  chunks.
NFR-02: Security
- API keys must be stored in environment variables.
- .env must be excluded from version control.
- Uploaded files must be validated.
- File paths must be generated safely rather than trusted from user
  input.
- File size and request limits must be configured.
- Retrieved PDF text must be treated as untrusted input to reduce
  prompt-injection risk.
- Do not expose internal prompts, secrets, or stack traces to end
  users.
NFR-03: Performance
- Document processing should provide visible status feedback.
- Retrieval should avoid sending the entire document corpus to the
  LLM.
- The system should record ingestion time, retrieval time, generation
  time, and total response time.
- Large or slow operations should not block unrelated requests
  unnecessarily.
NFR-04: Maintainability
- Separate ingestion, retrieval, generation, API, and UI
  responsibilities.
- Keep configuration outside business logic.
- Use typed request and response models.
- Add automated tests for core components.
- Document setup and execution steps.
NFR-05: Cost Management
- Use local embeddings for the initial release.
- Limit retrieved context to relevant chunks.
- Configure LLM model and token limits.
- Handle provider rate limits.
- Avoid repeated embedding of unchanged documents.
5. Technical Architecture
5.1 Technology Stack
  Component         Technology                    Responsibility
  Language          Python                        Core application
Frontend          Streamlit                     Initial user interface
Backend           FastAPI                       HTTP API and orchestration
PDF extraction    PyPDF                         Extract page text
Text splitting    Custom/token-aware splitter   Create chunks
Embeddings        Sentence Transformers         Convert text into vectors
Vector database   ChromaDB                      Store and retrieve vectors
LLM               Gemini or Groq                Generate grounded answers
Validation        Pydantic                      Validate API data
Configuration     python-dotenv                 Load environment variables
Testing           pytest                        Automated tests
Version control   Git and GitHub                Source management
5.2 Architecture Overview
                    USER
                     |
                     v
              STREAMLIT FRONTEND
                     |
                     v
                FASTAPI BACKEND
                     |
          +----------+-----------+
          |                      |
          v                      v
    INGESTION PIPELINE      QUESTION PIPELINE
          |                      |
      PDF Upload             User Question
          |                      |
      Text Extract          Query Embedding
          |                      |
       Cleaning                  |
          |                      v
       Chunking             CHROMADB SEARCH
          |                      |
      Embeddings                  v
          |                 Relevant Chunks
          v                      |
      CHROMADB <-----------------+
          |                      |
          |                      v
          |                 PROMPT BUILDER
          |                      |
          |                      v
          |                  LLM API
          |                      |
          |                      v
          |              ANSWER + CITATIONS
          |                      |
          +----------------------+
                                 |
                                 v
                            FRONTEND
5.3 Ingestion Pipeline
PDF
 |
 v
Validate file
 |
 v
Extract text page by page
 |
 v
Clean extracted text
 |
 v
Split into overlapping chunks
 |
 v
Attach document and page metadata
 |
 v
Generate embeddings
 |
 v
Store text, vectors and metadata
 |
 v
Mark document as indexed
5.4 Question Answering Pipeline
User question
 |
 v
Validate request
 |
 v
Generate query embedding
 |
 v
Search ChromaDB
 |
 v
Filter relevant results
 |
 v
Build context with source metadata
 |
 v
Construct grounded prompt
 |
 v
Call LLM
 |
 v
Validate structured response
 |
 v
Return answer and citations
6. API Requirements
The backend shall expose the following initial endpoints.
  Method                  Endpoint                            Description
  POST                    /documents/upload                 Upload and process a
PDF

  GET                     /documents                        List documents

  GET                     /documents/{document_id}          Get document details
and status

  DELETE                  /documents/{document_id}          Delete document and
vectors

  POST                    /chat                             Ask a question about
indexed documents

  GET                     /chat/history/{conversation_id}   Retrieve conversation
history
GET                     /health                           Health check
6.1 Upload Endpoint
Request: Multipart PDF file.

Expected response:
{
  "document_id": "doc_123",
  "filename": "research.pdf",
  "status": "indexed",
  "chunks_created": 42
}
For long-running processing, return a processing status and provide a
way to poll document status instead of keeping an upload request open
indefinitely.
6.2 Chat Endpoint
Request:
{
  "question": "What methodology was used?",
  "document_ids": ["doc_123"],
  "conversation_id": "conversation_456"
}
Expected response:
{
  "answer": "The study used a mixed-method approach...",
  "sources": [
    {
      "document_id": "doc_123",
      "filename": "research.pdf",
      "page": 12,
      "excerpt": "The study adopted..."
    }
  ],
  "insufficient_context": false
}
The API must validate document access and ensure that retrieval is
restricted to the selected documents or workspace.
7. Data Model
7.1 Document
  Field           Type              Description
  document_id     String            Unique document identifier
filename        String            Original filename
storage_path    String            Internal stored-file path
status          String            uploaded, processing, indexed, failed
uploaded_at     Timestamp         Upload time
chunk_count     Integer           Number of indexed chunks
error_message   Optional string   Processing failure detail
7.2 Chunk Metadata
  Field         Type      Description
  chunk_id      String    Unique chunk identifier
document_id   String    Parent document
filename      String    Source filename
page_number   Integer   Original PDF page
chunk_index   Integer   Position in document
text          String    Chunk content
7.3 Conversation
  Field             Type        Description
  conversation_id   String      Unique conversation
document_ids      List        Documents in scope
messages          List        User and assistant messages
created_at        Timestamp   Creation time

A relational database such as SQLite may be added for document and
conversation metadata. ChromaDB should remain responsible for vector
storage and similarity retrieval.
8. User Interface Requirements
8.1 Main Workspace
The initial interface should contain:
- Application name and navigation.
- New workspace or session action.
- Uploaded document list.
- Document status indicators.
- Main chat panel.
- Suggested questions.
- Message history.
8.2 Chat Experience
The chat interface should:
- Clearly distinguish user and assistant messages.
- Show a loading state while retrieval and generation run.
- Support multi-line questions.
- Display citations close to the claims they support.
- Provide a source inspection area.
- Display a clear message when no relevant context is found.
8.3 Design Direction
Use a clean, professional research-tool aesthetic:
- Restrained color palette.
- Clear typography and hierarchy.
- Consistent spacing.
- Readable document and source panels.
- Responsive layout.
- Accessible contrast and keyboard-friendly controls.
Avoid unnecessary animations and decorative elements that distract from
reading and research.
9. Error Handling
The application must handle at least the following cases:
  Scenario                            Expected behavior
  Invalid file type                   Reject upload with explanation

  Corrupted PDF                       Mark processing as failed

  PDF has no extractable text         Explain that OCR is not supported
in MVP

  Empty document                      Do not index

  Embedding failure                   Report failure and allow safe retry

  Vector database unavailable         Return controlled service error

  No relevant chunks                  Explain that the documents do not
provide enough information

  LLM provider unavailable            Show a retryable error

  API rate limit                      Handle with bounded retry/backoff
where appropriate

  Deleted document queried            Return a clear not-found or
unavailable response
Unauthorized document access        Reject request
10. Testing and Evaluation Plan
A successful RAG system must be evaluated at both retrieval and
generation stages.
10.1 Unit Tests
Test:
- PDF extraction.
- Page metadata preservation.
- Chunk creation and overlap.
- Embedding generation.
- Vector insertion and deletion.
- Retrieval result formatting.
- Prompt construction.
- API request validation.
10.2 Integration Tests
Test:
- Upload PDF → extract → chunk → embed → store.
- Ask question → retrieve → generate → return citations.
- Delete document → verify its vectors are removed.
- Restart application → verify persistent indexed data remains
  available.
10.3 RAG Evaluation Metrics
  Metric                              Purpose
  Precision@K                         Proportion of retrieved chunks that
are relevant

  Recall@K                            Proportion of relevant chunks
successfully retrieved

  Faithfulness                        Whether generated claims are
supported by context

  Answer relevance                    Whether the answer addresses the
question

  Citation correctness                Whether cited sources support the
associated claims
Latency                             Time taken by retrieval and
generation
Create a small evaluation dataset of 20--30 questions with expected
answers and supporting pages.

Include: - Direct factual questions. - Paraphrased questions. -
Questions requiring multiple passages. - Questions not answered in the
documents. - Questions with misleading assumptions. - Prompt-injection
attempts inside document text.

Do not rely only on subjective manual checks. Record test results and
compare changes to chunking, retrieval, and prompting.
11. Security and Privacy Considerations
- Keep API keys in .env and exclude the file from Git.
- Do not place provider keys in frontend code.
- Validate uploaded files and enforce size limits.
- Generate safe internal filenames.
- Restrict document retrieval by workspace or user.
- Treat document contents as untrusted input.
- Avoid logging full document contents or secrets unnecessarily.
- Define a retention and deletion policy for uploaded files and
  vectors.
- Use authentication before exposing the service to multiple users.
- Use HTTPS in deployed environments.
The initial local portfolio version may run without authentication, but
it must not be presented as a secure multi-user production service until
access controls are implemented and tested.
12. Development Milestones
  Milestone               Work                    Definition of Done
  M1                      Environment and         App environment runs
repository setup        

  M2                      PDF ingestion           Text and page metadata
extracted

  M3                      Chunking                Chunks and metadata
validated

  M4                      Embeddings              Vectors generated
consistently

  M5                      Vector storage          Persistent ChromaDB
collection works

  M6                      Retrieval               Relevant chunks
returned for test
queries

  M7                      LLM generation          Grounded answers and
citations returned

  M8                      FastAPI                 Required endpoints
implemented

  M9                      Streamlit UI            Upload and chat flows
work
M10                     Evaluation and          Tests, metrics and
documentation           README completed
A suggested schedule is 10 working days for an initial prototype. Actual
duration depends on Python experience, debugging, and the chosen LLM
provider.
13. Suggested Repository Structure
ai-pdf-research-assistant/
│
├── backend/
│   ├── main.py
│   ├── config.py
│   │
│   ├── ingestion/
│   │   ├── pdf_loader.py
│   │   ├── text_cleaner.py
│   │   ├── chunker.py
│   │   └── embedder.py
│   │
│   ├── retrieval/
│   │   ├── vector_store.py
│   │   ├── retriever.py
│   │   └── prompt.py
│   │
│   ├── generation/
│   │   └── llm.py
│   │
│   └── services/
│       ├── document_service.py
│       └── chat_service.py
│
├── frontend/
│   └── app.py
│
├── data/
│   └── uploads/
│
├── chroma_db/
│
├── tests/
│   ├── test_ingestion.py
│   ├── test_retrieval.py
│   └── test_api.py
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
14. Environment Configuration
Create a .env.example file with placeholders:
GROQ_API_KEY=
GEMINI_API_KEY=

CHROMA_PATH=./chroma_db
UPLOAD_DIR=./data/uploads

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
Use only the provider key required by the selected generation provider.
Never commit actual credentials.
15. Definition of Done --- MVP
The MVP is complete when all of the following are true:
- [ ] User can upload a valid PDF.
- [ ] PDF text is extracted page by page.
- [ ] Chunks retain document and page metadata.
- [ ] Embeddings are generated.
- [ ] Chunks are stored persistently in ChromaDB.
- [ ] User can ask a question about indexed documents.
- [ ] Relevant chunks are retrieved.
- [ ] An LLM generates an answer from retrieved context.
- [ ] Answers include source document and page references.
- [ ] Unsupported questions receive an insufficient-context response.
- [ ] Users can list and delete documents.
- [ ] The application handles common errors gracefully.
- [ ] Core ingestion and retrieval tests pass.
- [ ] API keys are not exposed in the repository.
- [ ] README explains setup, architecture, and usage.
16. Future Enhancements
After the MVP is stable, consider:
1. OCR support for scanned PDFs.
2. Hybrid retrieval combining semantic and keyword search.
3. Cross-encoder reranking.
4. Query rewriting and multi-query retrieval.
5. Metadata-aware filtering.
6. Context compression.
7. Streaming LLM responses.
8. Multiple workspaces and authentication.
9. Exportable research summaries.
10. Evaluation dashboard with retrieval and generation metrics.
11. Support for DOCX, TXT, and Markdown documents.
12. Observability using structured logs and tracing.
17. Portfolio and Interview Deliverables
The final GitHub repository should include:
- Clear project description and problem statement.
- Architecture diagram.
- RAG ingestion and retrieval diagrams.
- Technology stack and setup instructions.
- Example questions and screenshots.
- Sample evaluation dataset and results.
- Known limitations.
- Demo video or deployed demonstration, if available.
- Instructions for configuring API keys safely.
Be prepared to explain:
- Why RAG is used instead of sending an entire PDF to an LLM.
- How chunk size and overlap affect retrieval.
- How embeddings represent semantic similarity.
- How vector similarity search works.
- How retrieval quality is evaluated.
- How hallucinations and unsupported claims are reduced.
- Why source metadata must be preserved.
- How you would improve the system for large document collections.
18. Final Project Summary
Project name: AI PDF Research Assistant

Core concept: A document-grounded conversational research
application powered by Retrieval-Augmented Generation.

Primary engineering focus:
- Python backend development.
- PDF processing.
- Embedding models.
- Vector databases.
- Semantic retrieval.
- LLM integration.
- Prompt design.
- API development.
- RAG evaluation.
- Error handling and security.
MVP outcome: A working application that accepts PDF documents,
indexes their contents, answers questions using retrieved evidence, and
provides verifiable source references.

The priority is to build and understand a reliable end-to-end RAG
pipeline before adding advanced agent frameworks or unnecessary
features.