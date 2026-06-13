/**
 * WeChat MP Editor — 五句诗意风 (Long Mode) Runner
 * 
 * Usage: node scripts/run_long.mjs [--workspace /path/to/workspace]
 */
import { chromium } from "playwright";
import { readFileSync, existsSync, writeFileSync, readdirSync, mkdirSync } from "fs";
import { join, resolve } from "path";

// ── Config ──

const args = process.argv.slice(2);
let wsIdx = args.indexOf("--workspace");
const WORKSPACE = wsIdx !== -1 && args[wsIdx + 1]
  ? resolve(args[wsIdx + 1])
  : resolve(import.meta.dirname, "..");

const STORAGE_PATH = join(WORKSPACE, "auth.json");
const QUOTES_PATH = join(WORKSPACE, "wufazhuce_quotes.txt");
const IMG_DIR = join(WORKSPACE, "image");
const USAGE_LOG = join(WORKSPACE, "usage_log.txt");
const SCREENSHOT_DIR = join(WORKSPACE, "screenshots");
const HOME_URL = "https://mp.weixin.qq.com/cgi-bin/home?t=home/index&lang=zh_CN";
const FIXED_HEADER = "https://mmbiz.qpic.cn/sz_mmbiz_jpg/Yk78ibJgQ5j4HnFo8o9e0Z7TWMmK1mFkj3J7Pz3iaAp7dd19WWhjxEicJ53jzoBDf7WxoacfXBVyjeuMETQ0ibGibftsWlL8N5RZQ8J2ticDfofVc/640?wx_fmt=jpeg";

mkdirSync(SCREENSHOT_DIR, { recursive: true });

// ── Phase 1: Pick 5 quotes + 1 title quote + footer image ──

const quotesRaw = readFileSync(QUOTES_PATH, "utf-8");
const allEntries = quotesRaw.split(/\n\s*\n/).filter(Boolean);

let usedNums = new Set();
if (existsSync(USAGE_LOG)) {
  for (const m of readFileSync(USAGE_LOG, "utf-8").matchAll(/^#(\d+):/gm))
    usedNums.add(parseInt(m[1]));
}

let picked = [], pickedNums = [];
for (const entry of allEntries) {
  const m = entry.match(/^(\d+)\.\s/);
  if (m && !usedNums.has(parseInt(m[1])) && picked.length < 6) { // 5 for body + 1 for title
    picked.push(entry.replace(/^\d+\.\s/, "").trim());
    pickedNums.push(parseInt(m[1]));
  }
}
if (picked.length < 6) { console.error("Need 6 unused quotes, got", picked.length); process.exit(1); }

// First 5 = body quotes, 6th = title quote
const bodyQuotes = picked.slice(0, 5);
const titleQuote = picked[5];

// Title: use the 6th quote if it is 8-20 chars (excluding punctuation)
function countChars(text) { return text.replace(/[^\p{L}\p{N}]/gu, "").length; }

// Find a suitable title quote (8-20 chars)
let finalTitle = "";
let finalTitleIdx = -1;
for (let i = 5; i < picked.length; i++) {
  const len = countChars(picked[i]);
  if (len >= 8 && len <= 20) {
    finalTitle = picked[i].replace(/[。！？，；：、""''（）\[\]【】]/g, "").trim();
    finalTitleIdx = i;
    break;
  }
}
if (!finalTitle) {
  // Fallback: use first line of 5th quote
  finalTitle = breakQ(bodyQuotes[4])[0];
}
console.log("Quotes:", pickedNums.slice(0, 5));
console.log("Title:", finalTitle);

// Footer image
const imgFiles = readdirSync(IMG_DIR).filter(f => /\.(jpg|jpeg|png)$/i.test(f));
const footerImgName = imgFiles[Math.floor(Math.random() * imgFiles.length)];
console.log("Footer image:", footerImgName);

// ── Phase 2: Build HTML ──

function breakQ(text) {
  const split = text.split(/([，。！？；：、,!?;:])/);
  let lines = [], cur = "";
  for (let i = 0; i < split.length; i++) { cur += split[i]; if (/^[，。！？；：、,!?;:]$/.test(split[i])) { lines.push(cur.trim()); cur = ""; } }
  if (cur.trim()) lines.push(cur.trim());
  return lines.length ? lines : [text.trim()];
}

function pL(n, lines) {
  let b = lines.map(l => '<span leaf="">' + l + '</span>').join('<span leaf=""><br></span>');
  return '<p style="text-align:left;margin:18px 0 8px;line-height:2;letter-spacing:1.2px"><span style="color:rgb(153,153,153);font-size:14px"><span leaf="">' + n + '.</span></span><span style="color:rgb(85,85,85);font-size:15px;margin-left:10px">' + b + '</span></p>';
}
function pR(n, lines) {
  let b = lines.map(l => '<span leaf="">' + l + '</span>').join('<span leaf=""><br></span>');
  return '<p style="text-align:right;margin:18px 0 8px;line-height:2;letter-spacing:1.2px"><span style="color:rgb(85,85,85);font-size:15px;margin-right:10px">' + b + '</span><span style="color:rgb(153,153,153);font-size:14px"><span leaf="">' + n + '.</span></span></p>';
}
function spA() { return '<p style="text-align:left;margin:18px 0 8px;line-height:2;letter-spacing:1.2px"><span style="color:rgb(85,85,85);font-size:15px;margin-left:10px"><span leaf=""><br></span></span></p>'; }
function spB() { return '<p style="text-align:right;margin:18px 0 8px;line-height:2;letter-spacing:1.2px"><span style="color:rgb(153,153,153);font-size:14px"><span leaf=""><br></span></span></p>'; }
function hdrImg() { return '<section nodeleaf="" style="text-align:center"><img data-src="' + FIXED_HEADER + '" class="rich_pages wxw-img" data-ratio="0.425" data-s="300,640" data-type="jpeg" data-w="960" type="block" data-imgfileid="100002173" data-aistatus="1" src="' + FIXED_HEADER + '"></section>'; }
function ftrImg(url) { return '<section nodeleaf="" style="text-align:center"><img data-src="' + url + '" class="rich_pages wxw-img" data-ratio="0.425" data-s="300,640" data-type="jpeg" data-w="960" type="block" data-imgfileid="100002178" data-aistatus="1" src="' + url + '"></section>'; }
function divLine() { return '<section style="height:1px;background:rgb(229,229,229);margin:20px 0"><span leaf=""><br></span></section>'; }

const html = '<section data-mpa-category="背景" data-mpa-template="t" data-mpa-powered-by="yiban.io" style="padding:25px 18px;font-family:Optima-Regular,Optima,PingFangSC-light,PingFangTC-light,&quot;PingFang SC&quot;,Cambria,Cochin,Georgia,Times,&quot;Times New Roman&quot;,serif;background-color:rgb(255,255,255);background-image:linear-gradient(to right,rgba(249,245,245,0.9) 1px,transparent 1px),linear-gradient(rgba(249,245,245,0.9) 1px,transparent 1px);background-size:17.33px 17.33px;background-position:0 0">'
  + hdrImg() + spA()
  + pL("01", breakQ(bodyQuotes[0])) + spB()
  + pR("02", breakQ(bodyQuotes[1])) + spB()
  + pL("03", breakQ(bodyQuotes[2])) + spB()
  + pR("04", breakQ(bodyQuotes[3])) + spB()
  + pL("05", breakQ(bodyQuotes[4])) + spB() // 05 is now left-aligned
  + divLine() + ftrImg("PLACEHOLDER_IMAGE_URL")
  + '</section>'
  + '<p style="display:none"><span leaf=""><br></span></p>'
  + '<p style="display:none"><mp-style-type data-value="3"></mp-style-type></p>';

// ── Phase 3: Browser ──

console.log("\n=== Launching browser ===");
const browser = await chromium.launch({ headless: true, args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"] });
const storageState = JSON.parse(readFileSync(STORAGE_PATH, "utf-8"));
const context = await browser.newContext({ storageState });
const page = await context.newPage();

console.log("Navigating to MP home...");
await page.goto(HOME_URL, { waitUntil: "domcontentloaded", timeout: 60000 });
await page.waitForTimeout(8000);

const onHome = await page.evaluate(() => !!document.querySelector(".weui-desktop-menu"));
if (!onHome) {
  console.error("Login failed");
  await page.screenshot({ path: join(SCREENSHOT_DIR, "login_failed.png") });
  await browser.close(); process.exit(1);
}

console.log("Opening editor...");
await page.evaluate(() => { const el = document.querySelector(".new-creation__menu-title"); if (el && el.textContent.trim() === "文章") el.click(); });
await page.waitForTimeout(5000);

let editorPage = context.pages().find(p => p.url().includes("appmsg_edit"));
if (!editorPage) {
  await page.goto("https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isNew=1&type=77&createType=0&lang=zh_CN", { waitUntil: "domcontentloaded", timeout: 30000 });
  await page.waitForTimeout(8000);
  editorPage = page;
}

const hasEditor = await editorPage.evaluate(() => !!document.querySelector("#ueditor_0"));
if (!hasEditor) { console.error("Editor not loaded"); await browser.close(); process.exit(1); }
console.log("Editor ready.");

// Upload footer image
console.log("Uploading footer image...");
const fi = editorPage.locator('input[type="file"][name="file"]').first();
await fi.setInputFiles(join(IMG_DIR, footerImgName));
await editorPage.waitForTimeout(5000);

const realUrl = await editorPage.evaluate(() => document.querySelector("img.js_insertlocalimg")?.src);
if (!realUrl) { console.error("Upload failed"); await browser.close(); process.exit(1); }

// Paste
const finalHTML = html.replace(/PLACEHOLDER_IMAGE_URL/g, realUrl);
await editorPage.evaluate((h) => { const pm = document.querySelectorAll(".ProseMirror")[1]; if (pm) { pm.innerHTML = h; pm.dispatchEvent(new Event("input", { bubbles: true })); } }, finalHTML);
await editorPage.waitForTimeout(1000);

// Title
await editorPage.evaluate((ttl) => {
  const t = document.querySelector("#title"); if (t) { t.focus(); t.value = ttl; t.dispatchEvent(new Event("input", { bubbles: true })); t.dispatchEvent(new Event("change", { bubbles: true })); }
  const pm = document.querySelectorAll(".ProseMirror")[0]; if (pm) { pm.innerText = ttl; pm.dispatchEvent(new Event("input", { bubbles: true })); }
}, finalTitle);

// Author
await editorPage.fill("#author", "慕风");

// Cover — long mode: select 2nd image (index 1)
console.log("Setting cover...");
await editorPage.locator("#js_cover_area").click(); await editorPage.waitForTimeout(500);
await editorPage.evaluate(() => { for (const el of document.querySelectorAll("a,span,div")) { if (el.textContent.trim() === "从正文选择" && getComputedStyle(el).display !== "none") { el.click(); return; } } });
await editorPage.waitForTimeout(2000);
await editorPage.evaluate(() => { const imgs = document.querySelectorAll(".appmsg_content_img.cover"); if (imgs[1]) imgs[1].click(); }); // Long: [1]
await editorPage.waitForTimeout(500);
await editorPage.evaluate(() => { const d = Array.from(document.querySelectorAll(".weui-desktop-dialog")).find(x => x.innerText.includes("从正文插入")); if (d) { const n = d.querySelector(".weui-desktop-btn_primary"); if (n) n.click(); } });
await editorPage.waitForTimeout(2000);
await editorPage.evaluate(() => { const d = Array.from(document.querySelectorAll(".weui-desktop-dialog")).find(x => x.innerText.includes("编辑封面")); if (d) { const ok = d.querySelector(".weui-desktop-btn_primary"); if (ok) ok.click(); } });
await editorPage.waitForTimeout(2000);

// Verify & Save
const check = await editorPage.evaluate(() => ({
  title: document.querySelector("#title")?.value,
  author: document.querySelector("#author")?.value,
  hasCover: (() => { const p = document.querySelector(".js_cover_preview_new"); return p ? getComputedStyle(p).backgroundImage !== "none" : false; })(),
  bodyImgs: document.querySelectorAll(".ProseMirror")[1]?.querySelectorAll("img").length
}));
console.log("Check:", JSON.stringify(check));

if (check.title && check.author && check.hasCover) {
  await editorPage.evaluate(() => { for (const btn of document.querySelectorAll("button")) { if (btn.textContent.trim() === "保存为草稿") { btn.click(); return; } } });
  await editorPage.waitForTimeout(3000);
  console.log("Saved.");
} else {
  await editorPage.screenshot({ path: join(SCREENSHOT_DIR, "save_failed.png") });
}

// Log
let log = existsSync(USAGE_LOG) ? readFileSync(USAGE_LOG, "utf-8") : "";
const imgSec = log.indexOf("=== PREVIOUS IMAGES ===");
for (let i = 0; i < 5; i++) {
  const line = "#" + pickedNums[i] + ": " + bodyQuotes[i];
  if (!log.includes(line)) { if (imgSec !== -1) log = log.substring(0, imgSec) + line + "\n" + log.substring(imgSec); else log += "\n" + line + "\n"; }
}
if (finalTitleIdx >= 0) {
  const tl = "#" + pickedNums[finalTitleIdx] + ": " + picked[finalTitleIdx];
  if (!log.includes(tl)) { const sec = log.indexOf("=== PREVIOUS IMAGES ==="); if (sec !== -1) log = log.substring(0, sec) + tl + "\n" + log.substring(sec); }
}
writeFileSync(USAGE_LOG, log);

await browser.close();
console.log("\n=== DONE === Quotes:", pickedNums.slice(0, 5), "| Title:", finalTitle);
