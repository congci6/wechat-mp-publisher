#!/usr/bin/env python3
"""
CDP Long Mode v2 + 自动发表 + 勾选原创 — End-to-end script

Creates a long-mode draft with border-left/right vertical line decoration,
then publishes it from the draft box with 声明原创 enabled.

Prerequisites:
- Chrome running with CDP on port 18801 (non-headless preferred)
- Already logged into mp.weixin.qq.com
- /root/wechat/wufazhuce_quotes.txt, usage_log.txt, used_images.md exist

Usage:
  python3 /root/wechat/scripts/cdp_long_publish_v2.py

This script:
1. Reads quotes, picks 5 unused + 1 title
2. Reads used_images.md for image dedup
3. Fetches unused material library end image (auto-paginates to page 2+)
4. Builds v2 border-line HTML
5. Opens editor, fills content, sets cover, saves draft
6. Navigates to draft box, clicks 发表, checks 声明原创, clicks 发表/继续发表
7. Updates usage_log.txt and used_images.md
8. Takes CDP screenshot
"""

import json, urllib.request, asyncio, websockets, base64, re, os

# === Configuration ===
CDP_PORT = 18801
HEADER_IMG_URL = "https://mmbiz.qpic.cn/sz_mmbiz_jpg/Yk78ibJgQ5j4HnFo8o9e0Z7TWMmK1mFkj3J7Pz3iaAp7dd19WWhjxEicJ53jzoBDf7WxoacfXBVyjeuMETQ0ibGibftsWlL8N5RZQ8J2ticDfofVc/640?wx_fmt=jpeg"
AUTHOR = "慕风"
SIGNATURE = "—— 慕风文案 ——"
USAGE_LOG = "/root/wechat/usage_log.txt"
USED_IMAGES = "/root/wechat/used_images.md"
QUOTES_FILE = "/root/wechat/wufazhuce_quotes.txt"

# === Quote Parsing ===
def parse_quotes(filepath=QUOTES_FILE):
    with open(filepath, "r") as f:
        raw = f.read()
    entries = re.split(r'\n\s*\n', raw.strip().lstrip('\ufeff'))
    quotes = {}
    for entry in entries:
        m = re.match(r'(\d+)\.\s*(.+)', entry.strip(), re.DOTALL)
        if m:
            quotes[int(m.group(1))] = m.group(2).strip().replace('\n', ' ')
    return quotes

def parse_usage_log(filepath=USAGE_LOG):
    with open(filepath, "r") as f:
        log = f.read()
    return set(int(m.group(1)) for m in re.finditer(r'#(\d+)', log))

def parse_used_images(filepath=USED_IMAGES):
    used = set()
    if not os.path.exists(filepath):
        return used
    with open(filepath, "r") as f:
        for line in f:
            m = re.match(r'\|\s*(\S[^\|]*?)\s*\|', line.strip())
            if m:
                name = m.group(1).strip()
                if name and name != '图片名' and not name.startswith('#'):
                    used.add(name)
    return used

def break_lines(text):
    parts = re.split(r'([，。！？；：、,!?;:])', text)
    lines, cur = [], ""
    for p in parts:
        cur += p
        if re.match(r'^[，。！？；：、,!?;:]$', p):
            lines.append(cur.strip())
            cur = ""
    if cur.strip():
        lines.append(cur.strip())
    return lines if lines else [text.strip()]

# === HTML Builder (v2 border-line style) ===
def build_v2_html(body_quotes, end_img_url, header_url=HEADER_IMG_URL, signature=SIGNATURE):
    container = '<section data-mpa-category="背景" data-mpa-template="t" data-mpa-powered-by="yiban.io" style="padding: 25px 18px;font-family: Optima-Regular, Optima, PingFangSC-light, PingFangTC-light, \'PingFang SC\', Cambria, Cochin, Georgia, Times, \'Times New Roman\', serif;background-color: rgb(255, 255, 255);background-image: linear-gradient(to right, rgba(249, 245, 245, 0.9) 1px, transparent 1px), linear-gradient(rgba(249, 245, 245, 0.9) 1px, transparent 1px);background-size: 17.33px 17.33px;">'
    
    header = f'<section style="text-align: center;margin-bottom: 20px;"><span leaf=""><img class="rich_pages wxw-img" data-ratio="0.425" data-w="960" style="width: 100%;border-radius: 8px;height: auto !important;" data-type="jpeg" data-src="{header_url}" />&nbsp;</span></section>'
    
    entries = []
    for i, (num, text) in enumerate(body_quotes):
        num_str = f"{i+1:02d}"
        lines = break_lines(text)
        lines_html = ""
        for j, line in enumerate(lines):
            lines_html += f'<span leaf="">&nbsp;{line}&nbsp;</span>'
            if j < len(lines) - 1:
                lines_html += "<br />"
        
        if i % 2 == 0:
            entry = f'<section style="margin: 30px 0;padding: 15px 20px;border-left: 3px solid rgb(180, 140, 140);text-align: left;"><p style="font-size: 14px;color: rgb(90, 90, 90);line-height: 2;letter-spacing: 1px;margin: 0;"><span style="font-size: 12px;color: rgb(180, 140, 140);font-weight: bold;"><span leaf="">{num_str}</span></span><br />{lines_html}</p></section>'
        else:
            entry = f'<section style="margin: 30px 0;padding: 15px 20px;border-right: 3px solid rgb(180, 140, 140);text-align: right;"><p style="font-size: 14px;color: rgb(90, 90, 90);line-height: 2;letter-spacing: 1px;margin: 0;"><span style="font-size: 12px;color: rgb(180, 140, 140);font-weight: bold;"><span leaf="">{num_str}</span></span><br />{lines_html}</p></section>'
        entries.append(entry)
    
    sig = f'<section style="text-align: center;margin-top: 25px;"><p style="font-size: 11px;color: rgb(180, 140, 140);letter-spacing: 3px;"><span leaf="">{signature}</span></p></section>'
    
    end_img_type = "png" if end_img_url.endswith("=png") or "wx_fmt=png" in end_img_url else "jpeg"
    end_img = f'<section style="text-align: center;margin-top: 15px;margin-bottom: 10px;"><span leaf=""><img class="rich_pages wxw-img" data-ratio="0.425" data-w="960" style="width: 100%;border-radius: 8px;height: auto !important;" data-type="{end_img_type}" data-src="{end_img_url}" />&nbsp;</span></section>'
    
    hidden = '<p style="display: none;"><mp-style-type data-value="3"></mp-style-type></p>'
    
    return container + header + "".join(entries) + sig + end_img + "</section>" + hidden

# === CDP Helper ===
async def make_cdp_helpers(ws):
    mid = 100
    async def send_cdp(method, params=None, wait=True):
        nonlocal mid; mid += 1
        msg = {"id": mid, "method": method}
        if params: msg["params"] = params
        await ws.send(json.dumps(msg))
        if not wait: return None
        while True:
            resp = json.loads(await ws.recv())
            if resp.get('id') == mid: return resp
    
    async def eval_js(expr):
        resp = await send_cdp("Runtime.evaluate", {"expression": expr})
        return resp.get('result',{}).get('result',{}).get('value',None) if resp else None
    
    return send_cdp, eval_js

async def main():
    # 1. Parse quotes and select
    quotes = parse_quotes()
    used = parse_usage_log()
    used_img_names = parse_used_images()
    
    print(f"语录总数: {len(quotes)}, 已用: {len(used)}, 已用图片: {len(used_img_names)}")
    
    selected_body = []
    for num, text in sorted(quotes.items()):
        if num in used or len(text) > 80:
            continue
        if any(kw in text for kw in ['奋斗','民族','国家','华章','砥砺','正道','五岳','青年一代','征途']):
            continue
        selected_body.append((num, text))
        if len(selected_body) == 5:
            break
    
    selected_nums = set(n for n, _ in selected_body)
    title_text = None
    title_num = None
    for num, text in sorted(quotes.items()):
        if num in used or num in selected_nums:
            continue
        cn = len(re.sub(r'[^\u4e00-\u9fff]', '', text))
        if 8 <= cn <= 20:
            title_text = text
            title_num = num
            break
    
    print(f"Body: {[(n,t[:30]) for n,t in selected_body]}")
    print(f"Title(#{title_num}): {title_text}")
    
    # 2. Connect CDP
    tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json").read())
    ws_url = [t for t in tabs if t['type'] == 'page'][0]['webSocketDebuggerUrl']
    
    async with websockets.connect(ws_url, max_size=10*1024*1024) as ws:
        send_cdp, eval_js = await make_cdp_helpers(ws)
        
        # 3. Navigate to home
        print("1. Navigate to home...")
        await eval_js("window.location.href = 'https://mp.weixin.qq.com/'")
        await asyncio.sleep(8)
        
        text = str(await eval_js("document.body?.innerText?.substring(0, 100) || ''") or '')
        if '重新登录' in text:
            print("  Session expired, clicking login recovery...")
            await eval_js("""(() => { const links = document.querySelectorAll('a'); for(const a of links){ if(a.textContent.trim()==='登录'){a.click();return 'ok';} } return 'no'; })()""")
            await asyncio.sleep(8)
            text = str(await eval_js("document.body?.innerText?.substring(0, 100) || ''") or '')
            if '重新登录' in text:
                print("  ⚠️ Login recovery failed — need QR scan!")
                return
        
        # 4. Fetch material library end image (with auto-pagination)
        print("2. Fetching end image from material library...")
        await eval_js("""(() => { const links = document.querySelectorAll('a'); for(const a of links){ if(a.textContent.includes('素材库')){a.click();return 'ok';} } return 'no'; })()""")
        await asyncio.sleep(8)
        
        mat_result = await eval_js("""(() => { const data = window.wx?.cgiData?.data?.file_item; if(!data) return 'no data'; return JSON.stringify(data.map(item => ({name: item.name, cdn_url: item.cdn_url}))); })()""")
        
        end_img_url = ""
        end_img_name = ""
        page = 1
        
        try:
            images = json.loads(mat_result) if mat_result and 'no data' not in str(mat_result) else []
            unused = [img for img in images if img['name'] not in used_img_names]
            
            if not unused:
                print("   Page 1 all used, navigating to page 2...")
                await eval_js("window.location.href = 'https://mp.weixin.qq.com/'")
                await asyncio.sleep(8)
                await eval_js("""(() => { const links = document.querySelectorAll('a'); for(const a of links){ if(a.textContent.includes('素材库')){a.click();return 'ok';} } return 'no'; })()""")
                await asyncio.sleep(8)
                await eval_js("""(() => { const url = new URL(window.location.href); url.searchParams.set('begin', '20'); window.location.href = url.toString(); return 'ok'; })()""")
                await asyncio.sleep(8)
                mat_result2 = await eval_js("""(() => { const data = window.wx?.cgiData?.data?.file_item; if(!data) return 'no data'; return JSON.stringify(data.map(item => ({name: item.name, cdn_url: item.cdn_url}))); })()""")
                images2 = json.loads(mat_result2) if mat_result2 and 'no data' not in str(mat_result2) else []
                unused = [img for img in images2 if img['name'] not in used_img_names]
                page = 2
                if not unused and images2:
                    print("   Page 2 all used too, using first available from page 2")
                    unused = images2
            
            if unused:
                end_img_url = unused[0]['cdn_url'].replace('&', '&')
                end_img_name = unused[0]['name']
                print(f"   End image (page {page}): {end_img_name}")
            else:
                print("   ⚠️ No images available!")
        except Exception as e:
            print(f"   Material library error: {e}")
        
        # 5. Build HTML
        bodyHTML = build_v2_html(selected_body, end_img_url)
        b64 = base64.b64encode(bodyHTML.encode('utf-8')).decode('ascii')
        title_b64 = base64.b64encode(title_text.encode('utf-8')).decode('ascii')
        print(f"3. HTML built ({len(bodyHTML)} chars)")
        
        # 6. Navigate back to home, open editor
        print("4. Opening editor...")
        await eval_js("window.location.href = 'https://mp.weixin.qq.com/'")
        await asyncio.sleep(8)
        
        await eval_js("window.open = function(url) { window.location.href = url; return window; }; 'ok'")
        await eval_js("""(() => { const btns = document.querySelectorAll('.new-creation__menu-title'); for(const btn of btns){ if(btn.textContent.trim()==='文章'){btn.click();return 'ok';} } return 'no'; })()""")
        await asyncio.sleep(15)
        
        pm = int(await eval_js("document.querySelectorAll('.ProseMirror').length") or 0)
        print(f"5. PM count: {pm}")
        if pm < 2:
            print("ERROR: Editor not loaded!")
            return
        
        # 7. Fill body
        print("6. Filling body...")
        fill_js = ("(() => {" "function b64ToUtf8(b64){" "try{return decodeURIComponent(escape(atob(b64)));}" "catch(e){return atob(b64);}" "}" f"const html=b64ToUtf8('{b64}');" "const pm=document.querySelectorAll('.ProseMirror')[1];" "if(pm){pm.innerHTML=html;pm.dispatchEvent(new Event('input',{bubbles:true}));return 'filled,imgs:'+pm.querySelectorAll('img').length;}" "return 'no editor';" "})()")
        result = await eval_js(fill_js)
        print(f"   Body: {result}")
        
        # 8. Fill title
        print("7. Setting title...")
        title_js = f"""(() => {{ function b64ToUtf8(b64){{ try{{return decodeURIComponent(escape(atob(b64)));}}catch(e){{return atob(b64);}} }} const tText=b64ToUtf8('{title_b64}'); const t=document.querySelector('#title'); if(!t)return 'no title'; t.focus();t.value=tText; t.dispatchEvent(new InputEvent('input',{{bubbles:true,inputType:'insertText',data:tText}})); t.dispatchEvent(new Event('change',{{bubbles:true}})); const pm0=document.querySelectorAll('.ProseMirror')[0]; if(pm0){{pm0.focus();pm0.innerText=tText;pm0.dispatchEvent(new InputEvent('input',{{bubbles:true,inputType:'insertText'}}));}} return 'title:'+t.value; }})()"""
        result = await eval_js(title_js)
        print(f"   Title: {result}")
        
        # 9. Author
        await eval_js(f"""(() => {{ const a=document.querySelector('#author'); if(!a)return 'no'; a.value='{AUTHOR}'; a.dispatchEvent(new Event('input',{{bubbles:true}})); a.dispatchEvent(new Event('change',{{bubbles:true}})); return 'ok'; }})()""")
        print("8. Author: 慕风")
        
        await asyncio.sleep(3)
        
        # 10. Set cover
        print("9. Setting cover...")
        await eval_js("""(() => { const area = document.querySelector('#js_cover_area'); if(area){area.click();return 'ok';} return 'no'; })()""")
        await asyncio.sleep(1)
        
        await eval_js("""(() => { for (const el of document.querySelectorAll('a, span, div')) { if (el.textContent.trim() === '从正文选择' && getComputedStyle(el).display !== 'none') { el.click(); return 'ok'; } } return 'no'; })()""")
        await asyncio.sleep(3)
        
        await eval_js("""(() => { const imgs = document.querySelectorAll('.appmsg_content_img.cover'); if(imgs.length>=2){imgs[1].click();return 'img[1]';} if(imgs.length>=1){imgs[0].click();return 'img[0]';} return 'no'; })()""")
        await asyncio.sleep(1)
        
        await eval_js("""(() => { const d = Array.from(document.querySelectorAll('.weui-desktop-dialog')).find(x => x.innerText.includes('从正文插入')); if(d){ const n = d.querySelector('.weui-desktop-btn_primary'); if(n){n.click();return 'ok';} } return 'no'; })()""")
        await asyncio.sleep(2)
        
        await eval_js("""(() => { const d = Array.from(document.querySelectorAll('.weui-desktop-dialog')).find(x => x.innerText.includes('编辑封面')); if(d){ const ok = d.querySelector('.weui-desktop-btn_primary'); if(ok){ok.click();return 'ok';} } return 'no'; })()""")
        await asyncio.sleep(2)
        
        cover = await eval_js("""(() => { const p = document.querySelector('.js_cover_preview_new'); if(p){ const bg = getComputedStyle(p).backgroundImage; return bg !== 'none' && bg !== '' ? 'COVER OK' : 'NO COVER'; } return 'no preview'; })()""")
        print(f"   Cover: {cover}")
        
        # 11. Save draft
        print("10. Saving draft...")
        btn_pos_str = await eval_js("""(() => { const btns = document.querySelectorAll('button'); for(const b of btns){ if(b.textContent.trim()==='保存为草稿'){ const r = b.getBoundingClientRect(); return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2}); } } return '{}'; })()""")
        try:
            btn_pos = json.loads(btn_pos_str or '{}')
            if 'x' in btn_pos:
                await send_cdp("Input.dispatchMouseEvent", {"type":"mousePressed","x":btn_pos['x'],"y":btn_pos['y'],"button":"left","clickCount":1})
                await asyncio.sleep(0.2)
                await send_cdp("Input.dispatchMouseEvent", {"type":"mouseReleased","x":btn_pos['x'],"y":btn_pos['y'],"button":"left","clickCount":1})
                await asyncio.sleep(5)
        except:
            await eval_js("""(() => { const btns = document.querySelectorAll('button'); for(const b of btns){ if(b.textContent.trim()==='保存为草稿'){b.click();return 'ok';} } return 'no'; })()""")
            await asyncio.sleep(5)
        
        save_text = str(await eval_js("document.body?.innerText?.substring(0, 300) || ''") or '')
        if '手动保存' in save_text:
            print("✅ SAVE VERIFIED!")
        else:
            print(f"Save: {save_text[:200]}")
        
        # ===== 新增步骤：从草稿箱发表 + 勾选原创 =====
        print("11. Navigating to draft box for publishing...")
        await eval_js("window.location.href = 'https://mp.weixin.qq.com/'")
        await asyncio.sleep(8)
        
        # Click 草稿箱 sidebar link
        await eval_js("""(() => { const links = document.querySelectorAll('a'); for(const a of links){ if(a.textContent.includes('草稿')){a.click();return 'ok';} } return 'no'; })()""")
        await asyncio.sleep(8)
        
        # Click 发表 button on the first publishable draft
        # First hover over the card to reveal the button, then click it
        print("12. Clicking 发表 button on draft card...")
        
        # Use CDP mouse: hover over the first card area, then click 发表
        card_pos = await eval_js("""(() => {
            const card = document.querySelector('.publish_card_container');
            if (!card) return '{}';
            const r = card.getBoundingClientRect();
            return JSON.stringify({x: r.x + r.width/2, y: r.y + 30});
        })()""")
        cp = json.loads(card_pos or '{}')
        
        if 'x' in cp:
            # Hover to reveal the 发表 button
            await send_cdp('Input.dispatchMouseEvent', {'type':'mouseMoved','x':cp['x'],'y':cp['y']})
            await asyncio.sleep(2)
        
        # Click the publish_enable_button
        btn_pos2 = await eval_js("""(() => {
            const btn = document.querySelector('.publish_enable_button');
            if (!btn) return '{}';
            const r = btn.getBoundingClientRect();
            return JSON.stringify({x: r.x + r.width/2, y: r.y + r.height/2});
        })()""")
        bp2 = json.loads(btn_pos2 or '{}')
        
        if 'x' in bp2:
            await send_cdp('Input.dispatchMouseEvent', {'type':'mouseMoved','x':bp2['x'],'y':bp2['y']})
            await asyncio.sleep(0.3)
            await send_cdp('Input.dispatchMouseEvent', {'type':'mousePressed','x':bp2['x'],'y':bp2['y'],'button':'left','clickCount':1})
            await asyncio.sleep(0.1)
            await send_cdp('Input.dispatchMouseEvent', {'type':'mouseReleased','x':bp2['x'],'y':bp2['y'],'button':'left','clickCount':1})
            await asyncio.sleep(8)
        
        # 13. In the publish dialog: 勾选原创
        print("13. Checking 声明原创 checkbox...")
        
        # Find the 声明原创 checkbox and click it
        # The dialog structure from investigation:
        # - Dialog contains: 发表 / 群发通知 / 定时发表 / 声明原创 section
        # - 声明原创 may need to wait for 原创校验 (10s timeout)
        original_result = await eval_js("""(() => {
            // Look for 声明原创 checkbox/label in visible dialog
            const dialogs = document.querySelectorAll('.weui-desktop-dialog');
            for (const d of dialogs) {
                if (getComputedStyle(d).display === 'none') continue;
                const text = d.innerText || '';
                if (text.includes('声明原创')) {
                    // Find checkbox input or label within this dialog
                    const checkboxes = d.querySelectorAll('input[type="checkbox"], .weui-desktop-checkbox, [class*="checkbox"], [class*="original"]');
                    for (const cb of checkboxes) {
                        if (cb.click) { cb.click(); return 'clicked: ' + cb.tagName + ' ' + cb.className?.substring(0,50); }
                    }
                    // Try finding label that contains "原创"
                    const labels = d.querySelectorAll('label, span, div');
                    for (const l of labels) {
                        const lt = l.textContent?.trim() || '';
                        if ((lt === '声明原创' || lt === '原创') && l.click) {
                            l.click();
                            return 'clicked label: ' + l.tagName + ' ' + l.className?.substring(0,50);
                        }
                    }
                    return 'found dialog but no checkbox: ' + text.substring(0, 200);
                }
            }
            return 'no 声明原创 dialog found';
        })()""")
        print(f"   Original checkbox: {original_result}")
        
        # Wait for 原创校验 (may take up to 10s)
        await asyncio.sleep(12)
        
        # Check if 原创校验 succeeded or timed out
        original_status = await eval_js("""(() => {
            const dialogs = document.querySelectorAll('.weui-desktop-dialog');
            for (const d of dialogs) {
                if (getComputedStyle(d).display === 'none') continue;
                const text = d.innerText || '';
                if (text.includes('原创')) {
                    return text.substring(0, 300);
                }
            }
            return 'no dialog with 原创 keyword';
        })()""")
        print(f"   Original status: {str(original_status)[:200]}")
        
        # If 原创校验超时, click 继续群发
        if '超时' in str(original_status):
            print("   原创校验超时, clicking 继续群发...")
            await eval_js("""(() => {
                const dialogs = document.querySelectorAll('.weui-desktop-dialog');
                for (const d of dialogs) {
                    if (getComputedStyle(d).display === 'none') continue;
                    const text = d.innerText || '';
                    if (text.includes('原创校验超时')) {
                        const btns = d.querySelectorAll('button, .weui-desktop-btn');
                        for (const b of btns) {
                            if (b.textContent.trim().includes('继续群发')) { b.click(); return 'ok'; }
                        }
                    }
                }
                return 'no';
            })()""")
            await asyncio.sleep(3)
        
        # 14. Click 发表/继续发表 button in the publish dialog
        print("14. Clicking 发表/继续发表 button...")
        
        # Find the publish confirm button in dialog
        publish_result = await eval_js("""(() => {
            const dialogs = document.querySelectorAll('.weui-desktop-dialog');
            for (const d of dialogs) {
                if (getComputedStyle(d).display === 'none') continue;
                const text = d.innerText || '';
                // Look for the main publish dialog (contains 发表, 群发通知)
                if (text.includes('群发通知') || text.includes('继续发表') || text.includes('发表')) {
                    // Try clicking 继续发表 button first
                    const allBtns = d.querySelectorAll('button, .weui-desktop-btn, a');
                    for (const b of allBtns) {
                        const bt = b.textContent.trim();
                        if (bt === '继续发表' || bt === '发表' || bt === '继续群发') {
                            const r = b.getBoundingClientRect();
                            return JSON.stringify({action:'click', text: bt, x: r.x + r.width/2, y: r.y + r.height/2});
                        }
                    }
                    return 'dialog found but no publish button: ' + text.substring(0, 200);
                }
            }
            return 'no publish dialog';
        })()""")
        print(f"   Publish button: {publish_result}")
        
        pub = json.loads(publish_result) if isinstance(publish_result, str) and publish_result.startswith('{') else {}
        if 'x' in pub:
            await send_cdp("Input.dispatchMouseEvent", {"type":"mousePressed","x":pub['x'],"y":pub['y'],"button":"left","clickCount":1})
            await asyncio.sleep(0.1)
            await send_cdp("Input.dispatchMouseEvent", {"type":"mouseReleased","x":pub['x'],"y":pub['y'],"button":"left","clickCount":1})
            await asyncio.sleep(5)
        elif pub.get('action') == 'click':
            pass  # Already clicked via JS
        
        # 15. Verify publish
        page_text = str(await eval_js("document.body?.innerText?.substring(0, 500) || ''") or '')
        if '发表成功' in page_text or '已发表' in page_text:
            print("✅ PUBLISH VERIFIED!")
        else:
            print(f"Publish result page: {page_text[:300]}")
        
        # 16. Update usage_log.txt and used_images.md
        print("15. Updating records...")
        quote_nums = ",".join(f"#{n}" for n, _ in selected_body)
        with open(USAGE_LOG, "a") as f:
            f.write("\n")
            for n, t in selected_body:
                f.write(f"#{n}: {t}\n")
            if title_num:
                f.write(f"#{title_num}: {title_text}\n")
        
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        with open(USED_IMAGES, "a") as f:
            f.write(f"| {end_img_name} | {today} | 长文(已发表) | {quote_nums} |\n")
        print(f"   Records updated ({quote_nums})")
        
        # 17. Screenshot
        print("16. Taking screenshot...")
        mid = 999
        await ws.send(json.dumps({"id": mid, "method": "Page.captureScreenshot", "params": {"format": "png", "quality": 90}}))
        while True:
            resp = json.loads(await ws.recv())
            if resp.get('id') == mid:
                img_data = resp.get('result', {}).get('data', '')
                if img_data:
                    with open("/tmp/wechat_long_article.png", "wb") as f:
                        f.write(base64.b64decode(img_data))
                    print(f"   Screenshot saved ({len(base64.b64decode(img_data))} bytes)")
                break
        
        # Summary
        print(f"\n=== SUMMARY ===")
        print(f"Title: {title_text}")
        for i, (n, t) in enumerate(selected_body):
            print(f"  {i+1:02d}. #{n}: {t[:40]}")
        print(f"End image: {end_img_name}")
        print(f"Cover: {cover}")

if __name__ == "__main__":
    asyncio.run(main())
