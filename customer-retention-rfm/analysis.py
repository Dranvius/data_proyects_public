"""Reproducible, fictional customer purchase history and retention analysis."""
import csv
import json
import random
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CUTOFF = date(2025, 7, 1)
MONTHS = [f'2025-{m:02d}' for m in range(1, 7)]


def generate(seed=42):
    rng = random.Random(seed)
    rows = []
    for customer in range(1, 601):
        first = rng.randint(1, 6)
        propensity = rng.choice([.25, .45, .65, .85])
        for month in range(first, 7):
            if month != first and rng.random() >= propensity:
                continue
            for _ in range(rng.randint(1, 3)):
                rows.append((len(rows)+1, customer, f'2025-{month:02d}-{rng.randint(1, 28):02d}', rng.randrange(35000, 450001, 1000)))
    return rows


def connect(rows):
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.executescript((ROOT/'queries.sql').read_text(encoding='utf-8'))
    db.executemany('INSERT INTO orders VALUES (?,?,?,?)', rows)
    return db


def analyze(rows):
    with connect(rows) as db:
        summary = dict(db.execute('SELECT * FROM metrics').fetchone())
        for name in ('rfm','segments','cohorts','monthly'):
            summary[name] = [dict(r) for r in db.execute(f'SELECT * FROM {name}')]
    return summary


def save_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    rows = generate()
    result = analyze(rows)
    (ROOT/'data').mkdir(exist_ok=True)
    (ROOT/'reports').mkdir(exist_ok=True)
    save_csv(ROOT/'data'/'orders.csv', [dict(zip(('order_id','customer_id','order_date','revenue_cop'), r)) for r in rows])
    for name in ('rfm','segments','cohorts','monthly'):
        save_csv(ROOT/'reports'/f'{name}.csv', result[name])
    (ROOT/'reports'/'summary.json').write_text(json.dumps({k:v for k,v in result.items() if k!='rfm'}, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('rfm','cohorts','monthly','segments')}, indent=2))


if __name__ == '__main__':
    main()

