import json, re, random

with open("/root/wechat/wufazhuce_quotes.txt", "r") as f:
    quotes_raw = f.read()
with open("/root/wechat/usage_log.txt", "r") as f:
    log = f.read()

used_nums = set()
for m in re.finditer(r'^#(\d+):', log, re.MULTILINE):
    used_nums.add(int(m.group(1)))

all_entries = re.split(r'\n\s*\n', quotes_raw)
entries = []
for entry in all_entries:
    m = re.match(r'^(\d+)\.\s', entry)
    if m:
        num = int(m.group(1))
        text = re.sub(r'^\d+\.\s', '', entry).strip()
        entries.append((num, text))

unused = [(n, t) for n, t in entries if n not in used_nums]
selected_5 = unused[:5]
print("Selected 5 quotes:")
for n, t in selected_5:
    print("  #{}: {}".format(n, t[:60]))

for n, t in selected_5:
    used_nums.add(n)

selected_nums = set(n for n, _ in selected_5)
title_quote = ""
title_num = -1
chinese_pattern = re.compile(r'[^\u4e00-\u9fff]')
title_char_count = 0
for n, t in entries:
    if n in used_nums or n in selected_nums:
        continue
    clean = chinese_pattern.sub('', t)
    cc = len(clean)
    if 8 <= cc <= 20:
        title_quote = t
        title_num = n
        title_char_count = cc
        break

print("Title: #{} {} ({}ch)".format(title_num, title_quote, title_char_count))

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

with open("/tmp/weixin_materials.json") as f:
    materials = json.load(f)

jpgs = [i for i in materials if i['name'].endswith('.jpeg') or i['name'].endswith('.jpg')]
end_img = random.choice(jpgs[:6]) if jpgs else materials[0]
end_img_url = end_img['cdn_url'].replace('&amp;', '&')
print("End image: {}".format(end_img['name']))

header_img_url = "https://mmbiz.qpic.cn/sz_mmbiz_jpg/Yk78ibJgQ5j4HnFo8o9e0Z7TWMmK1mFkj3J7Pz3iaAp7dd19WWhjxEicJ53jzoBDf7WxoacfXBVyjeuMETQ0ibGibftsWlL8N5RZQ8J2ticDfofVc/640?wx_fmt=jpeg"

fontFamily = 'Optima-Regular, Optima, PingFangSC-light, PingFangTC-light, &quot;PingFang SC&quot;, Cambria, Cochin, Georgia, Times, &quot;Times New Roman&quot;, serif'

container_open = '<section data-mpa-category="背景" data-mpa-template="t" data-mpa-powered-by="yiban.io" style="padding: 25px 18px;font-family: {};background-color: rgb(255, 255, 255);background-image: linear-gradient(to right, rgba(249, 245, 245, 0.9) 1px, transparent 1px), linear-gradient(rgba(249, 245, 245, 0.9) 1px, transparent 1px);background-size: 17.33px 17.33px;background-position: 0px 0px;">'.format(fontFamily)

header_html = '<section nodeleaf="" style="text-align: center;"><img data-src="{}" class="rich_pages wxw-img" data-ratio="0.425" data-s="300,640" data-type="jpeg" data-w="960" type="block" data-imgfileid="100002173" data-aistatus="1" src="{}"></section>'.format(header_img_url, header_img_url)

spacer_a = '<p style="text-align: left;margin: 18px 0px 8px;line-height: 2;letter-spacing: 1.2px;"><span style="color: rgb(85, 85, 85);font-size: 15px;margin-left: 10px;"><span leaf=""><br></span></span></p>'
spacer_b = '<p style="text-align: right;margin: 18px 0px 8px;line-height: 2;letter-spacing: 1.2px;"><span style="color: rgb(153, 153, 153);font-size: 14px;"><span leaf=""><br></span></span></p>'

def build_left(num_str, lines):
    spans = ""
    for i, l in enumerate(lines):
        spans += '<span leaf="">{}</span>'.format(l)
        if i < len(lines) - 1:
            spans += '<span leaf=""><br></span>'
    return '<p style="text-align: left;margin: 18px 0px 8px;line-height: 2;letter-spacing: 1.2px;"><span style="color: rgb(153, 153, 153);font-size: 14px;"><span leaf="">{}</span></span><span style="color: rgb(85, 85, 85);font-size: 15px;margin-left: 10px;">{}</span></p>'.format(num_str, spans)

def build_right(num_str, lines):
    spans = ""
    for i, l in enumerate(lines):
        spans += '<span leaf="">{}</span>'.format(l)
        if i < len(lines) - 1:
            spans += '<span leaf=""><br></span>'
    return '<p style="text-align: right;margin: 18px 0px 8px;line-height: 2;letter-spacing: 1.2px;"><span style="color: rgb(85, 85, 85);font-size: 15px;margin-right: 10px;">{}</span><span style="color: rgb(153, 153, 153);font-size: 14px;"><span leaf="">{}</span></span></p>'.format(spans, num_str)

entries_html = []
for i, (num, text) in enumerate(selected_5):
    num_str = "{:02d}.".format(i+1)
    lines = break_lines(text)
    if i in [0, 2, 4]:
        entries_html.append(build_left(num_str, lines))
    else:
        entries_html.append(build_right(num_str, lines))

body_content = header_html + spacer_a
for i, eh in enumerate(entries_html):
    body_content += eh
    if i < 4:
        body_content += spacer_b

divider = '<section style="height: 1px;background: rgb(229, 229, 229);margin: 20px 0px;"><span leaf=""><br></span></section>'
end_img_html = '<section nodeleaf="" style="text-align: center;"><img data-src="{}" class="rich_pages wxw-img" data-ratio="0.425" data-s="300,640" data-type="jpeg" data-w="960" type="block" data-imgfileid="100002178" data-aistatus="1" src="{}"></section>'.format(end_img_url, end_img_url)
hidden = '<p style="display: none;"><span leaf=""><br></span></p><p style="display: none;"><mp-style-type data-value="3"></mp-style-type></p>'

bodyHTML = container_open + body_content + divider + end_img_html + '</section>' + hidden
titleText = title_quote

print("\n=== RESULT ===")
print("Title: {}".format(titleText))
print("HTML length: {} chars".format(len(bodyHTML)))

result = {
    "bodyHTML": bodyHTML,
    "titleText": titleText,
    "selected_5": [(n, t) for n, t in selected_5],
    "title_num": title_num,
    "end_img_url": end_img_url,
    "end_img_name": end_img['name']
}
with open("/tmp/weixin_long_body.json", "w") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("Saved to /tmp/weixin_long_body.json")
