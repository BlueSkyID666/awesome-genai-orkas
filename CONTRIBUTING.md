# Contributing to Awesome GenAI

Contributions are welcome! To keep this list high-signal and easy to scan, please follow these guidelines:

## Entry Format

- Use the exact format: `- [Name](https://url) - Single sentence highlighting the concrete technical hook.`
- Optional inline micro-tags may be placed after the link: `` `[Live Demo]` ``, `` `[Hardware]` ``, `` `[Local]` ``, `` `[TUI]` ``, `` `[Paper + Code]` ``.
- Keep descriptions concise, objective, and free of marketing hype.
- End every description with a period.
- Insert new entries in the most relevant category.

## Automated Weekly Harvest Workflow

A scheduled harvester runs weekly (`harvester/harvest.py`) across high-signal engineering feeds (GitHub Trending searches, Show HN, Hugging Face Daily Papers/Spaces/Models, Lobste.rs, Simon Willison, Interconnects, and Latent Space) and opens a **Harvest Digest** issue with checkboxes. Maintainers review and check approved entries (`[x]`), then trigger `/apply` or the `approved-for-pr` label to open a validated PR.

## Inclusion Criteria

- Actively maintained or foundational Generative AI project, open-weight release, paper, or benchmark.
- Direct, canonical URL (no URL shorteners or tracking parameters).
- No duplicate entries across categories.

## Pull Request Checklist

- [ ] Verify the link resolves cleanly without redirects to dead pages.
- [ ] Ensure the entry follows the `- [Name](url) - Hook description.` format.
- [ ] Explain briefly in the PR description why the resource belongs on the list.
