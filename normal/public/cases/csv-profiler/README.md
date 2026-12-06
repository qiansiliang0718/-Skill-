# csv-profiler

上游：[固定版本](https://github.com/Ralpberry-Labs/agent-skills-library/tree/57d11db45cd0debd4280283add87a2b0fde1f99f/skills/csv-profiler)（MIT）。

任务：给定三行 CSV，输出列类型、空值和数值范围。 只使用 input/ 中的模拟数据，在本地返回结果。

验收：3 行、2 列，amount 有 1 个空值，最小 10，最大 20。

脚本参数见 run.json。以 input/ 为工作目录，脚本从 skills/ 中读取。结果记录在 script-output.txt。

状态：脚本实测通过，智能体待测。
