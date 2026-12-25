#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""百度搜索资源平台辅助工具：自检、站点验证部署、普通收录 API 推送。

用法：
  python3 tools/baidu_seo.py check
  python3 tools/baidu_seo.py verify-file baidu_verify_code-XXXX.html "<文件内容>"
  python3 tools/baidu_seo.py verify-meta code-XXXX
  python3 tools/baidu_seo.py push <token> [--days 7 | --all] [--fastcrawl]

安全约定：token 仅通过命令行传入，不写入任何文件、日志或仓库。
"""
import argparse
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = "https://website.one-person-testing.top"
API = "http://data.zz.baidu.com/urls"
VERIFY_CFG = ROOT / "baidu-verify.json"
INDEX = ROOT / "index.html"


def load_verify_codes():
    if not VERIFY_CFG.exists():
        return []
    data = json.loads(VERIFY_CFG.read_text(encoding="utf-8"))
    raw = data.get("metas", data.get("meta", []))
    if isinstance(raw, str):
        raw = [raw]
    return [c for c in raw if isinstance(c, str) and re.fullmatch(r"[A-Za-z0-9_-]+", c)]

ERRORS = {
    "site error": "站点未在百度搜索资源平台验证，先完成站点验证",
    "empty content": "提交的 URL 列表为空",
    "over quota": "超过每日推送配额，次日再试",
    "token is not valid": "token 错误，请在百度搜索资源平台重新获取",
    "not found": "接口地址错误",
    "internal error": "百度服务端临时异常，可稍后重试",
}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.metas = {}
        self.title = ""
        self.ld = []
        self._cap = None
        self._buf = []
        self._in_ld = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("name") or a.get("property")):
            self.metas[a.get("name") or a.get("property")] = a.get("content", "")
        elif tag == "title":
            self._cap = "title"
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_ld = True
            self._buf = []

    def handle_endtag(self, tag):
        if tag == "title" and self._cap == "title":
            self.title = "".join(self._buf).strip()
            self._cap = None
        if tag == "script" and self._in_ld:
            self._in_ld = False
            self.ld.append("".join(self._buf))

    def handle_data(self, data):
        if self._cap == "title":
            self._buf.append(data)
        if self._in_ld:
            self._buf.append(data)


def check():
    failures = []
    pages = sorted(ROOT.rglob("*.html"))
    for f in pages:
        rel = f.relative_to(ROOT).as_posix()
        p = PageParser()
        p.feed(f.read_text(encoding="utf-8"))
        desc = p.metas.get("description", "")
        kw = p.metas.get("keywords", "")
        if not (5 <= len(p.title) <= 35):
            failures.append(f"[{rel}] title 长度 {len(p.title)} 超出百度建议 5-35 字")
        if not (40 <= len(desc) <= 120):
            failures.append(f"[{rel}] description 长度 {len(desc)} 超出百度建议 40-120 字")
        if rel != "404.html" and not kw:
            failures.append(f"[{rel}] 缺少 keywords")
        if "viewport" not in f.read_text(encoding="utf-8"):
            failures.append(f"[{rel}] 缺少 viewport（百度移动优先）")

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if "User-agent: Baiduspider\nAllow: /" not in robots:
        failures.append("robots.txt 未显式 Allow Baiduspider")

    tree = ET.parse(ROOT / "sitemap.xml")
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = tree.findall("s:url", ns)
    if len(urls) < 8:
        failures.append(f"sitemap URL 数量偏少: {len(urls)}")
    for u in urls:
        loc = u.findtext("s:loc", "", ns)
        lastmod = u.findtext("s:lastmod", "", ns)
        if not loc.startswith(DOMAIN + "/"):
            failures.append(f"sitemap URL 不在目标域名: {loc}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", lastmod):
            failures.append(f"sitemap 缺少规范 lastmod: {loc}")

    types = set()
    for f in pages:
        p = PageParser()
        p.feed(f.read_text(encoding="utf-8"))
        for raw in p.ld:
            try:
                types.add(json.loads(raw).get("@type"))
            except Exception:
                failures.append(f"[{f.relative_to(ROOT).as_posix()}] JSON-LD 解析失败")
    for t in ("Person", "Organization", "WebSite", "Service", "FAQPage", "BreadcrumbList", "ItemList", "HowTo"):
        if t not in types:
            failures.append(f"全站 JSON-LD 缺少 {t}")

    verify_file = any(re.match(r"baidu[._]verify", f.name, re.I) for f in ROOT.glob("*.html"))
    verify_meta = bool(load_verify_codes())
    print(f"百度站点验证：{'已配置' if (verify_file or verify_meta) else '未配置（需在百度搜索资源平台获取验证码）'}")
    print(f"页面数：{len(pages)}  sitemap URL 数：{len(urls)}  结构化数据类型：{', '.join(sorted(t for t in types if t))}")
    if failures:
        print(f"百度 SEO 自检 FAIL：{len(failures)} 项")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("百度 SEO 自检 PASS：全部检查项通过")


def verify_file(filename, content):
    if not re.fullmatch(r"baidu[._]verify[A-Za-z0-9._-]*\.html", filename):
        raise SystemExit("验证文件名不合法，应为百度平台提供的 baidu_verify_*.html 或 baidu.verify_code-*.html")
    target = ROOT / filename
    target.write_text(content, encoding="utf-8")
    target.chmod(0o644)
    print(f"已写入 {target}（权限 644）；请访问 {DOMAIN}/{filename} 确认返回 200，再在百度平台点完成验证")


def verify_meta(code):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", code):
        raise SystemExit("验证 code 不合法")
    codes = load_verify_codes()
    if code not in codes:
        codes.append(code)
    VERIFY_CFG.write_text(json.dumps({"metas": codes}, ensure_ascii=False) + "\n", encoding="utf-8")
    tags = "\n".join(f'<meta name="baidu-site-verification" content="{c}" />' for c in codes)
    html = INDEX.read_text(encoding="utf-8")
    html = re.sub(r'<meta name="baidu-site-verification" content="[^"]*"\s*/?>\n?', "", html)
    html = html.replace('<meta name="author"', tags + '\n<meta name="author"', 1)
    INDEX.write_text(html, encoding="utf-8")
    print(f"已在 {INDEX} 的 <head> 注入共 {len(codes)} 个验证标签：{', '.join(codes)}")
    print(f"配置已写入 {VERIFY_CFG}；下次重跑构建脚本会自动保留全部标签")


def push(token, days=7, all_urls=False, fastcrawl=False):
    if not re.fullmatch(r"[A-Za-z0-9]{8,64}", token):
        raise SystemExit("token 格式不合法（应为百度平台提供的 16 位英文数字串）")
    tree = ET.parse(ROOT / "sitemap.xml")
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    cutoff = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    urls = []
    for u in tree.findall("s:url", ns):
        loc = u.findtext("s:loc", "", ns)
        lastmod = u.findtext("s:lastmod", "", ns)
        if all_urls or (not lastmod or lastmod >= cutoff):
            urls.append(loc)
    body = "\n".join(urls)
    if not body.strip():
        print(f"近 {days} 天无 lastmod 变更的 URL，未推送（如需全量推送加 --all）")
        return
    qs = urllib.parse.urlencode({"site": DOMAIN, "token": token})
    url = f"{API}?{qs}" + ("&type=fastcrawl" if fastcrawl else "")
    req = urllib.request.Request(url, data=body.encode("utf-8"),
                                 headers={"Content-Type": "text/plain"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8")
            print(f"HTTP {resp.status} | 提交 {len(urls)} 个 URL")
            print(raw)
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        print(f"HTTP {e.code} | {raw}")
        for k, v in ERRORS.items():
            if k in raw:
                print(f"原因：{v}")
                break
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    p1 = sub.add_parser("verify-file")
    p1.add_argument("filename")
    p1.add_argument("content")
    p2 = sub.add_parser("verify-meta")
    p2.add_argument("code")
    p3 = sub.add_parser("push")
    p3.add_argument("token")
    p3.add_argument("--days", type=int, default=7)
    p3.add_argument("--all", action="store_true")
    p3.add_argument("--fastcrawl", action="store_true")
    a = ap.parse_args()
    if a.cmd == "check":
        check()
    elif a.cmd == "verify-file":
        verify_file(a.filename, a.content)
    elif a.cmd == "verify-meta":
        verify_meta(a.code)
    elif a.cmd == "push":
        push(a.token, a.days, a.all, a.fastcrawl)


if __name__ == "__main__":
    main()
