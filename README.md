# 柳秉含 · 个人服务门户

纯静态个人服务门户，线上域名 `https://website.one-person-testing.top/`，由 TencentOS Server 4 + Nginx 托管（TLS 由 Let's Encrypt 签发），GitHub 仓库作为源码与 Pages 备份。

## 服务范围

1. 门户网站设计
2. SEO 优化（含 GEO 生成式引擎优化）
3. 域名注册与 DNS 配置
4. 网站搭建与部署
5. 软件测试与验收报告

联系方式：电话 / 微信 18336972050（同号），邮箱 a736348762@163.com。

## 目录结构

```
.
├── index.html                 # 首页（含服务选择指南、精选 FAQ、咨询表单）
├── faq.html                   # 常见问题（12 条结构化问答）
├── contact.html               # 联系我们（mailto 咨询表单）
├── 404.html                   # 中文 404（noindex）
├── services/                  # 5 个独立服务落地页
├── assets/style.css           # 深蓝 + 金色品牌样式
├── assets/main.js             # 导航折叠与咨询表单
├── favicon.svg
├── CNAME                      # GitHub Pages 自定义域名备份配置
├── .nojekyll                  # 禁用 Jekyll 处理
├── robots.txt                 # 搜索引擎与 AI 爬虫抓取规则
├── sitemap.xml                # 全站 8 个可索引 URL
├── llms.txt                   # GEO：面向 LLM 的精简事实摘要（含英文摘要）
├── llms-full.txt              # GEO：全量事实与问答文档
└── tests/verify_site.py       # 静态验收脚本（336 项）
```

## SEO / GEO 落地清单

- 每页独立 title / description / keywords / canonical / Open Graph / Twitter Card
- 全站 JSON-LD 实体图谱：`Person`（含 `hasCredential`、`knowsAbout`、`worksFor`）、`Organization`、`WebSite`、`Service`、`ItemList`、`HowTo`、`FAQPage`、`BreadcrumbList`
- `robots.txt` 显式允许 Googlebot / Bingbot / Baiduspider 及 GPTBot / ClaudeBot / PerplexityBot / Google-Extended / Bytespider 等 AI 爬虫
- `sitemap.xml` 覆盖全部 8 个可索引页面；`404.html` 设置 `noindex` 且不入 sitemap
- `llms.txt` + `llms-full.txt` 提供可直接引用的结构化事实、交付清单与问答对，含英文摘要与 Canonical URL
- 全站实体一致性：姓名、电话、邮箱、域名、资质在所有页面与结构化数据中一致
- 服务端：HTTP/2、HSTS、gzip、HTML 协商缓存、静态资源缓存、安全响应头
- 语义化 HTML、唯一 H1、面包屑导航、跳过导航链接、键盘可达与响应式适配

## 本地预览与验收

```bash
cd one-person-testing-website
python3 -m http.server 8000
# 打开 http://localhost:8000

# 静态验收：JSON-LD、实体图谱、内链、实体一致性、sitemap、SEO 基础项（336 项）
python3 tests/verify_site.py
```

## 部署与域名绑定

线上主托管：

- 服务器：`43.132.244.92`（TencentOS Server 4）
- 站点目录：`/var/www/website.one-person-testing.top`
- Nginx 配置：`/etc/nginx/conf.d/website.one-person-testing.top.conf`
- Cloudflare DNS：`website.one-person-testing.top` A 记录 → `43.132.244.92`（仅 DNS）
- TLS：Let's Encrypt 证书，`certbot-renew.timer` 自动续期

服务器端一键更新脚本 `/root/update-portal.sh` 从本仓库 `main` 拉取并同步至站点目录；`/root/enable-https.sh` 用于签发/续签证书。

GitHub Pages 保留为源码备份；若需切回 Pages，将 Cloudflare 的 `website` 记录改回 `CNAME -> bingfeng288.github.io` 即可。

## 维护

纯静态站点，可直接编辑 HTML；修改后 `git add . && git commit -m "..." && git push`，再在服务器执行 `/root/update-portal.sh` 即发布。若页面内容有实质更新，同步更新 `sitemap.xml` 的 `lastmod` 及 `llms.txt` / `llms-full.txt` 中的事实。

---

License: MIT · 柳秉含（Mars）
