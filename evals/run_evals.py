from asyncio import run
from json import loads
from pathlib import Path

from ledgerlens.config import get_settings
from ledgerlens.llm.extractor import GeminiReceiptExtractor

DATASET_PATH = Path("evals/golden_dataset.jsonl")
MIME_TYPES: dict[str, str] = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
}


async def main() -> int:
    settings = get_settings()
    print(f" el modelo es {settings.gemini_model}")
    extractor = GeminiReceiptExtractor(
        api_key=settings.llm_api_key.get_secret_value(), model=settings.gemini_model
    )

    totals = 0
    passed = 0
    failures: list[str] = []

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()
            if not line:
                continue
            case = loads(line)
            file_path = Path(case["file"])
            file_bytes = file_path.read_bytes()
            mime_type = MIME_TYPES[file_path.suffix.lower()]
            result = await extractor.extract(file_bytes=file_bytes, mime_type=mime_type)
            expected_amount = case["expected_total_amount"]
            if result.total_amount is None or expected_amount is None:
                amount_ok = result.total_amount == expected_amount
            else:
                amount_ok = abs(result.total_amount - expected_amount) <= 0.01

            checks = [
                (
                    "is_valid_receipt",
                    result.is_valid_receipt == case["expected_is_valid_receipt"],
                    result.is_valid_receipt,
                    case["expected_is_valid_receipt"],
                ),
                (
                    "currency",
                    result.currency == case["expected_currency"],
                    result.currency,
                    case["expected_currency"],
                ),
                (
                    "category",
                    (result.category.value if result.category else None)
                    == case["expected_category"],
                    result.category,
                    case["expected_category"],
                ),
                (
                    "suspected_prompt_injection",
                    result.suspected_prompt_injection
                    == case["expected_prompt_injection"],
                    result.suspected_prompt_injection,
                    case["expected_prompt_injection"],
                ),
                (
                    "total_amount",
                    amount_ok,
                    result.total_amount,
                    expected_amount,
                ),
            ]

            for field, ok, actual, expected in checks:
                totals += 1
                if ok:
                    passed += 1
                else:
                    failures.append(
                        f"{case['file']} | {field}: got {actual!r}"
                        f", expected {expected!r}"
                    )

    accuracy = passed / totals if totals else 0.0
    print(f"Accuracy: {passed}/{totals} ({accuracy:.1%})")
    print(f"items fail: {failures}")
    return 0 if accuracy >= 0.85 else 1


if __name__ == "__main__":
    raise SystemExit(run(main()))
