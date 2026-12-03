# Spellbook Skills

<p align="center">
  <img src="./assets/banner.png" alt="Spellbook Skills - reusable skills, hooks, TDD workflows, and parallel review workflows for daily engineering" width="100%">
</p>

<p align="center">
  <a href="./LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/license-MIT-c99a43"></a>
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-c65c54">
  <img alt="Antigravity plugin" src="https://img.shields.io/badge/Antigravity-plugin-4285F4">
  <img alt="Codex plugin" src="https://img.shields.io/badge/Codex-plugin-16a394">
  <img alt="GitHub Copilot CLI plugin" src="https://img.shields.io/badge/GitHub%20Copilot%20CLI-plugin-5578ff">
  <img alt="Pi package" src="https://img.shields.io/badge/Pi-package-6366F1">
  <img alt="Skills 10" src="https://img.shields.io/badge/skills-10-111820">
</p>

面向日常工作流的个人技能仓库，提供 Claude Code、Google Antigravity、GitHub Copilot CLI、Codex 插件与 Pi package 配置。

[English README](./README.md)

## 概览

Spellbook Skills 是一组面向日常开发工作流的 Agent 技能集合，涵盖测试驱动开发、git worktree、并行代码审查清理、API 查询、DDD 架构指导等方面。此外还提供 **Project Context** 规则注入能力，在各支持平台上为 Agent 注入框架无关的 `.project_context/` 项目记忆库约定（详见下方 [Project Context Hook](#project-context-hook项目记忆库) 一节）。

<p align="center">
  <img src="./assets/workflow.png" alt="Spellbook Skills workflow coverage across TDD loops, git flow, review loops, YApi docs, Java DDD, Project Context Hook, and AGENTS.md" width="100%">
</p>

## 依赖

- Claude Code v1.0.33+
- Google Antigravity（`agy` CLI 或 Antigravity App，用于 Antigravity 插件、skill 与常驻规则）
- GitHub Copilot CLI（用于 Copilot 插件与 skill）
- Codex CLI（用于 Codex 插件与 skill）
- Pi CLI（用于 Pi package、skill 与 extension）

## 安装到 Claude Code

Claude Code 交互命令：

```
/plugin marketplace add yyykf/spellbook-skills
/plugin install spellbook-skills@spellbook-marketplace
/reload-plugins
```

终端命令：

```bash
claude plugin marketplace add yyykf/spellbook-skills
claude plugin install spellbook-skills@spellbook-marketplace --scope user
```

市场名称是 `spellbook-marketplace`，由 `.claude-plugin/marketplace.json` 声明。

## 安装到 Antigravity

一条命令直接从 GitHub 安装：

```bash
agy plugin install https://github.com/yyykf/spellbook-skills
```

或在本地仓库目录校验并安装：

```bash
agy plugin validate .
agy plugin install .
agy plugin list
```

> 提示：如果本机开启了 Git `core.fsmonitor`，`agy plugin install .` 复制目录时可能会因 `.git/fsmonitor--daemon.ipc` socket 文件报错。先用 `git archive` 导出不含 `.git/` 的干净目录再安装（如 `mkdir -p /tmp/spellbook-skills && git archive HEAD | tar -x -C /tmp/spellbook-skills && agy plugin install /tmp/spellbook-skills`），或直接使用上方 GitHub URL 安装即可。

Antigravity 会读取 `.antigravity-plugin/plugin.json`，自动加载全部共享 `skills/` 以及 `rules/AGENTS.md`（常驻 `.project_context/` 项目记忆库约定，天然抗 `/compact` 且子代理自动继承）。

> 注：在这个多平台仓库上跑 `agy plugin validate .` 时，会提示两条针对根目录 `AGENTS.md`（仓库维护指南）与 `hooks/hooks.json`（Claude/Codex 钩子配置）的预期 warning，它们被 Antigravity 刻意忽略，不影响安装与运行。

## 安装到 GitHub Copilot CLI

GitHub Copilot CLI 可以直接安装同一个远程 marketplace，并复用 `.claude-plugin/plugin.json` 加载 `skills/`。

```bash
copilot plugin marketplace add yyykf/spellbook-skills
copilot plugin install spellbook-skills@spellbook-marketplace
```

后续更新：

```bash
copilot plugin marketplace update spellbook-marketplace
copilot plugin update spellbook-skills@spellbook-marketplace
```

## 安装到 Codex

安装 Codex 插件市场和插件：

```bash
codex plugin marketplace add yyykf/spellbook-skills
codex plugin add spellbook-skills@spellbook-marketplace
```

无需再额外安装独立的 agent role：`simplify` 直接结合 `skills/simplify/references/` 下的内联审查清单调用 Codex 内置 `spawn_agent`。

## 安装到 Pi

一条命令安装整个 package（skills + Project Context extension）：

```bash
pi install git:github.com/yyykf/spellbook-skills
```

本地 checkout 也可以直接安装本地路径（不复制，git pull 后自动跟随）：

```bash
pi install /path/to/spellbook-skills
```

Pi 会加载 `package.json` 的 `pi` manifest 中声明的 `skills/` 目录与 `extensions/pi/project-context.ts` extension。后者会在会话启动与 compact 后注入 `.project_context/` 项目记忆库约定（详见下方 [Project Context Hook](#project-context-hook项目记忆库) 一节）。

如果你之前在 `~/.pi/agent/settings.json` 的 `skills` 数组里手动指向过本仓库的本地 checkout，安装 package 后可以移除该条目。无需额外安装独立 Pi reviewer agents：`simplify` 直接使用内联清单配合内置子代理完成审查。

## 使用

安装后按宿主约定调用技能（如 Claude Code 使用带插件命名空间的 `/spellbook-skills:<skill-name>`，Antigravity 使用 `/<skill-name>`）：

```
/spellbook-skills:<skill-name>
```

## 技能列表

| Skill | 说明 |
| --- | --- |
| `using-git-worktrees-lite` | 从当前分支创建 worktree，仅构建/编译校验（不跑测试） |
| `finishing-a-development-branch-lite` | 以构建/编译为完成门槛，按选项合并/PR/保留/丢弃并清理 worktree |
| `reviewing-gitlab-mr-comments` | 使用 glab 查看 GitLab MR 评论，汇总反馈并给出清单或计划后再执行 |
| `yapi-skill` | 免服务读写 YApi：搜索接口、获取接口详情，并从 OpenAPI 契约同步（upsert）单个接口文档（Python 标准库脚本直连，默认 dry-run） |
| `simplify` | 四维并行审查变更代码（复用性、质量、效率、修复深度），通过内联审查清单直接调度各平台内置子代理执行，并自动修复发现的问题 |
| `ddd-best-practices` | DDD 架构最佳实践（Java/Spring Boot）— 分层决策、领域建模、代码模板、测试策略、审查清单与 MVC 渐进迁移 |
| `test-driven-development` | 测试驱动开发：红-绿-重构纪律 + Kent Beck 的 Tidy First（结构/行为改动分离）与 Canon 测试清单；语言无关主体，附 Java/TS/Python/Go/Rust 各语言专属注意事项 |
| `git-commit` | 基于真实 diff 准备 Git 提交：先读仓库规范，判断是否需要原子拆分，运行轻量校验，并生成 Conventional Commit；emoji 仅在 `--emoji` 时放到 `type(scope):` 之后 |
| `git-merge-request` | 一键提交 + 推送 + 创建合并请求，自动识别 GitHub / GitLab 远端，优先使用仓库内 PR/MR 模板 |
| `agents-md-improver` | 维护简洁的 AGENTS.md 项目指令：审计现有指令、沉淀会话经验，并将有价值的 CLAUDE.md 规则迁移为共享 Agent 指令 |

## Project Context Hook（项目记忆库）

**可选**的项目记忆库规则注入能力，在主会话和子代理中注入框架无关的 `.project_context/` 约定。它是增强能力，并非使用插件 skills 的必需步骤。

- **Claude Code**：启用插件即自动通过 `hooks/hooks.json` 生效，子代理启动也会注入，无需安装。
- **Antigravity**：启用插件即自动通过 `rules/AGENTS.md` 生效（常驻规则，天然抗 `/compact` 且子代理自动继承），无需额外安装或配置 hook。
- **Codex 0.137.0+**：启用插件后自动加载插件内 `hooks/hooks.json`，子代理启动也会注入；首次需在 Codex 中跑一次 `/hooks` 信任该 hook。
- **Pi**：随 package 自带 —— `extensions/pi/project-context.ts` extension 会在会话启动与 compact 后注入规则，主会话与子代理会话都生效；执行 `pi install` 即可，无需额外安装。
- **Copilot / 旧 Codex fallback**：安装脚本默认只写 Copilot personal instructions；旧 Codex 或明确需要 `~/.codex/hooks.json` 固定安装时，显式选择 fallback target。无需 clone 仓库：

  ```bash
  script="$(mktemp)"
  trap 'rm -f "$script"' EXIT
  curl -fsSLo "$script" https://raw.githubusercontent.com/yyykf/spellbook-skills/main/scripts/install-project-context-hook.sh
  bash "$script" install                                      # Copilot（默认）
  bash "$script" install --target auto                        # 自动判断旧 Codex fallback
  bash "$script" install --target codex-fallback              # 旧 Codex fallback
  ```

  Windows 改用 `install-project-context-hook.ps1` 安装脚本（见下方完整指引）。若已 clone 仓库，也可跑 `python3 hooks/install.py install`；旧 Codex fallback 可先试 `python3 hooks/install.py install --target auto`，确认旧版本或明确固定写入时用 `--target codex-fallback`。走 Codex fallback 安装后同样需启动 Codex 跑一次 `/hooks` 信任该 hook。

完整指引（安装 / 卸载、各平台差异、设计说明）见 [docs/project-context-hook.zh-CN.md](./docs/project-context-hook.zh-CN.md)。

## 路线图

- 逐步补充更多成熟的工作流技能

## 许可证

MIT，详见 [LICENSE](./LICENSE)。

## 贡献

欢迎提交 Issue 与 PR，请保持修改范围小而明确。

## 致谢

- 本仓库参考并改写了 [superpowers](https://github.com/obra/superpowers) 的技能与流程设计，在此致谢。
- `ddd-best-practices` 技能的设计灵感与实践经验来自 [xfg-ddd-skills](https://github.com/fuzhengwei/xfg-ddd-skills)，特此致谢。
- `agents-md-improver` 技能参考了 Anthropic 的 [claude-md-management](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-md-management)，并适配为面向 AGENTS.md 兼容编码 Agent 的通用指令维护流程。
- `test-driven-development` 技能在 [superpowers](https://github.com/obra/superpowers) 的 TDD 技能基础上，融入 Kent Beck 的 Tidy First 与 Canon TDD（出自其 *Augmented Coding: Beyond the Vibes* 与 *Canon TDD* 文章），在此一并致谢。
