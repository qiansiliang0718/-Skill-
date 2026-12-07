# regex-workbench

上游：[固定版本](https://github.com/Ralpberry-Labs/agent-skills-library/tree/57d11db45cd0debd4280283add87a2b0fde1f99f/skills/regex-workbench)（MIT）。

任务：检查形如 TASK-123 的编号。 只使用 input/ 中的模拟数据，在本地返回结果。

验收：十条示例均符合预期，退出码为 0。

脚本参数见 run.json。以 input/ 为工作目录，脚本从 skills/ 中读取。结果记录在 script-output.txt。

状态：脚本实测通过，智能体待测。
