# 短文日记风 排版规范

适用于短诗文/独白/手记，追求私密温柔的手写日记感。

---

## 核心规则

1. 从 `wufazhuce_quotes.txt` 中随机选取**一条未使用的完整原文**，按标点自然断行，不固定行数。
2. 尾注标签固定为 **【顶级文案| ...】**（短文案专属）。
3. 标题直接取自尾注的 XXXXX 部分（即 "【顶级文案| XXXXX】" 竖线后、右括号前的完整文字），不做二次加工。
4. **图片在尾注前面**：结构顺序必须为 → 诗句 → 图片 → 尾注。
5. **先上传图片，获取真实 URL，再拼入 HTML 粘贴**——跳过图片库对话框，最可靠。

---

## 图片

从 `E:\文案\image\` 目录下随机选取一张 .jpg。

---

## 容器

```html
<section data-mpa-category="背景" data-mpa-template="t" data-mpa-powered-by="yiban.io"
         style="background-color: rgb(255, 255, 255);
                background-image: linear-gradient(to right, rgba(249, 245, 245, 0.9) 1px, transparent 1px), linear-gradient(rgba(249, 245, 245, 0.9) 1px, transparent 1px);
                background-size: 17.33px 17.33px;
                background-position: 0px 0px;">
  ...
</section>
```

必填：`data-mpa-category="背景"` `data-mpa-template="t"` `data-mpa-powered-by="yiban.io"`。容器**无** padding，白底 + 淡粉网格底纹。

---

## 整体结构（严格顺序）

```
[容器 — data-mpa-*，无padding]
  ① 诗句行 — 按标点断行，一行一个<p>
  ② 图片 — section 包裹 <span leaf=""> + <img>，真实 URL
  ③ 尾注行1 — 右对齐14px，【顶级文案| XXXXX
  ④ 尾注行2 — 右对齐14px，YYYYY】
[容器结束]

[隐藏段落 display:none — mp-style-type]
```

**重要**：图片必须排在第②位，尾注在第③④位。不可颠倒。 第①位前需要空一行。 

---

## 推荐工作流程

1. **先上传图片**：通过 `input[type="file"][name="file"]` 上传，等待 5 秒，然后从 DOM 中抓取 `img.js_insertlocalimg` 的 `src` 属性，这就是真实的 `mmbiz.qpic.cn` URL。
2. **生成 HTML**：将真实 URL 填入图片段落的 `src` 和 `data-src`，拼入完整的 body HTML。
3. **粘贴正文**：用 `page.evaluate` 设置 `querySelectorAll(".ProseMirror")[1].innerHTML`。
4. 跳过图片库对话框——不需要了，图已经在正确位置。

---

## 一、获取原文与断行

从 `E:\文案\wufazhuce_quotes.txt` 中**随机选取一条未使用的完整原文**：

- 跳过 `usage_log.txt` 中已记录的条目编号
- 取完整的一句/一段——按标点自然断行
- 逗号、句号、问号、感叹号、分号、省略号均视为断行点
- 每行一句，独立 `<p>`，不用 `<br>`
- 行数由内容决定，不设上限下限

## 二、正文段落

对齐全居中、行高 1.6、字间距 1px、上下边距 1em。font-family 写在每个 `<p>` 上。

### 三层层级

```
外层span: color:rgb(153,153,153) font-weight:bold font-style:italic
  └ 中层span: leaf=""
       └ 内层span: textstyle="" style="font-style: italic"
            诗句文字
```

### 段落模板

```html
<p style="text-align: center;margin: 1em 0px;font-family: Optima-Regular, Optima, PingFangSC-light, PingFangTC-light, &quot;PingFang SC&quot;, Cambria, Cochin, Georgia, Times, &quot;Times New Roman&quot;, serif;line-height: 1.6;letter-spacing: 1px;">
  <span style="color: rgb(153, 153, 153);font-weight: bold;font-style: italic;">
    <span leaf="">
      <span textstyle="" style="font-style: italic;">诗句内容</span>
    </span>
  </span>
</p>
```

## 三、图片

包裹在 `<span leaf="">` 内部。**先用上传获得的真实 mmbiz URL 替换 PLACEHOLDER_IMAGE_URL**。

```html
<section style="text-align: center;margin: 20px 0px;">
  <span leaf="">
    <img data-src="REAL_MMBIZ_URL"
         class="rich_pages wxw-img"
         data-ratio="0.425" data-type="jpeg" data-w="960"
         style="width: 90%;max-width: 400px;height: auto !important;"
         data-aistatus="1"
         src="REAL_MMBIZ_URL">
  </span>
</section>
```

特点：section 无 `nodeleaf=""`，img 在 `<span leaf="">` 内，宽度 `90%` 最大 `400px`，无 `data-s`/`type="block"`/`data-imgfileid`。

## 四、尾注生成（关键）

**不要机械截断字符**。按以下自然语言规则从原文提取两个诗意短句：

1. 将原文按标点拆分为若干短句。去除引号、括号内容。
2. 从短句中挑选两个**最完整、最有诗意**的作为尾注的两段：
   - 优先选 4-8 字的短句（太短无味，太长臃肿）
   - 第一段通常取第一个有独立意境的短句
   - 第二段取中间或末尾另一个意境相衬的短句
   - 两段应不同，各有独立美感
3. 如果没有合适的两段（原句太短或太长），可适当缩写到 4-8 字，保留核心诗意。

### 示例

| 原文 | 尾注第一段 | 尾注第二段 |
|------|-----------|-----------|
| 桑叶变成蚕丝，花粉变成蜂蜜，吃饭长力气，读书长精神，这是自然界的一条普遍规律。 | 桑叶变成蚕丝 | 读书长精神 |
| 做你自己，然后去承受，你为换取个性而付出的代价。 | 做你自己 | 然后去承受 |
| 是微风，是晚霞，是心跳，是无可替代。 | 是微风，是晚霞 | 是心跳，是无可替代 |
| 我们隐藏起来时感到最舒适，但我们却渴望被人看见。 | 隐藏起来最舒适 | 却渴望被人看见 |
| 灵魂只能独行，陪伴不是把别人拉到你的生活轨迹上 | 灵魂只能独行 | 陪伴是心灵在场 |

尾注 HTML：

```html
<p style="text-align: right;margin: 1em 15px;font-family: Optima-Regular, Optima, PingFangSC-light, PingFangTC-light, &quot;PingFang SC&quot;, Cambria, Cochin, Georgia, Times, &quot;Times New Roman&quot;, serif;line-height: 1.6;">
  <span style="font-size: 14px;">
    <span leaf="">【顶级文案| 第一段短句</span>
  </span>
</p>
<p style="text-align: right;margin: 1em 15px;font-family: Optima-Regular, Optima, PingFangSC-light, PingFangTC-light, &quot;PingFang SC&quot;, Cambria, Cochin, Georgia, Times, &quot;Times New Roman&quot;, serif;line-height: 1.6;">
  <span style="font-size: 14px;">
    <span leaf="">第二段短句】</span>
  </span>
</p>
```

## 五、标题生成

短文模式的标题就是尾注 "【顶级文案| XXXXX】" 中竖线后的那段文字 XXXXX。

尾注两行合读为 "【顶级文案| AAAAA BBBBB】"，标题取完整内容 AAAAA BBBBB。
两段之间用 "   "（3+空格）分隔，对应微信标题的实际渲染。

示例：

| 尾注第一段 | 尾注第二段 | 标题 |
|-----------|-----------|------|
| 桑叶变成蚕丝 | 读书长精神 | 桑叶变成蚕丝   读书长精神 |
| 做你自己 | 然后去承受 | 做你自己   然后去承受 |
| 隐藏起来最舒适 | 却渴望被人看见 | 隐藏起来最舒适   却渴望被人看见 |

不需要额外从 title.md 查找或仿写。

## 六、隐藏结尾

```html
<p style="display: none;">
  <mp-style-type data-value="3"></mp-style-type>
</p>
```

## 七、完整 HTML 拼装模板

```
<section data-mpa-category="背景" data-mpa-template="t" data-mpa-powered-by="yiban.io"
         style="...容器背景样式...">
  [诗句<p> × N]
  [图片 section]     ← 真实 URL，在尾注之前
  [尾注行1 <p>]      ← 【顶级文案| XXXXX
  [尾注行2 <p>]      ← YYYYY】
</section>
<p style="display:none"><mp-style-type data-value="3"></mp-style-type></p>
```

## 风格关键词

温柔、手写日记、居中粗斜、中灰、紧凑、私密、顶级文案
