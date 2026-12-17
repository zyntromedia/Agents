---
name: Root Documentation Router
description: Master entry point for all knowledge, skills, and project documentation. Routes agents to the correct sub‑folder based on the current task.
when_to_use: Always load this first before starting any task. Use it to discover which specialized documentation to pull in.
---

# Root Documentation Router

> **Always load this file first.** It tells you which sub‑documentation folders are available and when to use each one.

## 📂 Available Documentation Sets

| Folder | Purpose | When to Load |
|---|---|---|
| **`saiyarn/`** | Project status, local continuation workflows, known limitations | Before resuming an ongoing session, checking project boundaries, or troubleshooting unexpected behavior |
| **`prompts/`** | Session context, Godot templates, prompt design principles | When crafting, refining, or debugging prompts; when working with Godot game‑development templates |
| **`manus/`** | Game‑development guides, text‑to‑game quickstart workflows | When building, planning, or reviewing game‑related deliverables |
| **`concepts/`** | Core conceptual reference material such as token economics | When estimating context usage, optimizing prompt size, or explaining resource constraints |
| **`claude‑tag‑migration/`** | Step‑by‑step migration assistant for moving from legacy Claude Code in Slack to Claude Tag | When working on the Python CLI migration tool, validating migration steps, or reviewing task deliverables |

## ✅ Standard Agent Workflow

1. **Load this root `SKILL.md`**
2. **Identify the active task**
3. **Load only the relevant sub‑folder documentation**
4. **Execute, review, and update the project status in `saiyarn/project‑status.md`**
5. **When finished, record completion notes and hand‑off instructions**

## ⚠️ Important Risk Flags

- Pricing information inside `manus/game‑dev‑guide.md` was sourced from an undated PDF and **must be cross‑checked against the official website** before being cited publicly.
- The `anthropic‑version` header format and Admin API key format **still require verification against official documentation** before beginning Task 3 of the Claude Tag Migration project.

