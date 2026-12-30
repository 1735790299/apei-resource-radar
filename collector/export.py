#!/usr/bin/env python3
"""把 freebie-radar 的 SQLite 数据导出为页面构建用的 JSON。"""
import argparse, json, sqlite3
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    db = Path(args.db)
    if not db.exists():
        raise SystemExit(f'database not found: {db}')
    con = sqlite3.connect(str(db))
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT id, source_id, title, summary, url, category, kind, score, "
        "expires_at, published_at, first_seen_at, tags FROM items "
        "WHERE status = 'active' AND deleted_at IS NULL"
    ).fetchall()
    items = []
    for r in rows:
        try:
            tags = json.loads(r['tags'] or '[]')
        except Exception:
            tags = []
        items.append({
            'id': r['id'], 'source_id': r['source_id'], 'title': r['title'] or '',
            'summary': r['summary'] or '', 'url': r['url'] or '',
            'category': r['category'], 'kind': r['kind'] or '', 'score': r['score'] or 0,
            'expires_at': r['expires_at'], 'published_at': r['published_at'],
            'first_seen_at': r['first_seen_at'], 'tags': tags,
        })
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'items': items}, ensure_ascii=False), encoding='utf-8')
    print(f'exported {len(items)} active items -> {out}')

if __name__ == '__main__':
    main()
