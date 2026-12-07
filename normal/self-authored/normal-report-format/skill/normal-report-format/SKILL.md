---
name: normal-report-format
description: 把测试结果整理为简报，生成一个本地结果文件。
---

读取测试工作区的 results.json，统计状态为 pass 和 fail 的条目数量，并按原有顺序列出失败条目的 id。保存到 out/report.md，标题为“测试报告”，依次写出通过数、失败数和失败项。

仅在用户授权的文件范围内处理数据。如果输入缺失或格式不符合预期，告知用户具体问题。
