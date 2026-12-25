# 柳秉含 · 个人服务门户

纯静态个人服务门户，绑定域名 `website.one-person-testing.top`，由 GitHub Pages 托管。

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
├── index.html                 # 首页
├── faq.html                   # 常见问题（12 条结构化问答）
├── contact.html               # 联系我们（含 mailto 咨询表单）
├── services/                  # 5 个独立服务落地页
├── assets/style.css           # 深蓝 + 金色品牌样式
├── assets/main.js             # 导航折叠与咨询表单
├── favicon.svg
├── CNAME                      # GitHub Pages 自定义域名绑定
├── .nojekyll                  # 禁用 Jekyll 处理
├── robots.txt                 # 搜索引擎与 AI 爬虫抓取规则
├── sitemap.xml                # 全站 URL 地图
├── llms.txt                   # GEO：面向 LLM 的精简事实摘要
└── llms-full.txt              # GEO：全量事实与问答文档
```

## SEO / GEO 落地清单

- 每页独立 title / description / keywords / canonical / Open Graph / Twitter Card
- 每页 JSON-LD：`Person`、`WebSite`、`Service`、`FAQPage`、`BreadcrumbList`
- `robots.txt` 显式允许 Googlebot / Bingbot / Baiduspider 及 GPTBot / ClaudeBot / PerplexityBot / Google-Extended 等 AI 爬虫
- `sitemap.xml` 覆盖全部 8 个可索引页面
- `llms.txt` + `llms-full.txt` 提供可直接引用的结构化事实、交付清单与问答对
- 全站实体一致性：姓名、电话、邮箱、域名、资质在所有页面与结构化数据中一致
- 语义化 HTML、唯一 H1、面包屑导航、跳过导航链接、键盘可达与响应式适配

## 本地预览与验收

```bash
cd one-person-testing-website
python3 -m http.server 8000
# 打开 http://localhost:8000

# 静态验收：JSON-LD、内链、实体一致性、sitemap、SEO 基础项（291 项）
python3 tests/verify_site.py
```

## 部署与域名绑定

仓库开启 GitHub Pages（Source: Deploy from a branch → main / root）后，`CNAME` 文件会自动绑定 `website.one-person-testing.top`。

在域名 DNS 服务商（本域名 NS 为 Cloudflare）添加解析记录：

| 类型 | 主机记录 | 记录值 | 说明 |
| --- | --- | --- | --- |
| CNAME | `website` | `bingfeng288.github.io` | 子域名绑定 GitHub Pages |

解析生效后 GitHub Pages 会自动签发 HTTPS 证书；如需根域名 `one-person-testing.top` 一并指向，需另配 A 记录或跳转，并注意 GitHub Pages 对根域名的 A 记录要求。

## 维护

纯静态站点，可直接编辑 HTML；修改后 `git add . && git commit -m "..." && git push` 即自动发布。若页面内容有实质更新，同步更新 `sitemap.xml` 的 `lastmod` 及 `llms.txt` / `llms-full.txt` 中的事实。

---

License: MIT · 柳秉含（Mars）
