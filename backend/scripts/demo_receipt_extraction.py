from pathlib import Path

from backend.app.extraction import extract_receipt

ROOT = Path(__file__).resolve().parents[2]
receipt_path = ROOT / "sample-data" / "receipt_002.txt"

receipt_text = receipt_path.read_text(
    encoding="utf-8"
)

result = extract_receipt(receipt_text)

print(result.model_dump_json(indent=2))
