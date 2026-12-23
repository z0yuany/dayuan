#!/usr/bin/env python3
"""抓六类高热提示词库名单存 prompts/latest.md。大源2026-12-23批准自编。
只抓名单（仓库/来源链接/星数），不抄付费库；去重入库由 Muse 延后30分钟做。"""
import json, os, urllib.parse, urllib.request, datetime
from zoneinfo import ZoneInfo
CATEGORIES=[
 ("视频","video prompt OR text-to-video prompt OR ai video prompts"),
 ("生图","image prompt OR midjourney prompt OR stable diffusion prompt OR flux prompt"),
 ("写作","writing prompt OR ai writing prompts OR copywriting prompt"),
 ("办公","office prompt OR productivity prompt OR chatgpt prompts work"),
 ("编程","coding prompt OR code prompt OR developer prompt engineering"),
 ("生活","life prompt OR everyday chatgpt prompts OR awesome chatgpt prompts"),
]
def search(query,token):
    since=(datetime.date.today()-datetime.timedelta(days=180)).isoformat()
    q=f"({query}) pushed:>{since} stars:>100"
    url="https://api.github.com/search/repositories?"+urllib.parse.urlencode({"q":q,"sort":"stars","order":"desc","per_page":10})
    req=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"dayuan-prompt-fetch",**({"Authorization":f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req,timeout=30) as r: return json.load(r).get("items",[])
def main():
    token=os.environ.get("GITHUB_TOKEN","")
    now=datetime.datetime.now(ZoneInfo("America/Los_Angeles"))
    lines=[f"# 高热提示词名单 {now:%Y-%m-%d}","",f"抓取时间：美西 {now:%Y-%m-%d %H:%M}（GitHub Actions 自动抓，只抓名单）",""]
    total=0
    for name,query in CATEGORIES:
        items=search(query,token); total+=len(items)
        lines+=[f"## {name}（{len(items)}条）",""]
        for it in items:
            desc=(it.get("description") or "").replace("\n"," ")[:160]
            lines.append(f"- [{it['full_name']}]({it['html_url']}) ★{it['stargazers_count']} · 更新 {it['pushed_at'][:10]} · 许可 {(it.get('license') or {}).get('spdx_id') or '未标'} — {desc}")
        lines.append("")
    lines.append(f"共 {total} 条。")
    os.makedirs("prompts",exist_ok=True)
    text="\n".join(lines)+"\n"
    open("prompts/latest.md","w").write(text)
    open(f"prompts/{now:%Y-%m-%d}.md","w").write(text)
    print(f"total={total}")
if __name__=="__main__": main()
