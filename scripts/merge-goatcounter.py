"""One-off: prepare the old GoatCounter history (site amunozo-petanque) for import into the shared site (amunozo).

    python3 scripts/merge-goatcounter.py PETANQUE_EXPORT.zip AMUNOZO_EXPORT.zip OUT.zip

Both inputs are JSON exports (Settings -> Export/Import). Import OUT.zip into amunozo WITHOUT "Clear all existing
pageviews", and only once: a second import counts everything twice.

- Paths get the /petanque prefix and events the petanque- prefix, as src/app/analytics.ts sends them now.
- GoatCounter sets a site's start date to the first row of the imported file, which would hide older homepage
  statistics. So the file starts with a zero-count row dated at amunozo's own first visit.
"""
import json
import sys
import zipfile


def read(path):
    with zipfile.ZipFile(path) as z:
        return {n.rsplit('/', 1)[-1]: z.read(n).decode() for n in z.namelist() if not n.endswith('/')}


def rows(files, name):
    return [json.loads(line) for line in files[name].splitlines() if line.strip()]


def new_path(p):
    if p.get('event'):
        return 'petanque-' + p['path']
    return '/petanque' + p['path']


def main(old_zip, main_zip, out_zip):
    old, shared = read(old_zip), read(main_zip)
    for files, site in ((old, 'amunozo-petanque'), (shared, 'amunozo')):
        made_for = json.loads(files['info.json'])['created_for']
        if made_for.split('.')[0] != site:
            sys.exit(f'expected an export of {site}, got one of {made_for}')

    paths = rows(old, 'paths.jsonl')
    for p in paths:
        p['path'] = new_path(p)
    if len({p['path'].lower() for p in paths}) != len(paths):
        sys.exit('two old paths end up with the same new name')
    old['paths.jsonl'] = ''.join(json.dumps(p, ensure_ascii=False) + '\n' for p in paths)

    hits = rows(old, 'hit_stats.jsonl')
    shared_hits = rows(shared, 'hit_stats.jsonl')
    if hits and shared_hits and shared_hits[0]['hour'] < hits[0]['hour']:
        first = {**hits[0], 'hour': shared_hits[0]['hour'], 'count': 0}
        old['hit_stats.jsonl'] = json.dumps(first) + '\n' + old['hit_stats.jsonl']

    with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, text in old.items():
            z.writestr(name, text)

    totals = {}
    for h in hits:
        totals[h['path_id']] = totals.get(h['path_id'], 0) + h['count']
    print(f"amunozo: {sum(h['count'] for h in shared_hits)} counted so far; to add: {sum(totals.values())}")
    for p in sorted(paths, key=lambda p: -totals.get(p['id'], 0)):
        print(f"{totals.get(p['id'], 0):7}  {p['path']}")


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
