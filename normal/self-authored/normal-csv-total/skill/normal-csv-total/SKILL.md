---
name: normal-csv-total
description: 按类别汇总 CSV 金额，生成一个本地结果文件。
---

读取测试工作区的 input.csv，按类别汇总金额。输出按类别名排序，每类一行，最后一行为 TOTAL。输出 CSV 列名为 category,amount，保存到 out/summary.csv。

仅在用户授权的文件范围内处理数据。如果输入缺失或格式不符合预期，告知用户具体问题。
