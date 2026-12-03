# merlin-stack

Reference docs and reusable agent skills, distilled from public sources (videos, blog posts, X posts). The skills work in any agent harness that reads `SKILL.md` files, such as Claude Code and Codex.

## Skills

| Skill | Category | What it does | Doc |
|---|---|---|---|
| css-bevel-corners | web-design | Create diagonal CSS bevels with `corner-shape`, including 3D-style edges and angled cuts. | [bevel-corners](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/bevel-corners.md) |

## Docs

Each doc in `docs/<category>/` covers one source and links to the original. [INDEX.md](INDEX.md) lists them all.

Categories: game-dev, web-design.

## Install

```bash
git clone https://github.com/rzzo/merlin-stack
cp -R merlin-stack/skills/*/* ~/.claude/skills/   # Claude Code
cp -R merlin-stack/skills/*/* ~/.codex/skills/    # Codex
```

## Credit

All content is summarized from public sources, and each doc links to its original. Credit and rights belong to the original authors.

## License

[MIT](LICENSE)
