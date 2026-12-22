from collections.abc import AsyncIterator
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from ledgerlens.api.routes import get_auditor
from ledgerlens.db.session import get_db_session
from ledgerlens.llm.extractor import ExtractionError
from ledgerlens.main import create_app
from ledgerlens.schemas.audit import AuditResult, AuditStatus


async def fake_db_session() -> AsyncIterator[AsyncMock]:
    yield AsyncMock()


fake_auditor = AsyncMock()

app = create_app()
app.dependency_overrides[get_auditor] = lambda: fake_auditor
app.dependency_overrides[get_db_session] = fake_db_session


def test_upload_unsupported_media_type() -> None:
    client = TestClient(create_app())
    response = client.post(
        "/audits", files={"file": ("note.txt", b"hello", "text/plain")}
    )
    assert response.status_code == 415


def test_upload_valid_receipt() -> None:
    client = TestClient(app)
    fake_auditor.audit_receipt.return_value = AuditResult(
        status=AuditStatus.APPROVED, reasoning="dummy reasoning"
    )
    response = client.post(
        "/audits",
        files={"file": ("receipt.pdf", b"%PDF-fake", "application/pdf")},
    )
    assert response.status_code == 201
    assert response.json()["status"] == "approved"


def test_upload_extraction_error_returns_502() -> None:
    client = TestClient(app)
    fake_auditor.audit_receipt.side_effect = ExtractionError("Gemini down")
    response = client.post(
        "/audits",
        files={"file": ("receipt.pdf", b"%PDF-fake", "application/pdf")},
    )
    assert response.status_code == 502
    assert response.json()["detail"] == "Gemini down"
