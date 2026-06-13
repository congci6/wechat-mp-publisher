# WeChat MP Editor - Quick Reference (Linux)

## Software Dependencies

```bash
# 1. Node.js v18+
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# 2. Playwright + Chromium
cd /path/to/workspace
npm init -y
npm install playwright
npx playwright install chromium
npx playwright install-deps chromium    # installs OS libs too
```

## Verify Installation
```bash
node -e "const{chromium}=require('playwright');chromium.launch({headless:true}).then(b=>b.close()).then(()=>console.log('OK'))"
```

## Editor URL
```
https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isNew=1&type=77&createType=0&lang=zh_CN
```

## Layout Modes

| Mode | Footer Tag | Reference |
|------|-----------|-----------|
| Short (短文日记风) | `【顶级文案| ...】` | `references/short-poetry.md` |
| Long (五句诗意风) | `【ONE·文案| ...】` | `references/long-poetry.md` |

## Recommended Workflow (Short Mode)

```
 1. Launch Chromium         → headless, --no-sandbox, port 9222
 2. Login                   → auth.json (pre-saved from desktop)
 3. Navigate to editor      → click "文章" on home, or direct URL
 4. Generate content offline → pick quote, pick image, generate footer/title/HTML
 5. Upload image → get URL  → setInputFiles → querySelector("img.js_insertlocalimg").src
 6. Replace & paste body    → PLACEHOLDER_IMAGE_URL → real URL → innerHTML paste
 7. Set title               → evaluate: textarea.value + .ProseMirror[0].innerText
 8. Set author              → page.fill("#author", "慕风")
 9. Set cover from body     → #js_cover_area → "从正文选择" → click img → "下一步" → "确认"
10. Verify & save           → check title/author/cover → button "保存为草稿"
11. Update log              → usage_log.txt
```

## Key Selectors

| Element | Selector | Notes |
|---|---|---|
| File upload | `input[type="file"][name="file"]` | First instance |
| Uploaded img | `img.js_insertlocalimg` | Read `.src` for real URL |
| Body editor | `.ProseMirror.ProseMirror-focused` | 2nd ProseMirror |
| Title textarea | `#title` | **visibility:hidden, fill() broken** |
| Title proxy | `document.querySelectorAll(".ProseMirror")[0]` | Visual display |
| Author | `#author` | fill() works |
| Save | `button` text "保存为草稿" | No id, match textContent |
| Home page "文章" | `.new-creation__menu-title` | Click to open new editor tab |

## Cover Flow Selectors

| Step | Selector/Text |
|------|---------------|
| Open dropdown | `#js_cover_area` |
| "从正文选择" | Match textContent in visible items |
| Image thumbnail | `.appmsg_content_img.cover` — short: [0], long: [1] |
| "下一步" | `.weui-desktop-btn_primary` in "从正文插入" dialog |
| "确认" | `.weui-desktop-btn_primary` in "编辑封面" dialog |
| Verify | `.js_cover_preview_new` has `backgroundImage` |

## Linux-Specific Flags

```bash
chromium-browser --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --remote-debugging-port=9222 &
```

- `--headless=new` — new headless mode (supports screenshots, dialogs)
- `--no-sandbox` — required when running as root or in Docker
- `--disable-dev-shm-usage` — prevents shared memory issues on small VMs
- `--disable-gpu` — avoids GPU errors in headless environments
