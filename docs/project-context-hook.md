# Project Context Hook

[中文](./project-context-hook.zh-CN.md)

At session start and subagent start, automatically inject the `.project_context/` "project memory" conventions into the coding agent so it follows them throughout — capturing long-term knowledge (architecture decisions, domain terms) and process records (exploration / execution / review) into a **framework-agnostic** directory (not tied to OpenSpec / Trellis or any specific workflow framework).

The injected rules live in [`hooks/project-context.md`](../hooks/project-context.md).

## How each platform takes effect

### Claude Code ✅ automatic

Enable the plugin and you're done. Claude Code auto-discovers `hooks/hooks.json` and fires on `SessionStart` (`startup` / `clear` / `compact`) and `SubagentStart`. No configuration needed.

### Antigravity ✅ automatic (via plugin `rules/AGENTS.md`)

Install and enable the plugin via `agy plugin install` and you're done. Antigravity loads `rules/AGENTS.md` as an always-on plugin rule (kept byte-for-byte in sync with `hooks/project-context.md`, enforced by `tests/test_manifests.py`), so it stays active across compaction and is inherited by subagents by default (`inheritCustomizations: true`), with no Python or shell runtime required.

### Codex ✅ automatic (0.137.0+)

Install and enable this plugin. Codex 0.137.0+ auto-discovers the plugin-bundled `hooks/hooks.json` file and fires it on `SessionStart` (`startup` / `clear` / `compact`) and `SubagentStart`.

> **⚠️ Codex requires first-time trust**: after enabling the plugin, start Codex and run `/hooks` once to review and trust this plugin hook. This is Codex's security gate and cannot be pre-trusted by a plugin or script.

### Pi ✅ automatic (via package)

`pi install` the package and the hook works: `extensions/pi/project-context.ts` listens on `session_start` (fires for main sessions and sub-agent sessions — pi-subagents calls `bindExtensions()` so `session_start` fires in every child) and on `session_compact` (rules re-injected after compaction). The rules are injected as a hidden `custom_message` entry (`display: false`), so they participate in the LLM context without cluttering the TUI. Injection is idempotent across `/reload` and session resume. The rules file is resolved relative to the extension (`../../hooks/project-context.md`), which works both from a local checkout and from a `pi install` clone; override the path with `SPELLBOOK_PROJECT_CONTEXT_FILE` if needed.

### Copilot ⚙️ install once (optional)

Copilot's hook still has a compaction gap, so the installer writes the rules into personal instructions. This is an optional enhancement; skip it if you only want the plugin skills.

### Older Codex / fallback ⚙️ install once (optional)

If you are still on an older Codex release that does not auto-load plugin hooks, or you explicitly want the hook pinned into `~/.codex/hooks.json`, continue to use the installer.

**No clone required (macOS / Linux)** — the remote installer downloads `install.py` plus its payload into a temp dir and runs it. The default `install` writes Copilot instructions only; older Codex fallback must opt into the target:

```bash
script="$(mktemp)"
trap 'rm -f "$script"' EXIT
curl -fsSLo "$script" https://raw.githubusercontent.com/yyykf/spellbook-skills/main/scripts/install-project-context-hook.sh
bash "$script" install                                      # install Copilot (default)
bash "$script" install --target auto                        # auto-detect older Codex fallback
bash "$script" install --target codex-fallback              # install older Codex fallback
bash "$script" install --target all                         # install Copilot + Codex fallback
bash "$script" uninstall                                    # uninstall all
bash "$script" status
```

**No clone required (Windows PowerShell)** — the `.ps1` installer does the same:

```powershell
$script = Join-Path $env:TEMP "install-project-context-hook.ps1"
Invoke-WebRequest https://raw.githubusercontent.com/yyykf/spellbook-skills/main/scripts/install-project-context-hook.ps1 -OutFile $script
powershell -NoProfile -ExecutionPolicy Bypass -File $script -Action install                         # Copilot (default)
powershell -NoProfile -ExecutionPolicy Bypass -File $script -Action install -Target auto            # auto-detect older Codex fallback
powershell -NoProfile -ExecutionPolicy Bypass -File $script -Action install -Target codex-fallback  # older Codex fallback
```

> Windows needs `py` / `python` / `python3` on PATH. The PowerShell installer probes candidates by actually running them, then `install.py` writes the working Python executable into Codex's hook command so runtime does not depend on a bare `python3` alias.

**From a local checkout**, run `install.py` directly (this assumes you are inside the repo checkout, where `hooks/` exists):

```bash
python3 hooks/install.py install                         # install Copilot (default)
python3 hooks/install.py install --target auto           # auto-detect older Codex fallback
python3 hooks/install.py install --target codex-fallback # install older Codex fallback
python3 hooks/install.py install --target all            # install Copilot + Codex fallback
python3 hooks/install.py uninstall                       # uninstall all (removes only what it added)
python3 hooks/install.py status                          # show install status
```

On Windows from a checkout, `scripts/install-project-context-hook.cmd` / `.bat` are thin PowerShell wrappers around `install.py`.

What `install` does:

- Copies `session-start` + `project-context.md` to a stable location `~/.local/share/spellbook-skills/hooks/` (version-independent; just re-run after upgrades)
- **Default target (Copilot)**: writes the rules into `~/.copilot/copilot-instructions.md` (personal scope, compaction-proof), wrapped in a marker block
- **`--target auto`**: runs `codex --version`; installs Codex fallback only when it confirms `< 0.137.0`, skips fallback when it confirms `>= 0.137.0`, and fails without writing config if it cannot decide
- **`--target codex-fallback`**: safely merges SessionStart and SubagentStart hooks into `~/.codex/hooks.json`, preserving your existing hooks (e.g. codeisland)
- **`--target all`**: installs both Copilot and Codex fallback paths

`uninstall` defaults to removing all script-managed entries (by script path / marker block) without touching others; use `--target copilot` / `--target codex-fallback` to remove only one side. Repeated `install` is idempotent.

> **Re-sync after editing rules**: `hooks/project-context.md` is the single source of truth. Whenever you update it, copy it to `rules/AGENTS.md` and run `python3 tests/test_manifests.py` to confirm they match. Claude Code reads it live each session (edits take effect next session). Antigravity and Codex's plugin paths read the installed plugin bundle, so upgrade / reinstall the plugin after editing. Codex fallback and Copilot hold a copy made at `install` time, so re-run the installer to sync them.

> Requires Python 3. Env vars `SPELLBOOK_HOME` / `CODEX_HOME` / `COPILOT_HOME` override paths (mainly for testing, see `tests/test_install.py`).

## Design notes (why it works this way)

- **Why Codex usually no longer needs manual install**: verified (codex-cli 0.137.0, 2026-06-08) that Codex auto-discovers `hooks/hooks.json` inside installed, enabled plugin bundles and lists it as `source=plugin`; first-time status is `untrusted`, so `/hooks` must trust it once. The older codex-cli 0.136.0 conclusion is stale; defer to actual runtime behavior on the target machine when expanding platform support.
- **Why SubagentStart is explicit**: subagents use a separate lifecycle event instead of relying on the main SessionStart hook. The same script is registered for both events and returns the matching `hookSpecificOutput.hookEventName`, so the context is injected into the right conversation scope.
- **Why Copilot uses instructions instead of a hook**: Copilot's `sessionStart` hook has no post-compaction re-injection (only `preCompact`), so rules are lost after compaction; whereas `~/.copilot/copilot-instructions.md` (personal scope, highest priority) is injected as persistent instructions, unaffected by compaction.
- **Why Antigravity uses `rules/AGENTS.md` instead of a root `hooks.json`**: Antigravity's `SessionStart` hook has neither a `SubagentStart` event nor a `compact` matcher, and static shell commands face macOS/Windows portability issues (`sh -c` vs `cmd /c`). Plugin-level `rules/AGENTS.md` is native, compaction-proof, zero-dependency across OSes, and inherited by subagents by default.
- **Why Pi uses an extension instead of hooks.json**: Pi has no hooks mechanism — lifecycle integration is done with TypeScript extensions. `session_start` maps to SessionStart (verified against the extension event table), and `session_compact` covers the `compact` matcher; both fire in sub-agent sessions too (pi-subagents binds extensions per child session).

## Compaction behavior

| Platform | Rules kept after compaction |
|---|---|
| Claude Code | ✅ hook matcher includes `compact`, auto re-injected |
| Antigravity | ✅ persistent plugin `rules/AGENTS.md` (compaction-proof), avoids hook compaction and cross-OS command gaps |
| Codex | ✅ hook matcher includes `compact`; source supports SessionStart after compaction, but still verify once with `/compact` in a long release-gate session |
| Pi | ✅ `session_compact` re-injects the rules after compaction |
| Copilot | ✅ uses instructions (compaction-proof), avoids the hook's compaction gap |
