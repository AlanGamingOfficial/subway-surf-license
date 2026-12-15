#!/usr/bin/env python3
"""Batch buat/aktifkan device lisensi Subway Surfers (mode per-device).

Contoh:
  python3 bulk_devices.py --ids ids.txt --expires 2027-12-31T23:59:00Z --active 1
  python3 bulk_devices.py --id 486b4705487db9b6 --owner "User" --key SUBWAY-NEZLAN-XXXX-XXXX --expires 2027-12-31T23:59:00Z
  python3 bulk_devices.py --ids ids.txt --push   # commit+push ke repo lokal

Format ids.txt: satu Device ID (16 hex) per baris. Baris kosong/# diabaikan.
"""
import argparse, json, os, re, subprocess, sys
from datetime import datetime, timezone

HEX16 = re.compile(r'^[0-9a-f]{16}$')

def norm_id(s):
    return (s or '').strip().lower()

def dev_path(root, dev_id):
    return os.path.join(root, 'devices', dev_id[:2], f'{dev_id}.json')

def make_obj(dev_id, owner, key, expires, active, note):
    return {
        'id': dev_id,
        'owner': owner or 'Device',
        'active': bool(active),
        'key': (key or '').strip().upper(),
        'expires': expires or '',
        'note': note or ('Aktif via bulk' if active else 'Nonaktif via bulk'),
        'app': 'Subway Surfers - Nezlan Store',
        'updated': datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'),
    }

def write_one(root, obj):
    path = dev_path(root, obj['id'])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')
    return path

def load_ids(args):
    ids = []
    if args.id:
        ids.extend(args.id)
    if args.ids:
        with open(args.ids, 'r', encoding='utf-8') as f:
            for line in f:
                line=line.strip()
                if not line or line.startswith('#'): continue
                ids.append(line)
    out = []
    seen = set()
    for raw in ids:
        i = norm_id(raw)
        if not HEX16.match(i):
            print(f'SKIP invalid id: {raw}', file=sys.stderr)
            continue
        if i in seen: continue
        seen.add(i); out.append(i)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root', default='.', help='Root repo clone (default: .)')
    ap.add_argument('--id', action='append', help='Device ID (bisa diulang)')
    ap.add_argument('--ids', help='File daftar Device ID (1 per baris)')
    ap.add_argument('--owner', default='Device')
    ap.add_argument('--key', default='', help='Kosongkan untuk tanpa key')
    ap.add_argument('--expires', default='', help='ISO UTC, contoh 2027-12-31T23:59:00Z; kosong=tanpa batas')
    ap.add_argument('--active', type=int, default=1)
    ap.add_argument('--note', default='')
    ap.add_argument('--push', action='store_true', help='git add/commit/push')
    ap.add_argument('--limit', type=int, default=0, help='Batas jumlah (0=semua)')
    args = ap.parse_args()

    ids = load_ids(args)
    if args.limit and len(ids) > args.limit:
        ids = ids[:args.limit]
    if not ids:
        print('Tidak ada Device ID valid.', file=sys.stderr); sys.exit(2)

    root = os.path.abspath(args.repo_root)
    written = []
    for dev_id in ids:
        obj = make_obj(dev_id, args.owner, args.key, args.expires, args.active, args.note)
        written.append(write_one(root, obj))
    print(f'WROTE {len(written)} device file(s)')

    if args.push:
        subprocess.check_call(['git','add','devices'], cwd=root)
        msg = f'Bulk update {len(written)} device(s)'
        subprocess.run(['git','commit','-m',msg], cwd=root)
        subprocess.check_call(['git','push'], cwd=root)
        print('PUSHED')

if __name__ == '__main__':
    main()
