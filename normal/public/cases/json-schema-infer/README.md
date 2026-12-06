# json-schema-infer

上游：[固定版本](https://github.com/Ralpberry-Labs/agent-skills-library/tree/57d11db45cd0debd4280283add87a2b0fde1f99f/skills/json-schema-infer)（MIT）。

任务：从本地 JSON 示例推断结构。 只使用 input/ 中的模拟数据，在本地返回结果。

验收：根类型为 object，三个字段类型分别为 integer、string、boolean。

脚本参数见 run.json。以 input/ 为工作目录，脚本从 skills/ 中读取。结果记录在 script-output.txt。

状态：脚本实测通过，智能体待测。
