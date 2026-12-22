#!/usr/bin/env python3
"""Собирает solution.py из CSV с сырыми ответами модели для ИЗ-8."""
import argparse
import csv
import io
import re
from pathlib import Path


def make_submission(variant, csv_path, output_path="solution.py"):
    variant = str(variant)
    if not re.fullmatch(r"[0-9]{1,2}", variant) or not 1 <= int(variant) <= 35:
        raise ValueError("Укажите номер варианта от 1 до 35.")
    with Path(csv_path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ["row_id", "answer"]:
            raise ValueError("CSV должен начинаться с заголовка row_id,answer.")
        output = io.StringIO(newline="")
        output.write(f"{int(variant)}\n")
        writer = csv.writer(output)
        writer.writerow(["row_id", "answer"])
        ids = set()
        for row in reader:
            if len(row) != 2 or not re.fullmatch(r"[0-9]{1,8}", row[0]):
                raise ValueError("Каждая запись должна иметь формат row_id,answer.")
            row_id = int(row[0])
            if row_id in ids:
                raise ValueError(f"Повторяется row_id {row_id}.")
            ids.add(row_id)
            writer.writerow([row_id, row[1]])
        if not ids:
            raise ValueError("CSV не содержит ответов модели.")
    payload = output.getvalue()
    code = "import sys\n" + f"sys.stdout.buffer.write({payload!r}.encode('utf-8'))\n"
    dest = Path(output_path)
    dest.write_text(code, encoding="utf-8")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", help="номер варианта от 01 до 35")
    parser.add_argument("csv_path", type=Path, help="CSV со столбцами row_id,answer")
    parser.add_argument("-o", "--output", default="solution.py")
    args = parser.parse_args()
    print(make_submission(args.variant, args.csv_path, args.output))
