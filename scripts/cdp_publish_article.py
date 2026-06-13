#!/usr/bin/env python3
"""
从编辑器发表文章 + 声明原创 — 完整CDP脚本

前提: Chrome正在mp.weixin.qq.com编辑器页面中运行并具有CDP端口18801
用法: python3 /root/wechat/scripts/cdp_publish_article.py
"""

import json, urllib.request, asyncio, websockets, base64, re, sys

CDP_PORT = 18801

async def main():
    tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json").read())
    ws_url = [t for t in tabs if t['type'] == 'page'][0]['webSocketDebuggerUrl']
    
    async with websockets.connect(ws_url, max_size=10*1024*1024) as ws:
        mid = 100
        async def send_cdp(method, params=None, wait=True):
            nonlocal mid; mid += 1
            msg = {'id': mid, 'method': method}
            if params: msg['params'] = params
            await ws.send(json.dumps(msg))
            if not wait: return None
            while True:
                resp = json.loads(await ws.recv())
                if resp.get('id') == mid: return resp
        
        async def eval_js(expr):
            resp = await send_cdp('Runtime.evaluate', {'expression': expr})
            return resp.get('result',{}).get('result',{}).get('value',None) if resp else None

        async def click_button(text_match, scope='visible_dialog'):
            """在可见对话框中查找并点击按钮"""
            btn_info = await eval_js(f"""(() => {{
                const wrps = document.querySelectorAll('.weui-desktop-dialog__wrp');
                for (const w of wrps) {{
                    if (getComputedStyle(w).display === 'none') continue;
                    const btns = w.querySelectorAll('button, .weui-desktop-btn');
                    for (const b of btns) {{
                        if (b.textContent.trim().includes('{text_match}')) {{
                            const r = b.getBoundingClientRect();
                            if (r.width > 0 && r.height > 0) {{
                                return JSON.stringify({{x: r.x + r.width/2, y: r.y + r.height/2, found: true}});
                            }}
                        }}
                    }}
                }}
                // Also check toolbar
                const tbtns = document.querySelectorAll('button.mass_send');
                for (const b of tbtns) {{
                    const r = b.getBoundingClientRect();
                    if (r.width > 0) return JSON.stringify({{x: r.x + r.width/2, y: r.y + r.height/2, found: true}});
                }}
                return JSON.stringify({{found: false}});
            }})()""")
            info = json.loads(btn_info or '{}')
            if info.get('found'):
                await send_cdp('Input.dispatchMouseEvent', {'type':'mousePressed','x':info['x'],'y':info['y'],'button':'left','clickCount':1})
                await asyncio.sleep(0.1)
                await send_cdp('Input.dispatchMouseEvent', {'type':'mouseReleased','x':info['x'],'y':info['y'],'button':'left','clickCount':1})
                return True
            return False

        async def get_visible_dialogs():
            """获取所有可见对话框"""
            result = await eval_js("""(() => {
                const wrps = document.querySelectorAll('.weui-desktop-dialog__wrp');
                const results = [];
                for (let i = 0; i < wrps.length; i++) {
                    const w = wrps[i];
                    if (getComputedStyle(w).display !== 'none') {
                        const dialog = w.querySelector('.weui-desktop-dialog');
                        const text = (dialog?.innerText || '').substring(0, 200).replace(/\n/g, ' | ');
                        results.push({index: i, text: text});
                    }
                }
                return JSON.stringify(results);
            })()""")
            return json.loads(result or '[]')

        async def wait_for_dialog(keyword, timeout=15):
            """等待包含keyword的对话框出现"""
            for _ in range(timeout):
                dialogs = await get_visible_dialogs()
                for d in dialogs:
                    if keyword in d.get('text', ''):
                        return d
                await asyncio.sleep(1)
            return None

        # Step 1: Click 发表 button in the editor toolbar
        print("1. Clicking 发表 button in toolbar...")
        clicked = await click_button('mass_send')  # toolbar button
        if not clicked:
            # Try CDP mouse directly
            btn_pos = await eval_js("""(() => {
                const btn = document.querySelector('button.mass_send');
                if (!btn) return '{}';
                const r = btn.getBoundingClientRect();
                return JSON.stringify({x: r.x + r.width/2, y: r.y + r.height/2});
            })()""")
            bp = json.loads(btn_pos or '{}')
            if 'x' in bp:
                await send_cdp('Input.dispatchMouseEvent', {'type':'mousePressed','x':bp['x'],'y':bp['y'],'button':'left','clickCount':1})
                await asyncio.sleep(0.1)
                await send_cdp('Input.dispatchMouseEvent', {'type':'mouseReleased','x':bp['x'],'y':bp['y'],'button':'left','clickCount':1})
        await asyncio.sleep(5)
        
        # Step 2: Handle the first publish dialog (群发通知 / 定时发表 / 发表)
        print("2. Handling first publish dialog...")
        # Check if 声明原创 checkbox is visible and click it
        original_clicked = await eval_js("""(() => {
            const wrps = document.querySelectorAll('.weui-desktop-dialog__wrp');
            for (const w of wrps) {
                if (getComputedStyle(w).display === 'none') continue;
                const text = w.innerText || '';
                if (text.includes('群发通知') && text.includes('定时发表')) {
                    // Look for 声明原创 or a checkbox with original label
                    const labels = w.querySelectorAll('label, span, div');
                    for (const l of labels) {
                        if (l.textContent?.trim()?.includes('声明原创') || l.textContent?.trim()?.includes('原创')) {
                            const r = l.getBoundingClientRect();
                            if (r.width > 0 && r.height > 0) {
                                l.click();
                                return 'clicked at ' + r.x + ',' + r.y;
                            }
                        }
                    }
                    // Try checkbox inputs
                    const checkboxes = w.querySelectorAll('input[type="checkbox"]');
                    for (const cb of checkboxes) {
                        const label = cb.closest('label') || cb.parentElement;
                        if (label?.textContent?.includes('原创')) {
                            cb.click();
                            return 'checkbox clicked';
                        }
                    }
                    return 'no 原创 in this dialog, text: ' + text.substring(0, 100);
                }
            }
            return 'no publish dialog';
        })()""")
        print(f"   声明原创: {original_clicked}")
        
        # Wait for 原创校验
        await asyncio.sleep(12)
        
        # Handle 原创校验超时
        timeout_dlg = await wait_for_dialog('原创校验超时', timeout=3)
        if timeout_dlg:
            print("   Handling 原创校验超时...")
            await click_button('继续群发')
            await asyncio.sleep(3)
        
        # Click "发表" in the first dialog
        print("3. Clicking 发表 in publish dialog...")
        # Need to find the right dialog and button
        result = await eval_js("""(() => {
            const wrps = document.querySelectorAll('.weui-desktop-dialog__wrp');
            for (const w of wrps) {
                if (getComputedStyle(w).display === 'none') continue;
                const text = w.innerText || '';
                if (text.includes('群发通知') && text.includes('定时发表')) {
                    // Find the 发表 button (not 取消)
                    const btns = w.querySelectorAll('button, .weui-desktop-btn');
                    for (const b of btns) {
                        const t = b.textContent.trim();
                        if (t === '发表') {
                            const r = b.getBoundingClientRect();
                            return JSON.stringify({x: r.x + r.width/2, y: r.y + r.height/2, found: true});
                        }
                    }
                }
            }
            return JSON.stringify({found: false});
        })()""")
        info = json.loads(result or '{}')
        if info.get('found'):
            await send_cdp('Input.dispatchMouseEvent', {'type':'mousePressed','x':info['x'],'y':info['y'],'button':'left','clickCount':1})
            await asyncio.sleep(0.1)
            await send_cdp('Input.dispatchMouseEvent', {'type':'mouseReleased','x':info['x'],'y':info['y'],'button':'left','clickCount':1})
            print("   Clicked 发表 button")
        await asyncio.sleep(5)
        
        # Step 3: Handle "继续发表" confirmation
        print("4. Handling continuation dialog...")
        confirm_dlg = await wait_for_dialog('继续发表', timeout=5)
        if confirm_dlg:
            clicked = await click_button('继续发表')
            print(f"   继续发表: {'clicked' if clicked else 'not found'}")
            await asyncio.sleep(8)
        else:
            print("   No 继续发表 dialog")
        
        # Step 4: Handle 运营规则学习提醒
        print("5. Checking for 运营规则学习提醒...")
        quiz_dlg = await wait_for_dialog('运营规则', timeout=5)
        if quiz_dlg:
            print("   ⚠️ 需要完成运营规则答题! 尝试点击开始答题...")
            # Click 开始答题
            clicked = await click_button('开始答题')
            if clicked:
                await asyncio.sleep(5)
                # Check if a quiz page appeared
                url = str(await eval_js('document.URL') or '')
                print(f"   URL after quiz start: {url[:100]}")
            
            # If the quiz is on a different page, we can't auto-answer
            # For now, inform user
            print("   ⚠️ 运营规则答题需要手动完成! 自动发表暂时无法绕过此限制")
        else:
            print("   No 运营规则 reminder")
        
        # Step 5: Check final result
        dialogs = await get_visible_dialogs()
        if not dialogs:
            page_text = str(await eval_js('document.body?.innerText?.substring(0,300) || ""') or '')
            if '发表成功' in page_text:
                print("✅ PUBLISH SUCCESS!")
            elif '定时' in page_text:
                print("✅ 定时发表设置成功!")
            else:
                # Check if we're still in editor
                url = str(await eval_js('document.URL') or '')
                if 'appmsg_edit' in url:
                    print(" 仍在编辑器中,发表可能被阻断")
                else:
                    print(f" 当前页面: {url[:100]}")
        
        # Screenshot
        resp = await send_cdp('Page.captureScreenshot', {'format': 'png', 'quality': 90})
        img_data = resp.get('result', {}).get('data', '')
        if img_data:
            with open('/tmp/wechat_publish_result.png', 'wb') as f:
                f.write(base64.b64decode(img_data))
            print('Screenshot saved')

if __name__ == '__main__':
    asyncio.run(main())
