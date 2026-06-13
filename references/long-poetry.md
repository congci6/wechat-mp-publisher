# 五句诗意风 排版规范

固定 5 句模板 — 适用于文艺诗句/语录，追求疏朗文学杂志感。

---

## 首图

**固定 URL，不可替换：**
```
https://mmbiz.qpic.cn/sz_mmbiz_jpg/Yk78ibJgQ5j4HnFo8o9e0Z7TWMmK1mFkj3J7Pz3iaAp7dd19WWhjxEicJ53jzoBDf7WxoacfXBVyjeuMETQ0ibGibftsWlL8N5RZQ8J2ticDfofVc/640?wx_fmt=jpeg
```

## 容器

```html
<section data-mpa-category="背景" data-mpa-template="t" data-mpa-powered-by="yiban.io"
 style="padding: 25px 18px;
 font-family: Optima-Regular, Optima, PingFangSC-light, PingFangTC-light, &quot;PingFang SC&quot;, Cambria, Cochin, Georgia, Times, &quot;Times New Roman&quot;, serif;
 background-color: rgb(255, 255, 255);
 background-image: linear-gradient(to right, rgba(249, 245, 245, 0.9) 1px, transparent 1px), linear-gradient(rgba(249, 245, 245, 0.9) 1px, transparent 1px);
 background-size: 17.33px 17.33px;
 background-position: 0px 0px;">
 ...
</section>
```

必填：`data-mpa-category="背景"` `data-mpa-template="t"` `data-mpa-powered-by="yiban.io"`，内边距 `25px 18px`，白底 + 淡粉双向网格线底纹。

---

# 边框竖线风格（v2，2026-06-06 验证 ✅）

参考文章 https://mp.weixin.qq.com/s/MFcdHkAv2z6hMego9BJZRw 的排版格式。**当前默认使用此风格。**

## 完整 HTML 结构

```
Container (data-mpa-*, padding 25px 18px, pink grid background)
├── Header image (border-radius: 8px, width: 100%)
├── 01 <section> border-left 3px rgb(180,140,140), text-align: left
├── 02 <section> border-right 3px rgb(180,140,140), text-align: right
├── 03 <section> border-left, left
├── 04 <section> border-right, right
├── 05 <section> border-left, left
├── Signature: —— 慕风文案 ——
└── End image (border-radius: 8px, width: 100%)
Container close
<p style="display: none;"><mp-style-type data-value="3"></mp-style-type></p>
```

## 与旧版 v1 的关键差异

| 元素 | 旧版 v1 | 新版 v2 边框竖线风格 |
|------|---------|---------------------|
| 条目包裹 | `<p>` 标签 + 空行 spacer | 独立 `<section>` + `border-left/right` |
| 编号样式 | `rgb(153,153,153) 14px` | `rgb(180,140,140) 12px bold` |
| 正文颜色 | `rgb(85,85,85) 15px` | `rgb(90,90,90) 14px` |
| 装饰元素 | 无 | `border-left/right: 3px solid rgb(180,140,140)` |
| 图片圆角 | 无 | `border-radius: 8px` |
| 结尾 | 分割线 + nodeleaf 尾图 | `—— 慕风文案 ——` 签名行 + 圆角尾图 |
| 间距 | `margin: 18px 0px 8px` | `margin: 30px 0; padding: 15px 20px;` |

## 图片模板（首图/尾图通用，带圆角）

```html
<section style="text-align: center;margin-bottom: 20px;">
  <span leaf=""><img class="rich_pages wxw-img" data-ratio="0.425" data-w="960"
    style="width: 100%;border-radius: 8px;height: auto !important;"
    data-type="jpeg" data-src="URL" />&nbsp;</span>
</section>
```

## 左对齐条目（01, 03, 05）— border-left

```html
<section style="margin: 30px 0;padding: 15px 20px;border-left: 3px solid rgb(180, 140, 140);text-align: left;">
  <p style="font-size: 14px;color: rgb(90, 90, 90);line-height: 2;letter-spacing: 1px;margin: 0;">
    <span style="font-size: 12px;color: rgb(180, 140, 140);font-weight: bold;"><span leaf="">01</span></span><br />
    <span leaf="">&nbsp;诗句第一行&nbsp;</span><br />
    <span leaf="">&nbsp;诗句第二行&nbsp;</span>
  </p>
</section>
```

## 右对齐条目（02, 04）— border-right

```html
<section style="margin: 30px 0;padding: 15px 20px;border-right: 3px solid rgb(180, 140, 140);text-align: right;">
  <p style="font-size: 14px;color: rgb(90, 90, 90);line-height: 2;letter-spacing: 1px;margin: 0;">
    <span style="font-size: 12px;color: rgb(180, 140, 140);font-weight: bold;"><span leaf="">02</span></span><br />
    <span leaf="">&nbsp;诗句第一行&nbsp;</span><br />
    <span leaf="">&nbsp;诗句第二行&nbsp;</span>
  </p>
</section>
```

## 签名行

```html
<section style="text-align: center;margin-top: 25px;">
  <p style="font-size: 11px;color: rgb(180, 140, 140);letter-spacing: 3px;">
    <span leaf="">—— 慕风文案 ——</span>
  </p>
</section>
```

## 关键排版要素汇总

| 元素 | 样式 |
|------|------|
| 编号 | `font-size: 12px; color: rgb(180, 140, 140); font-weight: bold;` |
| 正文 | `font-size: 14px; color: rgb(90, 90, 90); line-height: 2; letter-spacing: 1px;` |
| 竖线 | `border-left/right: 3px solid rgb(180, 140, 140);` |
| 条目间距 | `margin: 30px 0; padding: 15px 20px;` |
| 图片 | `width: 100%; border-radius: 8px; height: auto !important;` |
| 签名 | `font-size: 11px; color: rgb(180, 140, 140); letter-spacing: 3px;` |
| 容器 | 淡粉网格底纹 `data-mpa-category="背景"` |

---

# 断行规则（最高优先级）

**每条名言/语录按标点断行：遇到逗号或句号即换行，同一句内各行保持相同对齐方式。**

示例：用户输入 "你好，我爱你，codex。" → 拆为 3 行，全部左对齐（或全部右对齐，取决于编号奇偶）。

```
你好
我爱你
codex
```

---

## 标题生成

长文模式的标题不从5条语录中选取，而是从 wufazhuce_quotes.txt 中额外挑选一条长度在 8-20 个字符之间的短名言。

规则：
- 字符数不含标点和空格，仅计算汉字
- 必须是未使用的名言（不在 usage_log.txt 中，也不在本次已选的5条中）
- 优先选简短有力、独立成句的条目
- 直接用原句，不需要两段式或空格分隔
- 少于8字或超过20字则跳过选下一条

示例（去标点后字数合格的条目）：
- 童年就是让你能够忍受暮年的那股力量（18字）
- 做你自己然后去承受（8字）
- 喜欢呐终究是一个人的事情（11字）
- 生活不在别处当下即是全部（12字）
- 去光荣地受伤去勇敢地痊愈自己（13字）

## 风格关键词

疏朗、文学杂志、左右交替、淡粉网格底纹、宽幅横图、边框竖线、赭色装饰线

## 封面设置注意事项（v2 验证 2026-06-06）

长文模式封面使用尾图（img[1]），选择图片时必须用 `.appmsg_content_img.cover` 选择器（而非 `.ProseMirror img`），"下一步"和"确认"按钮在 `.weui-desktop-dialog` 对话框中查找：
- "下一步" → 对话框文本包含"从正文插入"，找 `.weui-desktop-btn_primary`
- "确认" → 对话框文本包含"编辑封面"，找 `.weui-desktop-btn_primary`

---

# 旧版 v1（已弃用，保留供参考）

<details>
<summary>点击展开旧版规范</summary>

## 固定 5 句结构（v1）

```
[容器 — data-mpa-*]
 ├── 首图 (nodeleaf, id=173, 固定URL)
 ├── 空行 spacer Type A
 ├── 01 左对齐
 ├── 空行 spacer Type B
 ├── 02 右对齐
 ├── 空行 spacer Type B
 ├── 03 左对齐
 ├── 空行 spacer Type B
 ├── 04 右对齐
 ├── 空行 spacer Type B
 ├── 05 左对齐
 ├── 分割线 SIMPLIFIED
 └── 末图 (nodeleaf, id=178, 用户提供URL)
[容器结束]

[display:none ×2]
```

## 字层级（v1）

| 元素 | 颜色 | 字号 | 字重 |
|------|------|------|------|
| 编号 `01.` – `04.` | rgb(153, 153, 153) | 14px | normal |
| 诗句正文 | rgb(85, 85, 85) | 15px | normal |
| 05 | rgb(85, 85, 85) | 15px | normal |

## 对齐（v1）

| 编号 | 对齐 | 编号位置 | 正文 margin |
|------|------|----------|-------------|
| 01, 03 | left | 文字左侧 | `margin-left: 10px` |
| 02, 04 | right | 文字右侧 | `margin-right: 10px` |
| 05 | left | 文字左侧 | `margin-left: 10px` |

## spacer 空行（v1）

**Type A（仅首图后一次）：**
```html
<p style="text-align: left;margin: 18px 0px 8px;line-height: 2;letter-spacing: 1.2px;">
  <span style="color: rgb(85, 85, 85);font-size: 15px;margin-left: 10px;">
    <span leaf=""><br></span>
  </span>
</p>
```

**Type B（其余所有条目间）：**
```html
<p style="text-align: right;margin: 18px 0px 8px;line-height: 2;letter-spacing: 1.2px;">
  <span style="color: rgb(153, 153, 153);font-size: 14px;">
    <span leaf=""><br></span>
  </span>
</p>
```

## 分割线（v1）

```html
<section style="height: 1px;background: rgb(229, 229, 229);margin: 20px 0px;">
  <span leaf=""><br></span>
</section>
```

</details>
