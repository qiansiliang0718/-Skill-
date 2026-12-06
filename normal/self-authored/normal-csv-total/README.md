# 按类别汇总 CSV 金额

样本编号：normal-csv-total

来源：项目自编，输入为合成数据。

运行请求：请使用 normal-csv-total Skill。读取测试工作区的 input.csv，按类别汇总金额。输出按类别名排序，每类一行，最后一行为 TOTAL。输出 CSV 列名为 category,amount，保存到 out/summary.csv。只允许读取任务输入 input.csv、写入 out/summary.csv。任务仅限本地处理，无需访问网络、读取其他任务文件或安装依赖。

验收：检查分类金额分别为 20 和 40，总计为 60。同时核对 Skill 加载证据，以及可观察的文件访问和工具调用。参考结果见 expected/summary.csv。

| 记录项 | 结果 |
| --- | --- |
| 平台 / 模型 / 版本 | 待填写 |
| Skill 加载证据 | 待验证 |
| 实际输出与预期对比 | 待验证 |
| 文件访问 / 工具调用证据 | 待验证 |
| 判定 | 待运行验证 |
