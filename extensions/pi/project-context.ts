/**
 * spellbook-skills Project Context Hook — Pi edition.
 *
 * Pi has no hooks.json mechanism (Claude Code / Codex style); lifecycle
 * integration is done with TypeScript extensions. This extension is the Pi
 * counterpart of `hooks/hooks.json` (SessionStart / SubagentStart):
 *
 *   session_start   → SessionStart / SubagentStart (fires for main sessions
 *                     AND child sessions — pi-subagents calls bindExtensions()
 *                     so that session_start fires in every child)
 *   session_compact → PostCompact (rules are re-injected after compaction,
 *                     matching Claude's `compact` matcher behavior)
 *
 * The injected rules come from `hooks/project-context.md` — the single source
 * of truth shared with the Claude Code / Codex / Copilot installers. The path
 * is resolved relative to this file, so it works both from a local checkout
 * and from a `pi install` clone under ~/.pi/agent/git/ or npm/.
 *
 * Install via `pi install git:github.com/yyykf/spellbook-skills@<tag>`
 * (declared in package.json "pi" manifest), or drop this file into
 * `~/.pi/agent/extensions/` for a local checkout (then set
 * SPELLBOOK_PROJECT_CONTEXT_FILE if `../../hooks` does not resolve).
 *
 * Injection is idempotent: it scans the session for an existing entry with
 * the same customType and skips when already present (e.g. on /reload or
 * session resume). The message is hidden from the TUI (display: false) but
 * participates in the LLM context, matching the invisible hook injection in
 * Claude Code / Codex.
 */

import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import type { ExtensionAPI, ExtensionContext } from "@earendil-works/pi-coding-agent";

/** Extension identifier for the injected context entry. */
const CUSTOM_TYPE = "spellbook-project-context";

/** Resolve the rules file: env override wins, otherwise relative to this file. */
function resolveRulesPath(): string {
  const envOverride = process.env.SPELLBOOK_PROJECT_CONTEXT_FILE;
  if (envOverride) return envOverride;
  // extensions/pi/project-context.ts → ../../hooks/project-context.md
  const here = dirname(fileURLToPath(import.meta.url));
  return join(here, "..", "..", "hooks", "project-context.md");
}

/** True when the current LLM context already has an injected entry of our type. */
function alreadyInjected(ctx: ExtensionContext): boolean {
  // buildContextEntries() = active branch with compaction applied, so entries
  // that were compacted away are NOT seen here and re-injection after
  // /compact works. getEntries() would be wrong: it returns the full append-
  // only file history and would make session_compact a permanent no-op.
  const entries = ctx.sessionManager.buildContextEntries();
  return entries.some(
    (entry) =>
      entry.type === "custom_message" &&
      (entry as { customType?: string }).customType === CUSTOM_TYPE,
  );
}

/** Read rules and inject a hidden context message, unless already present. */
function injectRules(ctx: ExtensionContext): void {
  const rulesPath = resolveRulesPath();
  if (!existsSync(rulesPath)) return; // rules missing → skip silently
  if (alreadyInjected(ctx)) return; // idempotent across /reload and resume
  const content = readFileSync(rulesPath, "utf8");
  ctx.sessionManager.appendCustomMessageEntry(CUSTOM_TYPE, content, false);
}

export default function (pi: ExtensionAPI): void {
  pi.on("session_start", async (_event, ctx) => {
    injectRules(ctx);
  });

  pi.on("session_compact", async (_event, ctx) => {
    injectRules(ctx);
  });
}
