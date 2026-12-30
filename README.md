# 阿页资源雷达 · 动态版

一个会自动更新的「资源雷达」页面：每 30 分钟由 GitHub Actions 抓取一次公开福利源，筛选去重后重新生成页面并发布到 GitHub Pages。页面打开期间每 3 分钟检查一次 `data.json`，有更新会自动换掉列表。

## 数据来源

- 采集底座：[ZiChuanLan/freebie-radar](https://github.com/ZiChuanLan/freebie-radar)（MIT License，提交 `56f753bb696828dc9eb054a04bde1127b8bf8586`）
- 采样的公开源：GamerPower / GamerPower Loot / Steam 限免 / OpenRouter / 果核剥壳 / 量子位 / 爱范儿 / 少数派 / IT之家 / FreebieShark / FreeSteamKeys / TickCoupon / 9to5Toys
- 页面只聚合公开标题、摘要和原文链接，不存储、不代理任何文件

## 目录

- `collector/prepare_template.py`：从公开在线页剥离平台注入代码，还原页面模板
- `collector/export.py`：把采集数据库导出成 JSON
- `collector/build.py`：按规则筛选、清洗并生成 `dist/index.html` 与 `dist/data.json`
- `.github/workflows/update-pages.yml`：每 30 分钟采集 + 构建 + 发布 Pages

## 运行状态

- 定时：每天全天每小时的 17 分、47 分自动采集并部署
- 页面：读取同目录 `data.json`，每 3 分钟检查一次更新

## 本地重跑

工作流会从在线页还原模板、采集并导出 `data/items.json`，然后用下面的命令构建：

```bash
python3 collector/prepare_template.py base.html collector/template.html
python3 collector/build.py --items data/items.json --template collector/template.html --out-dir dist
python3 -m http.server 8899 -d dist
# 打开 http://127.0.0.1:8899/index.html?auto=1
```
