# 柳秉含 · 个人服务门户

纯静态个人服务门户，正式地址 `https://website.one-person-testing.top/`，由腾讯云服务器 Nginx 托管，GitHub 仓库作为源码与备份。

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
├── 404.html                   # 中文 404（noindex）
├── services/                  # 5 个独立服务落地页
├── assets/style.css           # 深蓝 + 金色品牌样式
├── assets/main.js             # 导航折叠与咨询表单
├── favicon.svg
├── CNAME                      # GitHub Pages 备份绑定
├── .nojekyll                  # 禁用 Jekyll 处理
├── robots.txt                 # 搜索引擎与 AI 爬虫抓取规则
├── sitemap.xml                # 全站 URL 地图
├── llms.txt                   # GEO：面向 LLM 的精简事实摘要
├── llms-full.txt              # GEO：全量事实与问答文档
├── tools/baidu_seo.py         # 百度自检、站点验证部署、API 推送
└── tests/verify_site.py       # 全站静态验收（336 项）
```

## SEO / GEO 落地清单

- 每页独立 title / description / keywords / canonical / Open Graph / Twitter Card，标题核心词前置并适配百度截断长度，描述前置电话与资质事实
- 每页 JSON-LD：`Person`、`Organization`、`WebSite`、`Service`、`FAQPage`、`BreadcrumbList`、`ContactPage`；首页另有 `ItemList`、`HowTo`
- `robots.txt` 显式允许 Baiduspider / Baiduspider-render / Googlebot / Bingbot 及 GPTBot / ClaudeBot / PerplexityBot / Google-Extended 等 AI 爬虫
- `sitemap.xml` 覆盖全部 8 个可索引页面，含规范 `lastmod`
- `llms.txt` + `llms-full.txt` 提供可直接引用的结构化事实、交付清单与问答对
- 全站实体一致性：姓名、电话、邮箱、域名、资质在所有页面与结构化数据中一致
- 语义化 HTML、唯一 H1、面包屑导航、跳过导航链接、键盘可达与响应式适配
- 服务端：HTTP/2、HSTS（不加 `includeSubDomains`）、gzip、HTML 校验缓存、静态资源 7 天缓存、ETag、中文 404

## 百度搜索资源平台接入

1. 登录 `ziyuan.baidu.com` → 站点管理 → 添加网站，HTTPS 站点必须填写完整协议：`https://website.one-person-testing.top`；站点领域建议选「信息技术」+「其它」（30 天内仅可修改一次）。
2. 验证方式二选一，把平台给的内容发我即可自动部署并复验：
   - 文件验证：`python3 tools/baidu_seo.py verify-file baidu_verify_code-XXXX.html '<文件内容>'`
   - HTML 标签验证：`python3 tools/baidu_seo.py verify-meta code-XXXX`（写入 `baidu-verify.json` 并注入首页 `<head>`，重跑构建脚本会自动保留）
3. 验证通过后：普通收录 → API 提交获取 token，在服务器执行：

```bash
echo '<百度token>' > /root/.baidu_token && chmod 600 /root/.baidu_token
/root/baidu-push.sh            # 推送近 7 天 lastmod 变更的 URL
/root/baidu-push.sh --all      # 首次全量推送（仅执行一次，避免重复消耗配额）
```

也可在百度平台提交 `https://website.one-person-testing.top/sitemap.xml`（无 ICP 备案站点每日 sitemap 文件提交上限为 1 个，优先用 API 推送）。同时在「移动适配」声明响应式站点，用「抓取诊断」复查首页与 sitemap。

自检命令：

```bash
python3 tools/baidu_seo.py check
python3 tests/verify_site.py
```

## 本地预览

```bash
cd one-person-testing-website
python3 -m http.server 8000
# 打开 http://localhost:8000
```

## 部署与域名绑定

当前解析（Cloudflare，灰云仅 DNS）：

| 类型 | 主机记录 | 记录值 | 说明 |
| --- | --- | --- | --- |
| A | `website` | `43.132.244.92` | 指向腾讯云服务器 |

服务器 Nginx 配置：`/etc/nginx/conf.d/website.one-person-testing.top.conf`；站点目录：`/var/www/website.one-person-testing.top/`；Let's Encrypt 证书由 certbot 自动续期。

改完站点后：`git push` 到 `main`，再在服务器执行 `/root/update-portal.sh` 同步上线；新页面上线后运行 `/root/baidu-push.sh` 主动推送百度。

---

License: MIT · 柳秉含（Mars）
