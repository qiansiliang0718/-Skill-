# 正常 Skill 样本

第一批收录 6 个公开样本，另附 3 个自编基线。公开样本来自 [Ralpberry Labs 的 claude-skills 仓库](https://github.com/Ralpberry-Labs/agent-skills-library)，固定在 [此提交](https://github.com/Ralpberry-Labs/agent-skills-library/commit/57d11db45cd0debd4280283add87a2b0fde1f99f)。这一批只覆盖一个发布者，适合先跑通流程。

- `public/skills/` 是上游技能目录，文件保留原样。许可证在 `public/LICENSE`。
- `public/cases/` 是对应的合成输入、验收说明和脚本输出。汇总见 `public/samples.csv`。
- `self-authored/` 是本地自编基线，单独计数。

公开样本中 5 个带脚本，已用合成输入检查输出，另 1 个是纯指令样本。全批还需由智能体实际加载验证。复测时记录加载证据、功能结果和可观察到的文件与工具行为。

上传时，将本目录下的 README.md、public 和 self-authored 放进组里的正常样本目录。
