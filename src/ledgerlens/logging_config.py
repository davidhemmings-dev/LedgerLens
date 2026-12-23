import re
import sys
from datetime import UTC, datetime
from json import dumps
from logging import Formatter, LogRecord, StreamHandler, getLogger

CARD_PATTERN = re.compile(r"\b(?:\d[ -]*?){13,19}\b")
EMAILS = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")


def redact_pii(text: str) -> str:
    text = CARD_PATTERN.sub("[REDACTED_CARD]", text)
    text = EMAILS.sub("[REDACTED_EMAIL]", text)
    return text


class JsonLogFormatter(Formatter):
    def format(self, record: LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": redact_pii(record.getMessage()),
            "exception": record.exc_info if not None else None,
        }

        return dumps(payload, ensure_ascii=False)


def configure_logging(level: str = "INFO") -> None:
    handler = StreamHandler(sys.stdout)
    handler.setFormatter(JsonLogFormatter())
    root = getLogger()
    root.setLevel(level)
    root.handlers = [handler]
