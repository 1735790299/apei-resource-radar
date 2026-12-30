#!/usr/bin/env python3
"""从在线发布的页面中剥离平台注入内容，还原可复用的页面模板。"""
import argparse, re
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('dst')
    a = ap.parse_args()
    h = Path(a.src).read_text(encoding='utf-8')
    i = h.find('<meta charset="utf-8"')
    if i < 0:
        raise SystemExit('clean <meta charset> mark not found')
    h = h[i:]
    h = re.sub(r' data-inspector-id="[^"]*"', '', h)
    h = '<!doctype html>\n<html lang="zh-CN">\n<head>\n' + h
    checks = ['<script id="snapshot-data" type="application/json">', 'id="status-text"', 'applyAuto', "'data' + '.json'"]
    missing = [c for c in checks if c not in h]
    if missing:
        raise SystemExit(f'template check failed, missing: {missing}')
    if '<style>' not in h or '</html>' not in h:
        raise SystemExit('template appears truncated')
    Path(a.dst).write_text(h, encoding='utf-8')
    print(f'prepared template: {len(h)} chars')

if __name__ == '__main__':
    main()
