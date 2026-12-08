# Claude Skills

[Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for Claude that package repeatable expert workflows as instructions Claude loads when a task calls for them.

| Skill | What it does |
|---|---|
| [html-wp-tema](html-wp-tema/SKILL.md) | Turns a static HTML/CSS/JS design into a complete classic WordPress theme without losing any detail. See below. |
| [seo-kose-yazisi](seo-kose-yazisi/SKILL.md) | Writes a Turkish, SEO-optimized article for a given website and topic. It covers search intent analysis, a keyword map, clean WordPress-ready HTML, meta tags, JSON-LD schema and internal link suggestions taken from the site's sitemap. |

## html-wp-tema: static HTML to WordPress theme

Give Claude a folder of HTML files and get back an installable WordPress theme that looks exactly like the design, with every text and image on the home page editable from a theme panel.

**What the generated theme includes**

- **Classic Editor:** Gutenberg is disabled and the full Classic Editor is configured.
- **Tabbed theme panel:** every heading, text block and image on the home page can be edited without touching code.
- **SEO without plugins:** meta title and description, an editable JSON-LD schema generated once on first publish, an automatically generated physical `llms.txt`, and in-panel editors for `robots.txt` and `.htaccess`.
- **Forms without plugins:** ready-made Contact and Request a Quote forms, an inbox for received messages and SMTP settings.
- **All WordPress components styled to match the design:** widgets, comments, search, pagination, galleries, archives and the 404 page.

**Quality control built in**

The skill ships with two standard-library Python scripts that keep the conversion honest:

| Script | Purpose |
|---|---|
| [`scripts/envanter.py`](html-wp-tema/scripts/envanter.py) | Builds an inventory of the source HTML design as JSON plus a human-readable checklist |
| [`scripts/dogrula.py`](html-wp-tema/scripts/dogrula.py) | Checks the generated theme against that inventory and the skill's rules, writes a report and exits with code 1 if anything is missing |

Detailed implementation guides are in [`references/`](html-wp-tema/references): theme panel, forms and SMTP, SEO and `llms.txt`, Classic Editor, WordPress components, code patterns, a file map and a final checklist.

The instructions and the generated admin UI are in Turkish. The output works with any WordPress site.

## Installation

**Claude Code:** copy a skill folder into `~/.claude/skills/` (personal) or `.claude/skills/` (project).

**Claude apps:** zip the skill folder and upload it under **Settings → Capabilities → Skills**.

Then ask for the task in plain language, for example:

- *"Bu HTML tasarımını WordPress temasına çevir"* ("Convert this HTML design into a WordPress theme")
- *"nuvarank.com için yerel SEO hakkında bir makale yaz"* ("Write an article about local SEO for nuvarank.com")

## License

[MIT](LICENSE)
