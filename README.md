# WeChat MP Publisher · 微信公众号文章自动发布

基于 **Playwright + Chromium CDP** 的微信公众号（mp.weixin.qq.com）文章自动发布工具。支持长文和短文两种发布模式，内置诗歌素材库。

## 功能

- 📝 自动登录公众号后台（Cookie 持久化）
- ✍️ 长文 & 短文双模式发布
- 🖼️ 图片上传并获取真实 mmbiz 链接
- 📖 内置诗歌/文案素材库
- 🔄 ProseMirror 富文本编辑器自动化
- 🎭 封面图自动设置

## 快速开始

```bash
npm install
# 配置 auth.json（Cookie）
# 然后运行：
node scripts/run_short.mjs    # 短文发布
node scripts/run_long.mjs     # 长文发布
```

## 项目结构

```
scripts/
├── run_short.mjs               # 短文发布入口
├── run_long.mjs                # 长文发布入口
├── run_short_from_material.mjs  # 素材库发布
├── cdp_publish_article.py       # CDP 核心发布逻辑
├── cdp_long_publish_v2.py       # 长文 CDP 发布
└── build_long_html.py           # HTML 构建脚本
references/                      # 文案/诗歌素材库
```

## 注意事项

- 需先手动登录并保存 Cookie 到 `auth.json`
- 运行在 Linux 环境下（支持 headless）
- `auth.json` 已加入 `.gitignore`，注意安全

---

# WeChat MP Publisher

Automate WeChat Official Account (公众号) article publishing at mp.weixin.qq.com using Playwright + Chromium CDP. Supports long-form and short-form articles with built-in poetry reference library.

## Features

- Auto-login via saved cookies
- Long & short article dual mode
- Image upload with real mmbiz URL capture
- Built-in poetry copy library
- ProseMirror rich-text automation
- Auto cover image setting
