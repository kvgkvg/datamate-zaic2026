#!/usr/bin/env python3
"""ANALYSIS ONLY: regex intent buckets; reference types are used only in reporting."""
from collections import Counter, defaultdict
import re
from pathlib import Path
import sys
from time import perf_counter
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.common import ROOT, DATA_ROOT, read_jsonl

# Ordered, mutually exclusive first-match buckets. No shop IDs, product names,
# answer text, or reference types participate in classification.
RULES = [
    ('Warranty / repairs / trade-ins', r'bao hanh|sua chua|thu may cu|doi cu|tho\b|tien cong|cong sua'),
    ('Profit / costs / margin', r'loi nhuan|lai gop|lai rong|bien lai|gia von|chi phi|loi gop'),
    ('Debt / repayments / receivables', r'\bno\b|cong no|phai thu|qua han|den han|tra cham'),
    ('Purchases / suppliers', r'nhap hang|phieu nhap|nhap ve|gia nhap|cua hang nhap|nhap binh quan|nha cung cap'),
    ('Inventory / batches / expiry', r'ton kho|ton cuoi|con ton|het han|han su dung|\bhsd\b|lo hang|sap het'),
    ('Price / price-change effects', r'tang gia|giam gia tu|doi gia|gia ban|don gia|ban.*gia bao|gia.*mot (?:ly|hop|cai)|gia niem yet'),
    ('Cancellations / returns', r'\bhuy\b|tra hang|hoan hang|hoan tien|bi tra'),
    ('Growth / percentage change', r'cung ky|tang hay giam|tang giam|thay doi.*(?:%|phan tram)|(?:%|phan tram).*thay doi|so voi.*(?:%|phan tram)|so vs.*%|chenh.*%'),
    ('Shares / rates / proportions', r'%|phan tram|ti le|ty le|chiem|ti trong|ty trong'),
    ('Averages / basket value', r'trung binh|binh quan|\baov\b|trungbinh|binh quaan|binh quan|moi (?:don|bill|hoa don)'),
    ('Customer rankings', r'(?:khach|ai).*(?:nhieu nhat|nhieu tien nhat|cao nhat|nhieu don nhat)|(?:top|top\s*\d+|\d+ khach).*khach|khach.*(?:dung dau|lon nhat)'),
    ('Product rankings', r'top|\btop\b|ban chay|chay nhat|hang nao.*nhat|mon nao.*nhat|san pham nao.*nhat|mat hang nao.*nhat|ban.*(?:nhieu nhat|it nhat)'),
    ('Peak dates / periods', r'ngay nao|thang nao|tuan nao|quy nao|cao nhat|thap nhat|nhieu tien nhat'),
    ('Threshold / repeat customer counts', r'tro len|it nhat|nhieu hon|vuot|dat tu|co may khach|bao nhieu khach|may mat hang'),
    ('Multi-period trends / comparisons', r'tang lien tuc|giam lien tuc|theo thu tu|3 thang|ba thang|so (?:sanh|doanh thu)|so voi|so vs|chenh|moi ben|tung thang|lan luot'),
    ('Payment / channel / shift breakdown', r'thanh toan|tien mat|chuyen khoan|\bcod\b|tai quay|kenh|ca sang|ca chieu|ca toi|online|zalo|shopee'),
    ('Order / delivery counts', r'(?:so|may|bao nhieu|bnhiu|bn|nhieu) (?:don|bill|hoa don|dot|chuyen)|dem.*don|tong.*don|don.*bao nhieu|duoc may don|tong.*dot'),
    ('Product / category sales quantity', r'(?:ban|tieu thu|xuat).*(?:bao nhieu|bnhiu|may|tong cong|duoc).*(?:kg|ly|cai|hop|vien|chai|lon|cay|bao|binh|thung|san pham)|(?:kg|ly|cai|hop|vien|chai|lon|cay).*ban|so luong|sluong'),
    ('Revenue / sales amount', r'doanh thu|dthu|\bdt\b|\brevenue\b|tien ban|ban.*(?:tien|dong)|tong.*tien|thu.*(?:tien|bnhiu)|ban duoc bao nhieu'),
    ('Other / needs review', r'.*'),
]
COMPILED = [(name, re.compile(pattern)) for name, pattern in RULES]


def normalize(text):
    text = unicodedata.normalize('NFD', text.lower().replace('đ', 'd'))
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def cluster_question(text):
    normalized = normalize(text)
    return next(name for name, pattern in COMPILED if pattern.search(normalized))


def distribution(counter):
    return ', '.join(f'{key}: {value}' for key, value in sorted(counter.items())) or '—'


def main():
    started = perf_counter()
    groups = defaultdict(lambda: {'train': [], 'public': []})
    for split, directory, reference in (
        ('train', 'train', DATA_ROOT / 'train/answers.jsonl'),
        ('public', 'public_test', DATA_ROOT / 'submission_gold.jsonl'),
    ):
        questions = read_jsonl(DATA_ROOT / directory / 'questions.jsonl')
        refs = read_jsonl(reference)
        if set(questions) != set(refs):
            raise ValueError(f'{split}: question/reference IDs differ')
        for qid, question in questions.items():
            groups[cluster_question(question['question'])][split].append((question, refs[qid]['type']))
    lines = ['# Question intent clusters', '',
             'Analysis only. Accent-stripped regex features; first matching rule wins. '
             'Reference answer types are added after classification. Counts cover all questions exactly once. '
             'These coarse buckets are exploratory, not ground-truth intent annotations.', '',
             '| Cluster | Train | Public | Train answer types | Public answer types |',
             '|---|---:|---:|---|---|']
    table = []
    for name, _ in RULES:
        group = groups[name]
        row = (f'| {name} | {len(group["train"])} | {len(group["public"])} | '
               f'{distribution(Counter(t for _, t in group["train"]))} | '
               f'{distribution(Counter(t for _, t in group["public"]))} |')
        table.append(row)
    total_train = sum(len(g['train']) for g in groups.values())
    total_public = sum(len(g['public']) for g in groups.values())
    table.append(f'| **Total** | **{total_train}** | **{total_public}** | | |')
    lines += table + ['']
    for name, _ in RULES:
        lines += [f'## {name}', '']
        for split in ('train', 'public'):
            lines += [f'### {split}: five examples (or all if fewer)', '']
            # Spread deterministic examples across the full bucket instead of an arbitrary first five.
            items = groups[name][split]
            indices = [i * (len(items) - 1) // (min(5, len(items)) - 1)
                       for i in range(min(5, len(items)))] if len(items) > 1 else list(range(len(items)))
            for index in indices:
                q, answer_type = items[index]
                text = q['question'].replace('\n', ' ')
                lines.append(f'- `{q["id"]}` ({q["business_id"]}, {q["as_of_date"]}, {answer_type}): {text}')
            if not items:
                lines.append('No examples.')
            lines += ['']
    destination = ROOT / 'artifacts/analysis/question_clusters.md'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text('\n'.join(lines), encoding='utf-8')
    print('\n'.join(lines[:len(table) + 6]))
    print(f'Output: {destination.relative_to(ROOT)}; runtime {perf_counter() - started:.3f}s')


if __name__ == '__main__':
    main()
