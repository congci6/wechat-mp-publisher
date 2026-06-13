# Lessons Learned — WeChat MP Editor

Real issues encountered during development and their solutions. Both Windows and Linux versions share these.

## 1. `#title` is a hidden textarea — `fill()` times out

- **Problem**: `page.fill("#title", "...")` hangs for 30s then throws `TimeoutError`.
- **Root cause**: The title field is `<textarea id="title" style="visibility:hidden;height:0">`. WeChat renders a separate `.ProseMirror` contenteditable div as the visual proxy. Playwright sees the real textarea as invisible and refuses to fill it.
- **Solution**: Use `page.evaluate()` to set `document.querySelector("#title").value` directly, AND also update the first `.ProseMirror` element's `innerText` so both the data layer and visual layer are in sync.

## 2. Title newlines are silently converted to spaces

- **Problem**: Passing `"line1\nline2"` to the title results in `"line1 line2"` (single space).
- **Root cause**: WeChat's title system replaces `\n` with ` ` (space).
- **Solution**: Use 3+ consecutive spaces (`"part1   part2"`) as a visual two-part separator.

## 3. Save button is NOT `#js_save`

- **Problem**: `page.locator("#js_save").click()` silently fails — no such id exists.
- **Solution**: Iterate `document.querySelectorAll("button")` and match `textContent.trim() === "保存为草稿"`.

## 4. `page.evaluate()` race condition with navigations

- **Problem**: Calling `page.evaluate()` immediately after `page.goto()` throws `Execution context was destroyed`.
- **Root cause**: The editor page performs multiple redirects/loads. The evaluate call lands during a transient navigation.
- **Solution**: Always `await page.waitForTimeout(8000)` or `waitForSelector` before any evaluate after navigation. Locator-based waits auto-retry across navigations.

## 5. Media library dialog is unreliable to automate

- **Problem**: The "从图片库选择" flow opens a WeUI desktop dialog that uses Vue for rendering. Finding and clicking image thumbnails and the "插入" button via DOM selectors is flaky.
- **Solution**: Abandon the dialog entirely. Use the **upload-first workflow**: upload the image → grab the real `mmbiz.qpic.cn` URL from the DOM → build HTML with the real URL already embedded → paste in one shot. This places the image at exactly the correct position without any dialog interaction.

## 6. Footer/title generation must use natural language rules

- **Problem**: Simple `clean.substring(0, 8)` produced nonsense like `"桑叶变成蚕丝，花"` — unreadable fragments.
- **Solution**: Split the quote by punctuation into semantic short phrases, then pick the two most poetic 4-8 character phrases that have independent meaning. See `references/short-poetry.md` Section 四.

## 7. Two `.ProseMirror` elements cause strict-mode violations

- **Problem**: `page.locator(".ProseMirror").click()` throws `Error: strict mode violation: locator resolved to 2 elements`.
- **Solution**: Always use explicit selectors: `querySelectorAll(".ProseMirror")[0]` for title proxy, `querySelectorAll(".ProseMirror")[1]` or `.ProseMirror.ProseMirror-focused` for the body editor.

## 8. Cover image selection — long mode uses index [1]

- **Problem**: The "从正文选择" dialog shows all images from the article body. In long mode, the first image is the fixed header, not the user's content. Selecting index [0] sets the wrong image as cover.
- **Solution**: Short mode: `imgs[0]`. Long mode: `imgs[1]` (the footer/user image).

## 9. `#ueditor_0` visibility check in waitForSelector fails

- **Problem**: `await page.waitForSelector("#ueditor_0", { timeout: 30000 })` sometimes times out even when the element exists, because Playwright's default `state: "visible"` check fails on the hidden container.
- **Solution**: Use `page.waitForTimeout(8000)` after navigation, then check existence via `page.evaluate(() => !!document.querySelector("#ueditor_0"))` in a polling loop.

## 10. Auth expires — cookies have limited lifetime

- **Problem**: After days or weeks, `auth.json` cookies expire and the page redirects to a login screen.
- **Solution**: On Linux, take a screenshot and present it to the user for re-authentication. Generate a fresh `auth.json` on a desktop browser and upload to the server.

## 11. Direct editor URL sometimes redirects to home page

- **Problem**: Navigating directly to the `isNew=1` editor URL sometimes redirects to the home page depending on session state.
- **Solution**: Use Method A (click "文章" on home page) as the primary approach. The direct URL is a fallback only.

## 12. Linux headless requires specific Chromium flags

- **Problem**: Chromium on Linux servers crashes without `--no-sandbox` and `--disable-dev-shm-usage`.
- **Solution**: Always launch with `--headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage`.
