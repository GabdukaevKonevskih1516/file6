# -*- coding: utf-8 -*-
"""make_submission: готовит файл solution.py для отправки в Яндекс.Контест (ИЗ-6).

Контест принимает исходный код, поэтому предсказания «зашиваются» в маленькую
программу, которая просто печатает их. Модели в ней нет и не нужно.

Использование в конце ноутбука:

    from make_submission import make_submission
    make_submission(variant=7,
                    test_ids=test["row_id"], test_scores=proba_test)
    # варианты 31–35 — ещё предсказания кросс-валидации на data.csv:
    make_submission(variant=33,
                    test_ids=test["row_id"], test_scores=proba_test,
                    oof_ids=data["row_id"], oof_scores=proba_oof)

proba_test — вероятность класса 1 для строк test.csv (модель, обученная на data.csv).
proba_oof  — результат cross_val_predict(..., method="predict_proba")[:, 1] на data.csv
             с теми же пятью частями, что в ноутбуке:
             StratifiedKFold(5, shuffle=True, random_state=42).
Дальше загрузите solution.py в Контест, в задачу «Проверка предсказаний ИЗ-6».
"""
import math


def _lines(ids, scores, name):
    ids, scores = list(ids), list(scores)
    if len(ids) != len(scores):
        raise ValueError(f"{name}: идентификаторов {len(ids)}, оценок {len(scores)}")
    out, seen = [], set()
    for i, s in zip(ids, scores):
        i, s = int(i), float(s)
        if math.isnan(s) or math.isinf(s):
            raise ValueError(f"{name}: оценка для row_id {i} — nan или inf; заполните пропуск")
        if i in seen:
            raise ValueError(f"{name}: row_id {i} встречается дважды")
        seen.add(i)
        out.append(f"{i},{s:.8g}")
    return out


def make_submission(variant, test_ids, test_scores, oof_ids=None, oof_scores=None,
                    path="solution.py"):
    variant = int(variant)
    if not 1 <= variant <= 35:
        raise ValueError("variant — число от 1 до 35")
    rows = _lines(test_ids, test_scores, "test")
    if 31 <= variant <= 35:
        if oof_ids is None or oof_scores is None:
            raise ValueError("Для вариантов 31–35 нужны ещё предсказания кросс-валидации "
                             "на data.csv: oof_ids и oof_scores (см. docstring)")
        rows += _lines(oof_ids, oof_scores, "oof")
    elif oof_ids is not None:
        rows += _lines(oof_ids, oof_scores, "oof")
    text = f"{variant}\nrow_id,score\n" + "\n".join(rows) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Файл собран make_submission: печатает предсказания, модели здесь нет.\n")
        f.write("import sys\n")
        f.write(f"sys.stdout.write({text!r})\n")
    kb = len(text) / 1024
    print(f"Готово: {path}, вариант {variant}, строк {len(rows)}, ≈{kb:.0f} КБ. "
          f"Загрузите его в Контест.")
    return path
