import re
from collections import defaultdict

def build_catalase_pairs(experiments, verbose=True):
    groups = defaultdict(lambda: {'cat': None, 'noncat': None})

    for i, exp in enumerate(experiments):
        title = exp.title.lower()
        title = re.sub(r'[-_]+', '_', title)
        title = title.replace(' averaged', '').strip()
        title = re.sub(r'_\d+$', '', title)

        is_cat = '_cat_' in title or title.endswith('_cat')
        base = re.sub(r'_cat(?=_|$)', '', title)

        if is_cat:
            groups[base]['cat'] = i
        else:
            groups[base]['noncat'] = i

    pairs, unmatched = [], []
    for key, entry in groups.items():
        if entry['cat'] is not None and entry['noncat'] is not None:
            pairs.append([entry['noncat'], entry['cat']])
        else:
            unmatched.append((key, entry))

    if verbose:
        print("\n✅ Proposed CAT/non-CAT pairs:\n")
        for a, b in pairs:
            print(f"  {a:2d} ({experiments[a].title})  ↔  {b:2d} ({experiments[b].title})")
        if unmatched:
            print("\n⚠️ Unmatched constructs:\n")
            for key, entry in unmatched:
                if entry['cat'] is not None:
                    print(f"  CAT only:     {entry['cat']:2d}")
                if entry['noncat'] is not None:
                    print(f"  non-CAT only: {entry['noncat']:2d}")

    return pairs
