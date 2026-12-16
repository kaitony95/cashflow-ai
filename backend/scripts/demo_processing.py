from pathlib import Path

from backend.app.processing import process_receipt

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / "sample-data" / "receipt_003.txt"

text = path.read_text(encoding="utf-8")

result = process_receipt(text)

print(result.model_dump_json(indent=2))
