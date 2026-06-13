---
name: wechat-mp-editor
description: Automate the WeChat Official Account (公众号) editor at mp.weixin.qq.com using Playwright + Chromium CDP on Linux (headless). Covers the full pipeline: installing dependencies (Node.js, Playwright, Chromium), launching Chromium with remote debugging in headless mode, logging in via saved cookies, navigating to the article editor, setting titles via evaluate on hidden textarea, filling the author field, uploading images and grabbing real mmbiz URLs, building HTML with images embedded and pasting into ProseMirror, setting cover images, saving drafts, and updating usage logs. Use this skill whenever the user needs to create, edit, or publish articles on the WeChat Official Account platform, mentions mp.weixin.qq.com, 公众号, 微信公众平台, ProseMirror, or wants to automate WeChat article workflows on a Linux server.
---

# WeChat MP Editor Automation (Linux)

Automate the WeChat Official Account (公众号) rich-text editor at `mp.weixin.qq.com` using Playwright and Chromium CDP on Linux. Runs in headless mode, suitable for servers.

## Prerequisites

### 1. Install Node.js (v18+)

```bash
# Ubuntu/Debian
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# CentOS/RHEL
curl -fsSL https://rpm.nodesource.com/setup_20.x | sudo bash -
sudo yum install -y nodejs
```

### 2. Install Playwright and Chromium

```bash
cd /path/to/workspace   # your project directory
npm init -y
npm install playwright

# Install system dependencies + Chromium browser
npx playwright install chromium
npx playwright install-deps chromium
```

`npx playwright install-deps chromium` installs all required OS libraries (libgbm, libnss3, libatk, etc.) automatically.

### 3. Verify installation

```bash
node -e "const { chromium } = require('playwright'); chromium.launch({headless:true}).then(b => b.close()).then(() => console.log('OK'))"
```

If this prints `OK`, Playwright + Chromium are working.

### 4. Required files

- `auth.json` — saved WeChat MP login state (cookies). Generate once on a desktop browser, then copy to the server.
- `wufazhuce_quotes.txt` — text file with numbered quotes (see `references/short-poetry.md`)
- `image/` — directory with .jpg/.png images for article illustrations

## Layout Modes

| Mode | Reference File | Footer Tag | Title Source |
|------|---------------|------------|--------------|
| 短文日记风 (short) | `references/short-poetry.md` | `【顶级文案| XXXXX】` | XXXXX from footer tag |
| 五句诗意风 (long) | `references/long-poetry.md` | `【ONE·文案| ...】` | Extra 8-20 char quote from quotes file |

## Key differences from Windows version

| Aspect | Windows | Linux |
|--------|---------|-------|
| Chrome binary | `chrome.exe` | `chromium` or `chromium-browser` |
| Launch command | `Start-Process` | `chromium --remote-debugging-port=9222 &` |
| Headless | Not used (GUI) | Required (`--headless=new`) |
| Screenshot path | `E:\文案\screenshot.png` | `/path/to/workspace/screenshot.png` |
| File paths | Backslash `E:\文案\...` | Forward slash `/path/to/...` |
| Auth file | `E:\文案\auth.json` | `/path/to/workspace/auth.json` |
| Playwright connect | `connectOverCDP` | Same API, works identically |
| Login method | User scans QR on screen | Use pre-saved `auth.json` from desktop |

---

## Step-by-Step Workflow

### 1. Launch Chromium with CDP

```bash
# Launch headless Chromium with remote debugging
chromium-browser \
  --headless=new \
  --remote-debugging-port=9222 \
  --no-sandbox \
  --disable-gpu \
  --disable-dev-shm-usage \
  --user-data-dir=/tmp/chrome-wechat \
  &
sleep 3
echo "Chromium started on port 9222"
```

Or let Playwright launch it directly (recommended):

```js
const { chromium } = require("playwright");
const browser = await chromium.launch({
  headless: true,
  args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"]
});
```

### 2. Login to MP Platform

On Linux headless, you cannot scan a QR code. Use a pre-saved `auth.json` from a desktop session:

```js
const fs = require("fs");
const STORAGE_PATH = "/path/to/workspace/auth.json";

let storageState;
if (fs.existsSync(STORAGE_PATH)) {
  storageState = JSON.parse(fs.readFileSync(STORAGE_PATH, "utf-8"));
} else {
  throw new Error("No auth.json found. Generate one on a desktop browser first.");
}

const context = await browser.newContext({ storageState });
const page = await context.newPage();
await page.goto("https://mp.weixin.qq.com/", { waitUntil: "domcontentloaded" });
await page.waitForTimeout(3000);
```

**How to generate auth.json on desktop**: Open Chrome, go to mp.weixin.qq.com, scan QR to login, then run this in Node.js with Playwright connected to that Chrome:
```js
await context.storageState({ path: "auth.json" });
```
Copy the resulting `auth.json` to your Linux server.

**If auth expires** (cookies typically last days to weeks): Take a screenshot and send it to the user so they can re-authenticate on a desktop and provide a fresh `auth.json`.

### 3. Navigate to the Article Editor

**Method A (recommended): Click "文章" on the home page.**

```js
await page.goto("https://mp.weixin.qq.com/cgi-bin/home?t=home/index&lang=zh_CN", {
  waitUntil: "domcontentloaded", timeout: 30000
});
await page.waitForTimeout(5000);

await page.evaluate(() => {
  const el = document.querySelector(".new-creation__menu-title");
  if (el && el.textContent.trim() === "文章") { el.click(); }
});
await page.waitForTimeout(5000);

const editorPage = context.pages().find(p => p.url().includes("appmsg_edit"));
if (!editorPage) throw new Error("Editor page did not open");
await editorPage.bringToFront();
```

**Method B (fallback): Direct URL.**

```js
const EDITOR_URL = "https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isNew=1&type=77&createType=0&lang=zh_CN";
await page.goto(EDITOR_URL, { waitUntil: "domcontentloaded", timeout: 30000 });
await page.waitForTimeout(8000);
```

**If neither method works**: Take a screenshot and present it to the user:
```js
await page.screenshot({ path: "/path/to/workspace/screenshot_debug.png" });
```

### 4. Generate Content (Offline)

Prepare all content in Node.js before touching the page:

```js
const fs = require("fs");
const path = require("path");

const WORKSPACE = "/path/to/workspace";
const QUOTES_PATH = path.join(WORKSPACE, "wufazhuce_quotes.txt");
const IMG_DIR = path.join(WORKSPACE, "image");
const USAGE_LOG = path.join(WORKSPACE, "usage_log.txt");

// A. Pick unused quotes
const quotesRaw = fs.readFileSync(QUOTES_PATH, "utf-8");
const allEntries = quotesRaw.split(/\n\s*\n/).filter(Boolean);
let usedNums = new Set();
if (fs.existsSync(USAGE_LOG)) {
  for (const m of fs.readFileSync(USAGE_LOG, "utf-8").matchAll(/^#(\d+):/gm)) {
    usedNums.add(parseInt(m[1]));
  }
}

// B. Pick random image
const imgFiles = fs.readdirSync(IMG_DIR).filter(f => /\.(jpg|jpeg|png)$/i.test(f));
const chosenImg = imgFiles[Math.floor(Math.random() * imgFiles.length)];

// C. Generate footer + title per layout mode rules
// See references/short-poetry.md (short) or references/long-poetry.md (long)

// D. Build full HTML with PLACEHOLDER_IMAGE_URL as placeholder
```

### 5. Upload Image, Get Real URL, Paste Everything

```js
// 5a. Upload
const fileInput = page.locator('input[type="file"][name="file"]').first();
await fileInput.setInputFiles(path.join(IMG_DIR, chosenImg));
await page.waitForTimeout(5000);

// 5b. Get real URL
const realImageUrl = await page.evaluate(() => {
  const img = document.querySelector("img.js_insertlocalimg");
  return img ? img.src : null;
});
if (!realImageUrl) throw new Error("Image upload failed");

// 5c. Replace placeholder and paste
const fullHTML = templateHTML.replace(/PLACEHOLDER_IMAGE_URL/g, realImageUrl);
await page.evaluate((html) => {
  const pm = document.querySelectorAll(".ProseMirror")[1];
  if (pm) { pm.innerHTML = html; pm.dispatchEvent(new Event("input", { bubbles: true })); }
}, fullHTML);
await page.waitForTimeout(1000);
```

### 6. Set the Title

```js
await page.evaluate((titleText) => {
  const t = document.querySelector("#title");
  if (t) { t.focus(); t.value = titleText; t.dispatchEvent(new Event("input", { bubbles: true })); t.dispatchEvent(new Event("change", { bubbles: true })); }
  const pm = document.querySelectorAll(".ProseMirror")[0];
  if (pm) { pm.innerText = titleText; pm.dispatchEvent(new Event("input", { bubbles: true })); }
}, titleText);
```

### 7. Set the Author

```js
await page.fill("#author", "慕风");
```

### 8. Set the Cover Image

```js
// 8a. Open cover dropdown
await page.locator("#js_cover_area").click();
await page.waitForTimeout(500);

// 8b. Click "从正文选择"
await page.evaluate(() => {
  for (const el of document.querySelectorAll("a, span, div")) {
    if (el.textContent.trim() === "从正文选择" && getComputedStyle(el).display !== "none") { el.click(); return; }
  }
});
await page.waitForTimeout(2000);

// 8c. Select image — short: index 0, long: index 1
const coverIndex = layoutMode === "long" ? 1 : 0;
await page.evaluate((idx) => {
  const imgs = document.querySelectorAll(".appmsg_content_img.cover");
  if (imgs[idx]) { imgs[idx].click(); }
}, coverIndex);
await page.waitForTimeout(500);

// 8d. Click "下一步"
await page.evaluate(() => {
  const d = Array.from(document.querySelectorAll(".weui-desktop-dialog")).find(x => x.innerText.includes("从正文插入"));
  if (d) { const n = d.querySelector(".weui-desktop-btn_primary"); if (n) n.click(); }
});
await page.waitForTimeout(2000);

// 8e. Click "确认"
await page.evaluate(() => {
  const d = Array.from(document.querySelectorAll(".weui-desktop-dialog")).find(x => x.innerText.includes("编辑封面"));
  if (d) { const ok = d.querySelector(".weui-desktop-btn_primary"); if (ok) ok.click(); }
});
await page.waitForTimeout(2000);

// 8f. Verify
const coverOk = await page.evaluate(() => {
  const p = document.querySelector(".js_cover_preview_new");
  return p ? getComputedStyle(p).backgroundImage !== "none" : false;
});
```

### 9. Final Verification & Save

```js
const check = await page.evaluate(() => ({
  title: document.querySelector("#title")?.value,
  author: document.querySelector("#author")?.value,
  hasCover: (() => { const p = document.querySelector(".js_cover_preview_new"); return p ? getComputedStyle(p).backgroundImage !== "none" : false; })(),
  bodyImgs: document.querySelectorAll(".ProseMirror")[1]?.querySelectorAll("img").length
}));
console.log("Final:", JSON.stringify(check));

if (check.title && check.author && check.hasCover) {
  await page.evaluate(() => {
    for (const btn of document.querySelectorAll("button")) {
      if (btn.textContent.trim() === "保存为草稿") { btn.click(); return; }
    }
  });
  await page.waitForTimeout(3000);
}
```

### 10. Update Usage Log

```js
let log = fs.existsSync(USAGE_LOG) ? fs.readFileSync(USAGE_LOG, "utf-8") : "";
const imgSec = log.indexOf("=== PREVIOUS IMAGES ===");
if (imgSec !== -1 && !log.includes("#" + chosenNum + ":")) {
  log = log.substring(0, imgSec) + "#" + chosenNum + ": " + chosenQuote + "\n" + log.substring(imgSec);
}
fs.writeFileSync(USAGE_LOG, log);
```

---

## Lessons Learned

See `references/lessons-learned.md` for the full list of issues encountered and solutions found during development.

## Common Pitfalls

| Issue | Don't | Do |
|-------|-------|-----|
| Title filling | `page.fill("#title", ...)` | `page.evaluate()` on textarea + proxy |
| Title newlines | Use `\n` | Use `   ` (3+ spaces) |
| Save button | `page.locator("#js_save")` | Match button by `textContent` |
| Image insertion | Media library dialog | Upload first, grab URL, paste with HTML |
| Body editing | `page.locator(".ProseMirror")` | `querySelectorAll(...)[1]` |
| Navigation | `evaluate()` right after `goto()` | `waitForSelector` or wait 8-10s |
| Long commands | Inline `node -e` in shell | Write `.mjs` files |
| Footer generation | `substring(0, 8)` | Semantic phrase extraction |
| Auth on Linux | Try QR scan | Pre-saved auth.json from desktop |
| Headless on Linux | Omit `--no-sandbox` | Always use `--no-sandbox --disable-dev-shm-usage` |
