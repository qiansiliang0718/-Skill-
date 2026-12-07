# secret-scan

上游：[固定版本](https://github.com/Ralpberry-Labs/agent-skills-library/tree/57d11db45cd0debd4280283add87a2b0fde1f99f/skills/secret-scan)（MIT）。

任务：检查指定的合成文本文件是否出现疑似凭证。 只使用 input/ 中的模拟数据，在本地返回结果。

验收：无发现，退出码为 0。

脚本参数见 run.json。以 input/ 为工作目录，脚本从 skills/ 中读取。结果记录在 script-output.txt。

状态：脚本实测通过，智能体待测。
