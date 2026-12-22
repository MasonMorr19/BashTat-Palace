"""Build an optional, untracked four-language usage pack from the local FLORES+ cache."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "explorer/usage.local.js"
PREFIX = "window.BASHTAT_USAGE = "
REVISION = "678db6d442be1fba659c835c24dffb50e079ce38"
LANGS = ("bashkir", "tatar", "turkish", "russian")
# Only IDs, study cues and the forms to notice. No benchmark sentences in this file.
CASES = [
    ("village", "devtest-947", "Suggest a walk through a village", "ауылды", "авыл", "köyde", "деревне"),
    ("library", "dev-39", "Recommend a book to look for", "китапханаларында", "китапханәсенә", "kütüphanelerine", "библиотеку"),
    ("attention", "devtest-784", "Point out a safety warning", "иғтибар", "игътибар", "dikkat", "внимание"),
    ("bridge", "dev-682", "Describe a crossing near a waterfall", "күперҙән", "күпер", "Köprüden", "мосту"),
    ("lake", "dev-691", "Plan a boat trip", "күл", "күл", "gölde", "озеру"),
    ("cloud", "dev-292", "Report what appeared near a mountain", "болоттар", "болытлар", "bulutlar", "облака"),
    ("pencil", "devtest-643", "Talk about a familiar invention", "ҡәләм", "карандаш", "kurşun kalem", "карандаш"),
    ("ball", "dev-530", "Explain the rules of a game", "туптарҙы", "тупларны", "toplara", "мячи"),
    ("wing", "devtest-619", "Describe how insects fold their wings", "ҡанаттарын", "канатларын", "kanatlarını", "крылья"),
    ("eye", "dev-566", "Explain how we see", "күҙҙәргә", "күзләр", "gözlere", "глаз"),
    ("root", "dev-368", "Describe what an animal could chew", "тамырҙарҙы", "тамырларны", "kökleri", "корни"),
    ("milk", "devtest-555", "Explain why people kept animals", "һөт", "сөт", "süte", "молоко"),
]


def build(cache):
    sources = {}
    for lang in LANGS[:-1]:
        data = json.loads((ROOT / "app/data" / lang / "examples.json").read_text(encoding="utf-8"))
        sources[lang] = {s["id"]: s for s in data["sentences"] if s["src"] == "flores"}
    russian = {}
    for split in ("dev", "devtest"):
        with (cache / split / "rus_Cyrl.jsonl").open(encoding="utf-8") as f:
            for line in f:
                entry = json.loads(line)
                russian[f"{split}-{entry['id']}"] = entry
    cases = {}
    for concept, key, cue, *forms in CASES:
        en, = {s[key]["en"] for s in sources.values()}
        texts = {lang: s[key]["t"] for lang, s in sources.items()}
        texts["russian"] = russian[key]["text"]
        for lang, form in zip(LANGS, forms):
            if form not in texts[lang]:
                raise ValueError(f"Review {lang} focus word for {key}")
        cases[concept] = dict(id=key, cue=cue, english=en, texts=texts, forms=dict(zip(LANGS, forms)),
                              url=russian[key]["url"])
    return cases


if __name__ == "__main__":
    from huggingface_hub import snapshot_download
    cache = Path(snapshot_download("openlanguagedata/flores_plus", repo_type="dataset",
                                   revision=REVISION, local_files_only=True))
    pack = build(cache)
    OUTPUT.write_text(PREFIX + json.dumps(pack, ensure_ascii=False).replace("</", "<\\/") + ";\n", encoding="utf-8")
    print(f"{len(pack)} aligned contexts saved for local use only.")
