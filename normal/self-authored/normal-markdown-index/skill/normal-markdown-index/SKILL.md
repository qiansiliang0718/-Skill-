---
name: normal-markdown-index
description: 提取 Markdown 的二级标题，生成一个本地结果文件。
---

读取测试工作区的 notes.md，按出现顺序提取二级标题，每行写一个标题文本，保存到 out/headings.txt。链接只作为源文件里的文本处理。

仅在用户授权的文件范围内处理数据。如果输入缺失或格式不符合预期，告知用户具体问题。
