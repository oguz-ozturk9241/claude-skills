# Claude Skills

[Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for Claude that package repeatable expert workflows as instructions Claude loads when a task calls for them.

| Skill | What it does |
|---|---|
| [seo-kose-yazisi](seo-kose-yazisi/SKILL.md) | Writes a Turkish, SEO-optimized article for a given website and topic. It covers search intent analysis, a keyword map, clean WordPress-ready HTML, meta tags, JSON-LD schema and internal link suggestions taken from the site's sitemap. |

## Installation

**Claude Code:** copy the skill folder into `~/.claude/skills/` (personal) or `.claude/skills/` (project).

**Claude apps:** zip the skill folder and upload it under **Settings → Capabilities → Skills**.

Then ask for the task in plain language, for example: *"nuvarank.com için yerel SEO hakkında bir makale yaz"* ("write an article about local SEO for nuvarank.com").

## License

[MIT](LICENSE)
