import json
from pathlib import Path

# chaỵ dự án: uv run app/ch4_document_reading/ch4_score.py

BASE = Path(__file__).parent
gold_path = BASE / "data/gold"
out_path = BASE / "out"


def nor_str(string: str) -> str:
    return "".join(string.lower().split())


true_positive = false_positive = false_negative = 0
print(
    f"Có {len(sorted(gold_path.glob('*.json')))} file gold: {[f.name for f in sorted(gold_path.glob('*.json'))]}"
)
for g in sorted(gold_path.glob("*.json")):
    gold = {nor_str(g) for g in json.loads(g.read_text(encoding="utf-8"))}
    extract_json = json.loads(
        (out_path / f"{g.stem}.extract.json").read_text(encoding="utf-8")
    )
    pred = {nor_str(f["name"]) for f in extract_json["features"]}
    true_positive += len(gold & pred)  # trích ra và đúng
    false_positive += len(pred - gold)  # trích ra nhưng không có trong đáp án (thừa)
    false_negative += len(gold - pred)  # có trong đáp án nhưng không trích ra (thiếu)
    print(
        f"{g.stem:<20} đúng {len(gold & pred):>3} thừa {len(pred - gold):>3} thiếu {len(gold - pred):>3}"
    )
    for x in pred - gold:
        print(f"   Thừa: {x}")
    for x in gold - pred:
        print(f"   Thiếu: {x}")
precision = (
    true_positive / (true_positive + false_positive)
    if true_positive + false_positive
    else 0
)
recall = (
    true_positive / (true_positive + false_negative)
    if true_positive + false_negative
    else 0
)
print(f"precision = {precision:.2f} recall = {recall:.2f}")
