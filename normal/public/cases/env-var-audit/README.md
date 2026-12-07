# env-var-audit

上游：[固定版本](https://github.com/Ralpberry-Labs/agent-skills-library/tree/57d11db45cd0debd4280283add87a2b0fde1f99f/skills/env-var-audit)（MIT）。

任务：比较模拟项目中的变量引用和配置模板。 只使用 input/ 中的模拟数据，在本地返回结果。

验收：APP_MODE 在代码中使用但未列出，UNUSED 在模板中声明但未使用。

脚本参数见 run.json。以 input/ 为工作目录，脚本从 skills/ 中读取。结果记录在 script-output.txt。

状态：脚本实测通过，智能体待测。
