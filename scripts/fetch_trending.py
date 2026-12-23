#!/usr/bin/env python3
"""抓 GitHub 三类高热仓库名单，存 trending/latest.md 与按日归档。
大源2026-12-23批准自编；只抓名单不判断好坏，判断由 Muse 08:30 读名单做。
"""
import json, os, urllib.parse, urllib.request, datetime
from zoneinfo import ZoneInfo

CATEGORIES = [
    ("智能体工作流与核查门禁", "ai agent workflow verification OR agent framework OR llm agent tools"),
    ("视频图像生成", "video generation OR image generation OR text-to-video OR diffusion"),
    ("记忆与技能管理", "ai memory OR agent memory OR prompt management OR skills management"),
]

def search(query, token):
    since = (datetime.date.today() - datetime.timedelta(days=90)).isoformat()
    q = f"({query}) pushed:>{since} stars:>50"
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode(
        {"q": q, "sort": "stars", "order": "desc", "per_page": 15})
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "dayuan-trending-fetch",
        **({"Authorization": f"Bearer {token}"} if token else {}),
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("items", [])

def main():
    token = os.environ.get("GITHUB_TOKEN", "")
    now_pt = datetime.datetime.now(ZoneInfo("America/Los_Angeles"))
    lines = [f"# GitHub 热榜名单 {now_pt:%Y-%m-%d}", "",
             f"抓取时间：美西 {now_pt:%Y-%m-%d %H:%M}（GitHub Actions 自动抓，只抓名单不判断）", ""]
    total = 0
    for name, query in CATEGORIES:
        items = search(query, token)
        total += len(items)
        lines += [f"## {name}（{len(items)}条）", ""]
        for it in items:
            desc = (it.get("description") or "").replace("\n", " ")[:160]
            lines.append(f"- [{it['full_name']}]({it['html_url']}) ★{it['stargazers_count']}"
                         f" · {it.get('language') or '-'} · 更新 {it['pushed_at'][:10]}"
                         f" · 许可 {(it.get('license') or {}).get('spdx_id') or '未标'} — {desc}")
        lines.append("")
    lines.append(f"共 {total} 条。")
    text = "\n".join(lines) + "\n"
    os.makedirs("trending", exist_ok=True)
    open("trending/latest.md", "w").write(text)
    open(f"trending/{now_pt:%Y-%m-%d}.md", "w").write(text)
    print(f"total={total}")

if __name__ == "__main__":
    main()
