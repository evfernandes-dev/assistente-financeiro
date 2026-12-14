"""Compare two classifiers on the same synthetic Portuguese expense descriptions."""

import argparse
import csv
from pathlib import Path

from llama_cpp import Llama, LlamaGrammar
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import make_pipeline

from app.categories import DEFAULT_CATEGORIES

LABELS = [name for name, kind in DEFAULT_CATEGORIES if kind == "expense"]
SEED = 42


def load_data():
    path = Path(__file__).with_name("expenses.csv")
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter=";"))
    splits = {"train": [], "test": []}
    seen = set()
    for row in rows:
        text = row["text"].strip()
        key = text.casefold()
        if not text or key in seen or row["category"] not in LABELS:
            raise ValueError(f"Invalid or duplicate example: {text}")
        seen.add(key)
        splits[row["split"]].append((text, row["category"]))
    return splits["train"], splits["test"]


def train_classifier(train):
    features = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), strip_accents="unicode")
    search = GridSearchCV(
        make_pipeline(features, LogisticRegression(max_iter=500)),
        {"logisticregression__C": [0.1, 1, 10]},
        scoring="f1_macro",
        cv=StratifiedKFold(n_splits=4, shuffle=True, random_state=SEED),
    )
    texts, labels = zip(*train, strict=True)
    search.fit(texts, labels)
    print("Best training parameters:", search.best_params_)
    return search.best_estimator_


def classify_with_llm(model, texts, *, numbered):
    if numbered:
        options = "\n".join(f"{i}. {name}" for i, name in enumerate(LABELS))
        label = "número"
        choices = {str(i): name for i, name in enumerate(LABELS)}
    else:
        options = ", ".join(LABELS)
        label = "nome"
        choices = {name: name for name in LABELS}
    prompt = f"Classifique a despesa. Responda somente com o {label} da categoria.\n{options}"
    alternatives = " | ".join(f'"{key}"' for key in choices)
    grammar = LlamaGrammar.from_string(f"root ::= {alternatives}", verbose=False)
    for text in texts:
        result = model.create_chat_completion(
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": text},
            ],
            temperature=0,
            max_tokens=1 if numbered else 16,
            grammar=grammar,
        )
        choice = result["choices"][0]["message"]["content"]
        yield choices[choice]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="Path to a local Qwen2.5 Instruct GGUF file")
    args = parser.parse_args()
    train, test = load_data()
    classifier = train_classifier(train)
    texts, expected = zip(*test, strict=True)
    model = Llama(model_path=args.model, seed=SEED, n_ctx=512, n_threads=6, verbose=False)
    predictions = {
        "TF-IDF + logistic regression": classifier.predict(texts),
        "Qwen (number)": list(classify_with_llm(model, texts, numbered=True)),
        "Qwen (name, exploratory)": list(classify_with_llm(model, texts, numbered=False)),
    }
    for name, predicted in predictions.items():
        hits = accuracy_score(expected, predicted, normalize=False)
        score = f1_score(expected, predicted, labels=LABELS, average="macro", zero_division=0)
        print(f"{name}: {int(hits)}/{len(test)} correct, macro F1 = {score:.3f}")
        for (text, label), guess in zip(test, predicted, strict=True):
            if guess != label:
                print(f"  {text}: expected {label}, got {guess}")


if __name__ == "__main__":
    main()
