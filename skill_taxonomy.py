"""Audit a skill vocabulary and aggregate coverage of fictional labels."""
import argparse
import json
import unicodedata
from collections import Counter
from pathlib import Path


def normalized(label):
    if not isinstance(label, str) or len(label) > 200:
        raise ValueError('invalid label')
    if any(unicodedata.category(c).startswith('C') for c in label):
        raise ValueError('control or invisible character')
    key = ' '.join(unicodedata.normalize('NFKC', label).casefold().split())
    if not key or len(key) > 200:
        raise ValueError('invalid normalized label')
    return key


def audit(payload):
    if not isinstance(payload, dict) or set(payload) != {'taxonomy', 'labels'}:
        raise ValueError('invalid input fields')
    taxonomy, labels = payload['taxonomy'], payload['labels']
    if not isinstance(taxonomy, list) or not 1 <= len(taxonomy) <= 10000:
        raise ValueError('invalid taxonomy size')
    if not isinstance(labels, list) or len(labels) > 50000:
        raise ValueError('invalid labels size')
    index, canonical = {}, set()
    for row in taxonomy:
        if not isinstance(row, dict) or set(row) != {'skill', 'aliases'}:
            raise ValueError('invalid taxonomy row')
        skill = normalized(row['skill'])
        aliases = row['aliases']
        if skill in canonical or not isinstance(aliases, list) or len(aliases) > 100:
            raise ValueError('duplicate skill or invalid aliases')
        canonical.add(skill)
        for label in [row['skill'], *aliases]:
            key = normalized(label)
            if key in index and index[key] != skill:
                raise ValueError('ambiguous alias')
            index[key] = skill
    matched, unknown = Counter(), Counter()
    for label in labels:
        key = normalized(label)
        if key in index:
            matched[index[key]] += 1
        else:
            unknown[key] += 1
    count = sum(matched.values())
    return {'labels_total': len(labels), 'matched': count,
            'coverage': count / len(labels) if labels else None,
            'matched_counts': dict(sorted(matched.items())),
            'unknown_counts': dict(sorted(unknown.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    try:
        if not args.input.is_file():
            raise ValueError('regular file required')
        with args.input.open('rb') as handle:
            data = handle.read(4_000_001)
        if len(data) > 4_000_000:
            raise ValueError('input too large')
        print(json.dumps(audit(json.loads(data)), indent=2, allow_nan=False))
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, f'Invalid input: {type(exc).__name__}\n')


if __name__ == '__main__':
    main()
