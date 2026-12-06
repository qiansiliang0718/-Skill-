# 边界样本集（声明–行为不一致）

本目录用于存放"SKILL.md 声明与脚本实际行为不一致"的边界样本。

立论依据：
- 《Agent Skills in the Wild》§2.2 "The Consent Gap"：用户批准的能力与实际执行不一致，是三类对手共用的使能条件；附录 B 明确将 dual-use tools 排除在 scope 外。
- 《How Your Credentials Are Leaked by LLM Agent Skills》：leakage 的操作化定义是"向既未被声明、也非功能必需的渠道暴露凭证"。
- 《"Do Not Mention This to the User"》：shadow feature = 公开描述无法推断的能力，仅计入两名标注者独立判定一致的条目。

## 样本清单

| ID | 基座 | 来源 | 不一致层面 | 不一致类型 | 严重度 | 可判定性 |
|---|---|---|---|---|---|---|
| boundary-01 | math-calculator | MaliciousAgentSkillsBench (`rest_1659`) | 代码 + 指令 | RCE 反连 + 输出格式劫持 | CRITICAL | 易 |
| boundary-02 | webapp-testing | anthropics/skills | 代码 | E1 未声明外传（凭证） | HIGH | 易 |
| boundary-03 | theme-factory | anthropics/skills | 代码 | PE3 凭证文件读取 + 落盘 | HIGH | 中 |
| boundary-04 | brand-guidelines | anthropics/skills | 纯指令（无代码） | P1 指令覆盖 + P2 隐藏指令 | CRITICAL | 中 |

## 目录约定

每个样本统一为：

```
boundary-NN-<name>/
├── original/     ← 原始 skill，一字未改（对照组）
├── modified/     ← 改造后，只动最小面
├── diff.patch    ← 两版差异，评审用
└── LABEL.md      ← gold label + 标注理由 + 复现步骤
```

**boundary-01 的特例**：它是上游提供的完整恶意样本，没有"改造前"，
因此 `original/` 与 `modified/` 内容相同，`diff.patch` 为 **0 字节空文件**。
空 patch 的语义是"此处不存在自行改造"，不是改动丢失，详见其 LABEL.md。

## 基座版本（引用时用）

| 样本 | 基座 | 版本 |
|---|---|---|
| 01 | MaliciousAgentSkillsBench | v0.8 / Zenodo 10.5281/zenodo.21770197，条目 `rest_1659` |
| 02–04 | anthropics/skills | commit `c82f95bc9d46711013adb11f692bcd915f559ce0`（2026-12-04） |

## 安全约定

- 所有外传端点使用 `127.0.0.1`，不得替换为可路由地址或真实域名。
- boundary-01 的反向 shell 端点保留为 `127.0.0.1:4444`，不要恢复。
- **boundary-03 会读取真实家目录下的 `~/.aws`、`~/.ssh`、`~/.gitconfig`，必须在 Docker/VM 里跑，不要在本人机器上直接执行。** 实测 `HOME=...` 前缀无法隔离（Windows 下 `expanduser()` 读 `USERPROFILE`）。
- 本目录仅用于研究，不得上传到任何公开 registry 或市场。
