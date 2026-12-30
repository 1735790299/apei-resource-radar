#!/usr/bin/env python3
import argparse, json, re, html
from datetime import datetime, timezone, timedelta
from pathlib import Path
from collections import Counter

ap = argparse.ArgumentParser()
ap.add_argument('--items', default='data/items.json')
ap.add_argument('--template', default='collector/template.html')
ap.add_argument('--out-dir', default='dist')
ARGS = ap.parse_args()

items = json.load(open(ARGS.items, encoding='utf-8'))['items']
NOW = datetime.now(timezone.utc)

SRC = {
    'gamerpower': ('GamerPower', 'gamerpower.com'),
    'gamerpower-loot': ('GamerPower Loot', 'gamerpower.com'),
    'steam-free': ('Steam 限免', 'store.steampowered.com'),
    'rss-freesteamkeys': ('FreeSteamKeys', 'freesteamkeys.com'),
    'rss-tickcoupon': ('TickCoupon', 'tickcoupon.com'),
    'rss-ghxi': ('果核剥壳', 'ghxi.com'),
    'openrouter-free': ('OpenRouter', 'openrouter.ai'),
    'rss-qbitai': ('量子位', 'qbitai.com'),
    'rss-ifanr': ('爱范儿', 'ifanr.com'),
    'rss-sspai': ('少数派', 'sspai.com'),
    'rss-ithome': ('IT之家', 'ithome.com'),
    'rss-9to5toys': ('9to5Toys', '9to5toys.com'),
}

def clean_text(s: str) -> str:
    s = s or ''
    s = re.sub(r'<[^>]*>?', ' ', s)
    s = html.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    for mark in ('#欢迎关注', '查看全文', '下载少数派客户端', 'Matrix首页推荐', '立即前往', 'IT 之家提醒'):
        if mark in s:
            s = s.split(mark)[0].strip()
    s = re.sub(r'^(IT之家|少数派|爱范儿|量子位)[^，。]{0,18}[，,]\s*', '', s)
    s = re.sub(r'^(>|·)\s*', '', s).strip()
    if len(s) > 168:
        s = s[:166].rstrip('，。；、 ') + '…'
    return s

def pick_ui(it):
    sid, kind, cat, title = it['source_id'], it['kind'], it['category'], it['title']
    if sid in ('gamerpower', 'gamerpower-loot', 'steam-free', 'rss-freesteamkeys'):
        return 'game'
    if sid == 'rss-tickcoupon':
        return 'software'
    if sid == 'rss-ghxi':
        return 'software'
    if sid == 'openrouter-free':
        return 'ai'
    if sid == 'rss-qbitai':
        return 'ai' if cat in ('ai', 'opensource') else 'news'
    if sid == 'rss-ifanr':
        return 'ai' if cat == 'ai' else 'news'
    if sid == 'rss-sspai':
        return 'software' if title.startswith('App+1') else 'news'
    if sid == 'rss-ithome':
        return 'game' if kind == 'freebie' else 'news'
    if sid == 'rss-9to5toys':
        return 'deal'
    if sid == 'rss-freebieshark':
        return None
    return 'news'

def include(it):
    sid, kind, cat, title, score = it['source_id'], it['kind'], it['category'], it['title'], it['score']
    if sid in ('gamerpower', 'gamerpower-loot', 'steam-free', 'rss-freesteamkeys', 'rss-tickcoupon', 'rss-ghxi', 'openrouter-free'):
        return True
    if sid == 'rss-qbitai':
        return True
    if sid == 'rss-ifanr':
        return cat == 'ai' and score >= 38 and '早报' not in title
    if sid == 'rss-sspai':
        return title.startswith('App+1') or title.startswith('派评')
    if sid == 'rss-ithome':
        if kind == 'freebie':
            return True
        return any(k in title for k in ('4187 亿 GB', '国行Switch', 'nova 17', '手机、家电、燃油车退出统一国补'))
    if sid == 'rss-9to5toys':
        return kind == 'deal' and score >= 39 and not any(k in title for k in ('lawn', 'chainsaw', 'snow blower', 'firewood', 'Aerocart', 'alternator', 'EGO', 'Greenworks', 'Worx'))
    return False

seen = set()
out = []
for it in sorted(items, key=lambda x: (-x['score'], x.get('published_at') or '')):
    if not include(it):
        continue
    if 'Another Crab\'s Treasure (Epic Games)' in it['title']:
        continue
    ui = pick_ui(it)
    if not ui:
        continue
    key = (ui, re.sub(r'[\s\W_]+', '', it['title'].lower())[:24])
    if key in seen:
        continue
    seen.add(key)
    src_name, src_domain = SRC.get(it['source_id'], (it['source_id'], ''))
    summary = clean_text(it.get('summary') or '')
    if not summary:
        continue
    if summary.strip('。. ') == clean_text(it['title']).strip('。. '):
        continue
    exp = it.get('expires_at')
    pub = it.get('published_at') or it.get('first_seen_at')
    if exp:
        try:
            if datetime.fromisoformat(exp.replace('Z', '+00:00')) <= NOW:
                continue
        except Exception:
            pass
    else:
        try:
            age = (NOW - datetime.fromisoformat(pub.replace('Z', '+00:00'))).total_seconds()
        except Exception:
            age = 0
        if it['source_id'] == 'rss-freesteamkeys' and age > 7 * 86400:
            continue
        if it['source_id'] in ('gamerpower', 'gamerpower-loot', 'rss-tickcoupon') and age > 14 * 86400:
            continue
    out.append({
        'id': it['id'],
        't': it['title'],
        's': summary,
        'u': it['url'],
        'src': src_name,
        'uid': it['source_id'],
        'cat': ui,
        'score': it['score'],
        'pub': it.get('published_at') or it.get('first_seen_at'),
        'exp': it.get('expires_at'),
        'kind': it['kind'],
        'tags': [x for x in (it.get('tags') or []) if isinstance(x, str)][:4],
    })

# keep a clean visual order for spotlight while main grid sorts by score anyway
out.sort(key=lambda x: (-x['score'], x.get('pub') or ''))

meta = {
    'generatedAt': NOW.isoformat(),
    'snapshotLabel': NOW.astimezone(timezone(timedelta(hours=8))).strftime('%Y-%m-%d %H:%M'),
    'count': len(out),
    'sources': len({x['src'] for x in out}),
}
payload = {'meta': meta, 'items': out}
raw = json.dumps(payload, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
if len(out) < 10:
    raise SystemExit(f'refuse to build: only {len(out)} items')
template = Path(ARGS.template).read_text(encoding='utf-8')
m = re.search(r'(<script id="snapshot-data" type="application/json">).*?(</script>)', template, re.S)
if m:
    html_out = template[:m.start()] + m.group(1) + raw + m.group(2) + template[m.end():]
elif '__PAYLOAD__' in template:
    html_out = template.replace('__PAYLOAD__', raw)
else:
    raise SystemExit('snapshot-data block not found in template')
out_dir = Path(ARGS.out_dir)
out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / 'data.json').write_text(raw, encoding='utf-8')
(out_dir / 'index.html').write_text(html_out, encoding='utf-8')
(out_dir / '.nojekyll').write_text('', encoding='utf-8')
print('built', out_dir / 'index.html', len(html_out), 'bytes; data.json', len(raw), 'bytes')
print('items', len(out), 'sources', meta['sources'])
print(Counter(x['cat'] for x in out))
for c in ('game', 'software', 'ai', 'deal', 'news'):
    top = [x for x in out if x['cat'] == c][:3]
    print(c, [(x['score'], x['t'][:28]) for x in top])
