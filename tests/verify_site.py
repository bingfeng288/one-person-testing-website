#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""站点静态验收脚本：JSON-LD、内链、实体一致性、sitemap、SEO 基础项。
用法：python3 tests/verify_site.py [站点目录]
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
DOMAIN = "https://website.one-person-testing.top"
PHONE = "18336972050"
EMAIL = "a736348762@163.com"
failures = []
checks = []


def check(name, ok, detail=""):
    checks.append((name, ok, detail))
    if not ok:
        failures.append(f"{name}: {detail}")


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.titles = []
        self.h1s = []
        self.ld_jsons = []
        self.in_ld = False
        self.ld_buf = []
        self.hrefs = []
        self.metas = {}
        self.links = []
        self._capture = None
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("title", "h1") and self._capture is None:
            self._capture = tag
            self._buf = []
        elif tag == "meta" and "name" in a:
            self.metas[a["name"]] = a.get("content", "")
        elif tag == "meta" and "property" in a:
            self.metas[a["property"]] = a.get("content", "")
        elif tag == "link" and "rel" in a:
            self.links.append(a)
        elif tag == "script" and a.get("type") == "application/ld+json":
            self.in_ld = True
            self.ld_buf = []
        elif tag == "a" and "href" in a:
            self.hrefs.append(a["href"])

    def handle_endtag(self, tag):
        if tag == "script" and self.in_ld:
            self.in_ld = False
            self.ld_jsons.append("".join(self.ld_buf))
        if self._capture == tag:
            text = "".join(self._buf).strip()
            (self.titles if tag == "title" else self.h1s).append(text)
            self._capture = None
            self._buf = []

    def handle_data(self, data):
        if self._capture is not None:
            self._buf.append(data)
        if self.in_ld:
            self.ld_buf.append(data)


html_files = sorted(ROOT.rglob("*.html"))
check("HTML 页面数量为 9", len(html_files) == 9, f"实际 {len(html_files)}")

titles = set()
for f in html_files:
    rel = f.relative_to(ROOT).as_posix()
    text = f.read_text(encoding="utf-8")
    p = PageParser()
    p.feed(text)
    check(f"[{rel}] 唯一 title", len(p.titles) == 1 and bool(p.titles[0].strip()))
    check(f"[{rel}] 唯一 H1", len(p.h1s) == 1 and bool(p.h1s[0].strip()))
    titles.add("".join(p.titles))

    # JSON-LD parse (404 is noindex by design)
    objs = []
    for raw in p.ld_jsons:
        try:
            objs.append(json.loads(raw))
        except Exception as e:
            check(f"[{rel}] JSON-LD 可解析", False, str(e))
    types = [o.get("@type") for o in objs]
    if rel != "404.html":
        check(f"[{rel}] JSON-LD 数量 >= 2", len(p.ld_jsons) >= 2, f"实际 {len(p.ld_jsons)}")
        check(f"[{rel}] 含 Person 实体", "Person" in types)
        check(f"[{rel}] 含 Organization 实体", "Organization" in types)
        if rel.startswith("services/"):
            check(f"[{rel}] 含 Service 与 FAQPage", "Service" in types and "FAQPage" in types)
        if rel == "index.html":
            check("[index.html] 含 ItemList 与 HowTo", "ItemList" in types and "HowTo" in types)
        if rel == "faq.html":
            check(f"[{rel}] 含 FAQPage 且问题数 >= 12",
                  any(o.get("@type") == "FAQPage" and len(o.get("mainEntity", [])) >= 12 for o in objs))

    # SEO meta
    check(f"[{rel}] description 存在", bool(p.metas.get("description")))
    if rel != "404.html":
        check(f"[{rel}] canonical 指向目标域名",
              any(l.get("rel") == "canonical" and l.get("href", "").startswith(DOMAIN) for l in p.links))
        check(f"[{rel}] og:title 存在", bool(p.metas.get("og:title")))
    else:
        check("[404.html] 设置 noindex", p.metas.get("robots") == "noindex, follow")

    # entity consistency
    check(f"[{rel}] 电话 {PHONE}", PHONE in text)
    check(f"[{rel}] 邮箱 {EMAIL}", EMAIL in text)
    check(f"[{rel}] 域名 website.one-person-testing.top", "website.one-person-testing.top" in text)

    # internal links
    for href in p.hrefs:
        if href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
            continue
        target = (f.parent / href.split("#")[0].split("?")[0]).resolve()
        check(f"[{rel}] 内链存在: {href}", target.exists(), str(target))

    # external links sanity
    for href in p.hrefs:
        if href.startswith("http") and "one-person-testing.top" not in href and "github.com" not in href:
            check(f"[{rel}] 外链白名单: {href}", False, "未在白名单中")

check("title 全站唯一", len(titles) == len(html_files), f"{len(titles)}/{len(html_files)}")

# CNAME
check("CNAME 绑定正确", (ROOT / "CNAME").read_text(encoding="utf-8").strip() == "website.one-person-testing.top")
check(".nojekyll 存在", (ROOT / ".nojekyll").exists())

# robots.txt
robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
for bot in ["Googlebot", "Baiduspider", "Bingbot", "GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "Bytespider"]:
    check(f"robots 允许 {bot}", f"User-agent: {bot}\nAllow: /" in robots)
check("robots 声明 sitemap", f"Sitemap: {DOMAIN}/sitemap.xml" in robots)

# sitemap.xml
tree = ET.parse(ROOT / "sitemap.xml")
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
locs = [e.text for e in tree.findall("s:url/s:loc", ns)]
expected = [DOMAIN + "/"] + [DOMAIN + "/" + f.relative_to(ROOT).as_posix()
                            for f in html_files if f.name not in ("index.html", "404.html")]
check("sitemap URL 与页面一一对应", set(locs) == set(expected), f"差异: {set(locs) ^ set(expected)}")

# llms.txt
llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
llms_full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
for token in [PHONE, EMAIL, "柳秉含", "软件评测师", "门户网站设计", "SEO", "GEO", "域名注册", "网站搭建", "软件测试"]:
    check(f"llms.txt 含 {token}", token in llms)
    check(f"llms-full.txt 含 {token}", token in llms_full)

passed = sum(1 for _, ok, _ in checks if ok)
print(f"PASS: {passed}/{len(checks)}")
if failures:
    print("FAILURES:")
    for x in failures:
        print(" -", x)
    sys.exit(1)
print("ALL CHECKS PASSED")
