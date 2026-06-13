/**
 * WeChat MP Editor — 短文日记风 (Short Mode) Runner
 * Modified: 从素材库获取图片URL，不再依赖本地image/目录
 * 
 * Usage: node scripts/run_short_from_material.mjs [--workspace /path/to/workspace]
 */
import { chromium } from "playwright";
import { readFileSync, existsSync, writeFileSync } from "fs";
import { join, resolve } from "path";

// ── Config ──

const args = process.argv.slice(2);
let wsIdx = args.indexOf("--workspace");
const WORKSPACE = wsIdx !== -1 && args[wsIdx + 1]
  ? resolve(args[wsIdx + 1])
  : resolve(import.meta.dirname, "..");

const STORAGE_PATH = join(WORKSPACE, "auth.json");
const QUOTES_PATH = join(WORKSPACE, "wufazhuce_quotes.txt");
const USAGE_LOG = join(WORKSPACE, "usage_log.txt");
const SCREENSHOT_DIR = join(WORKSPACE, "screenshots");
const HOME_URL = "https://mp.weixin.qq.com/cgi-bin/home?t=home/index&lang=zh_CN";

console.log("Workspace:", WORKSPACE);

// ── Phase 0: Validate ──

if (!existsSync(STORAGE_PATH)) {
  console.error("ERROR: auth.json not found at", STORAGE_PATH);
  process.exit(1);
}
if (!existsSync(QUOTES_PATH)) {
  console.error("ERROR: wufazhuce_quotes.txt not found at", QUOTES_PATH);
  process.exit(1);
}

// ── Phase 1: Pick content ──

const quotesRaw = readFileSync(QUOTES_PATH, "utf-8");
const allEntries = quotesRaw.split(/\n\s*\n/).filter(Boolean);

let usedNums = new Set();
if (existsSync(USAGE_LOG)) {
  for (const m of readFileSync(USAGE_LOG, "utf-8").matchAll(/^#(\d+):/gm))
    usedNums.add(parseInt(m[1]));
}

let chosenQuote = "", chosenNum = -1;
for (const entry of allEntries) {
  const m = entry.match(/^(\d+)\.\s/);
  if (m && !usedNums.has(parseInt(m[1]))) {
    chosenQuote = entry.replace(/^\d+\.\s/, "").trim();
    chosenNum = parseInt(m[1]);
    break;
  }
}
if (chosenNum === -1) { console.error("No unused quotes available"); process.exit(1); }
console.log("Quote #" + chosenNum + ":", chosenQuote.substring(0, 40) + "...");

// ── Phase 2: Generate footer + title + HTML (with PLACEHOLDER) ──

function breakLines(text) {
  const split = text.split(/([，。！？；：、,!?;:])/);
  let lines = [], cur = "";
  for (let i = 0; i < split.length; i++) {
    cur += split[i];
    if (/^[，。！？；：、,!?;:]$/.test(split[i])) { lines.push(cur.trim()); cur = ""; }
  }
  if (cur.trim()) lines.push(cur.trim());
  return lines.length ? lines : [text.trim()];
}

// Pick two poetic phrases for footer
const allPhrases = breakLines(chosenQuote).filter(p => p.length >= 2);
let p1 = "", p2 = "";
if (allPhrases.length >= 2) {
  p1 = allPhrases[0].replace(/[，。！？；：、,!?;:]+$/, "");
  p2 = allPhrases[allPhrases.length > 2 ? Math.floor(allPhrases.length / 2) : 1].replace(/[，。！？；：、,!?;:]+$/, "");
} else {
  p1 = chosenQuote.substring(0, Math.min(8, chosenQuote.length));
  p2 = chosenQuote.substring(p1.length, p1.length + 8);
}

const titleText = p1 + "   " + p2;
console.log("Footer: 【顶级文案| " + p1 + " " + p2 + "】");
console.log("Title:", titleText);

// Build HTML per short-poetry.md — image uses PLACEHOLDER
const pTpl = (t) => '<p style="text-align: center;margin: 1em 0px;font-family: Optima-Regular, Optima, PingFangSC-light, PingFangTC-light, &quot;PingFang SC&quot;, Cambria, Cochin, Georgia, Times, &quot;Times New Roman&quot;, serif;line-height: 1.6;letter-spacing: 1px;"><span style="color: rgb(153, 153, 153);font-weight: bold;font-style: italic;"><span leaf=""><span textstyle="" style="font-style: italic;">' + t + '</span></span></span></p>';

const poemHTML = breakLines(chosenQuote).map(pTpl).join("");

const imgHTML = '<section style="text-align: center;margin: 20px 0px;"><span leaf=""><img data-src="PLACEHOLDER_IMAGE_URL" class="rich_pages wxw-img" data-ratio="0.425" data-type="jpeg" data-w="960" style="width: 90%;max-width: 400px;height: auto !important;" data-aistatus="1" src="PLACEHOLDER_IMAGE_URL"></span></section>';

const footHTML =
  '<p style="text-align: right;margin: 1em 15px;font-family: Optima-Regular, Optima, PingFangSC-light, PingFangTC-light, &quot;PingFang SC&quot;, Cambria, Cochin, Georgia, Times, &quot;Times New Roman&quot;, serif;line-height: 1.6;"><span style="font-size: 14px;"><span leaf="">【顶级文案| ' + p1 + '</span></span></p>' +
  '<p style="text-align: right;margin: 1em 15px;font-family: Optima-Regular, Optima, PingFangTC-light, PingFangSC-light, &quot;PingFang SC&quot;, Cambria, Cochin, Georgia, Times, &quot;Times New Roman&quot;, serif;line-height: 1.6;"><span style="font-size: 14px;"><span leaf="">' + p2 + '】</span></span></p>';

const bodyHTML = '<section data-mpa-category="背景" data-mpa-template="t" data-mpa-powered-by="yiban.io" style="background-color: rgb(255, 255, 255);background-image: linear-gradient(to right, rgba(249, 245, 245, 0.9) 1px, transparent 1px), linear-gradient(rgba(249, 245, 245, 0.9) 1px, transparent 1px);background-size: 17.33px 17.33px;background-position: 0px 0px;">' +
  poemHTML + imgHTML + footHTML +
  '</section><p style="display: none;"><mp-style-type data-value="3"></mp-style-type></p>';

// ── Phase 3: Browser automation ──

console.log("\n=== Launching browser ===");
const browser = await chromium.launch({
  headless: true,
  args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"]
});

const storageState = JSON.parse(readFileSync(STORAGE_PATH, "utf-8"));
const context = await browser.newContext({ storageState });
const page = await context.newPage();

// Login
console.log("Navigating to MP home...");
await page.goto(HOME_URL, { waitUntil: "domcontentloaded", timeout: 60000 });
await page.waitForTimeout(8000);

const onHome = await page.evaluate(() => !!document.querySelector(".weui-desktop-menu"));
if (!onHome) {
  console.error("Login failed — auth.json may be expired");
  await page.screenshot({ path: join(SCREENSHOT_DIR, "login_failed.png") });
  await browser.close();
  process.exit(1);
}
console.log("Logged in.");

// ── Phase 3a: Get material library image URL ──
console.log("Fetching material library images...");
const token = await page.evaluate(() => document.URL.match(/token=(\d+)/)?.[1] || "");
console.log("Token obtained.");

const matPage = await context.newPage();
await matPage.goto(`https://mp.weixin.qq.com/cgi-bin/filepage?type=2&begin=0&count=20&token=${token}&lang=zh_CN`, {
  waitUntil: "domcontentloaded", timeout: 30000
});
await matPage.waitForTimeout(5000);

const materialImages = await matPage.evaluate(() => {
  const items = window.wx?.cgiData?.data?.file_item || [];
  // Prefer jpeg images (better for articles), pick randomly from first 10
  const jpgs = items.filter(i => i.cdn_url && (i.name.endsWith('.jpeg') || i.name.endsWith('.jpg')));
  const pool = jpgs.length > 0 ? jpgs : items.filter(i => i.cdn_url);
  return pool.map(i => ({ name: i.name, cdn_url: i.cdn_url }));
});

if (materialImages.length === 0) {
  console.error("No material library images found");
  await browser.close();
  process.exit(1);
}

// Pick a random image from the library
const chosen = materialImages[Math.floor(Math.random() * Math.min(10, materialImages.length))];
let imageUrl = chosen.cdn_url;
// Clean up HTML entities in URL
imageUrl = imageUrl.replace(/&amp;/g, "&");
console.log("Chosen material image:", chosen.name);
console.log("CDN URL:", imageUrl.substring(0, 80) + "...");

// Close the material library tab
await matPage.close();

// ── Phase 3b: Open editor and create draft ──
console.log("Opening editor...");
await page.evaluate(() => {
  const el = document.querySelector(".new-creation__menu-title");
  if (el && el.textContent.trim() === "文章") el.click();
});
await page.waitForTimeout(5000);

let editorPage = context.pages().find(p => p.url().includes("appmsg_edit"));
if (!editorPage) {
  console.log("Fallback: direct URL...");
  await page.goto("https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isNew=1&type=77&createType=0&lang=zh_CN", { waitUntil: "domcontentloaded", timeout: 30000 });
  await page.waitForTimeout(8000);
  editorPage = page;
}

const hasEditor = await editorPage.evaluate(() => !!document.querySelector("#ueditor_0") || !!document.querySelectorAll(".ProseMirror")[1]);
if (!hasEditor) {
  console.error("Editor failed to load");
  await page.screenshot({ path: join(SCREENSHOT_DIR, "editor_failed.png") });
  await browser.close();
  process.exit(1);
}
console.log("Editor ready.");

// ── Phase 3c: Paste body HTML with material library image URL ──
const finalHTML = bodyHTML.replace(/PLACEHOLDER_IMAGE_URL/g, imageUrl);
console.log("Pasting body HTML...");
await editorPage.evaluate((html) => {
  const pm = document.querySelectorAll(".ProseMirror")[1];
  if (pm) { pm.innerHTML = html; pm.dispatchEvent(new Event("input", { bubbles: true })); }
}, finalHTML);
await editorPage.waitForTimeout(1000);

// ── Phase 3d: Set title ──
console.log("Setting title...");
await editorPage.evaluate((ttl) => {
  const t = document.querySelector("#title");
  if (t) { t.focus(); t.value = ttl; t.dispatchEvent(new Event("input", { bubbles: true })); t.dispatchEvent(new Event("change", { bubbles: true })); }
  const pm = document.querySelectorAll(".ProseMirror")[0];
  if (pm) { pm.innerText = ttl; pm.dispatchEvent(new Event("input", { bubbles: true })); }
}, titleText);

// ── Phase 3e: Set author ──
await editorPage.fill("#author", "慕风");
await editorPage.waitForTimeout(300);

// ── Phase 3f: Set cover image ──
console.log("Setting cover...");
try {
  await editorPage.locator("#js_cover_area").click();
  await editorPage.waitForTimeout(500);
  await editorPage.evaluate(() => {
    for (const el of document.querySelectorAll("a,span,div")) {
      if (el.textContent.trim() === "从正文选择" && getComputedStyle(el).display !== "none") { el.click(); return; }
    }
  });
  await editorPage.waitForTimeout(2000);
  await editorPage.evaluate(() => {
    const img = document.querySelector(".appmsg_content_img.cover");
    if (img) img.click();
  });
  await editorPage.waitForTimeout(500);
  await editorPage.evaluate(() => {
    const d = Array.from(document.querySelectorAll(".weui-desktop-dialog")).find(x => x.innerText.includes("从正文插入"));
    if (d) { const n = d.querySelector(".weui-desktop-btn_primary"); if (n) n.click(); }
  });
  await editorPage.waitForTimeout(2000);
  await editorPage.evaluate(() => {
    const d = Array.from(document.querySelectorAll(".weui-desktop-dialog")).find(x => x.innerText.includes("编辑封面"));
    if (d) { const ok = d.querySelector(".weui-desktop-btn_primary"); if (ok) ok.click(); }
  });
  await editorPage.waitForTimeout(2000);
} catch (e) {
  console.error("Cover setting error:", e.message);
}

// ── Phase 3g: Verify & Save ──
const check = await editorPage.evaluate(() => ({
  title: document.querySelector("#title")?.value,
  author: document.querySelector("#author")?.value,
  hasCover: (() => { const p = document.querySelector(".js_cover_preview_new"); return p ? getComputedStyle(p).backgroundImage !== "none" : false; })(),
  bodyImgs: document.querySelectorAll(".ProseMirror")[1]?.querySelectorAll("img").length
}));
console.log("Check:", JSON.stringify(check));

if (check.title && check.author) {
  console.log("Saving as draft...");
  await editorPage.evaluate(() => {
    for (const btn of document.querySelectorAll("button")) {
      if (btn.textContent.trim() === "保存为草稿") { btn.click(); return; }
    }
  });
  await editorPage.waitForTimeout(3000);
  console.log("Saved.");
} else {
  console.log("NOT SAVED — missing fields");
  await editorPage.screenshot({ path: join(SCREENSHOT_DIR, "save_failed.png") });
}

// ── Phase 4: Update usage log ──
let log = existsSync(USAGE_LOG) ? readFileSync(USAGE_LOG, "utf-8") : "";
const imgSec = log.indexOf("=== PREVIOUS IMAGES ===");
const line = "#" + chosenNum + ": " + chosenQuote;
if (!log.includes(line)) {
  if (imgSec !== -1) log = log.substring(0, imgSec) + line + "\n" + log.substring(imgSec);
  else log += "\n" + line + "\n";
}
writeFileSync(USAGE_LOG, log);

await browser.close();
console.log("\n=== DONE === Quote #" + chosenNum + " | " + titleText);
