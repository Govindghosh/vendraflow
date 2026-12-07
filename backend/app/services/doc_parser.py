import hashlib
import io
from dataclasses import dataclass

from pypdf import PdfReader

from app.core.config import get_settings
from app.core.constants import ALLOWED_DOCUMENT_EXTENSIONS, BYTES_PER_MB
from app.core.exceptions import AppError


@dataclass(frozen=True)
class ParsedDocument:
    file_name: str
    file_type: str
    file_hash_sha256: str
    full_text: str
    pages: list[tuple[int, str]]


def parse_document_bytes(file_name: str, content_bytes: bytes) -> ParsedDocument:
    """Safely validate and extract text + page metadata from PDF, TXT, or Markdown uploads."""
    settings = get_settings()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * BYTES_PER_MB
    if not content_bytes:
        raise AppError("VALIDATION_ERROR", "Uploaded file is empty.", status_code=422)
    if len(content_bytes) > max_bytes:
        raise AppError(
            "VALIDATION_ERROR",
            f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
            status_code=422,
        )

    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    if ext not in ALLOWED_DOCUMENT_EXTENSIONS:
        raise AppError(
            "VALIDATION_ERROR",
            "Unsupported file type. Allowed formats: PDF, TXT, Markdown (.md).",
            status_code=422,
        )

    file_hash = hashlib.sha256(content_bytes).hexdigest()

    if ext in {"txt", "md"}:
        try:
            text = content_bytes.decode("utf-8")
        except UnicodeDecodeError:
            text = content_bytes.decode("latin-1", errors="replace")
        cleaned = text.strip()
        if not cleaned:
            raise AppError(
                "VALIDATION_ERROR", "Uploaded text document has no readable content.", 422
            )
        return ParsedDocument(
            file_name=file_name,
            file_type=ext,
            file_hash_sha256=file_hash,
            full_text=cleaned,
            pages=[(1, cleaned)],
        )

    pages: list[tuple[int, str]] = []
    try:
        import pdfplumber

        with pdfplumber.open(io.BytesIO(content_bytes)) as pdf:
            for idx, page in enumerate(pdf.pages, start=1):
                page_txt = (page.extract_text() or "").strip()
                if page_txt:
                    pages.append((idx, page_txt))
    except Exception:
        pages = []

    if not pages:
        try:
            reader = PdfReader(io.BytesIO(content_bytes))
            for idx, page in enumerate(reader.pages, start=1):
                page_txt = (page.extract_text() or "").strip()
                if page_txt:
                    pages.append((idx, page_txt))
        except Exception as exc:
            raise AppError("VALIDATION_ERROR", "Failed to parse PDF document.", 422) from exc

    full_text = "\n\n".join(txt for _, txt in pages).strip()
    if not full_text:
        raise AppError("VALIDATION_ERROR", "Uploaded PDF contains no extractable text.", 422)

    return ParsedDocument(
        file_name=file_name,
        file_type="pdf",
        file_hash_sha256=file_hash,
        full_text=full_text,
        pages=pages,
    )
