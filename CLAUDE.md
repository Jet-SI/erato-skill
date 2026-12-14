# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Erato is a Claude Code skill for professional-grade Mandarin and Cantonese song lyrics writing. Named after the Greek muse of lyric poetry, it supports three creative modes (imitation, creation, original) with quality gates for singability, tone-harmony, and anti-AI patterns.

## Architecture

### Core Components

**SKILL.md** is the source of truth for routing, constraints and delivery. Keep the version in `metadata.version` and summarize user-facing changes in `CHANGELOG.md`.

**references/** contains on-demand craft and format guides. Maintain shared rules in one place. Respect the user's language, form, per-line grid and edit scope before applying craft suggestions. A through-composed song needs no chorus. Keep lyric-writing guidance in Chinese or bilingual form.

**scripts/check_lyrics.py** checks sung line lengths, slot alignment and Cantonese score arithmetic with Python 3's standard library. Keep the input examples in `references/melody-first-mode.md` and the scoring explanation in `references/tone-harmony-scoring.md` synchronized with it. Meter alone never provides pitch.

## Development Workflow

### Testing the Skill

Run from the repository root.

```sh
python3 -B -m unittest discover -s tests -v
git diff --check
```

Use `test-cases.md` for conversation scenarios and `tests/works.md` for blind comparisons. Automated tests cover measurable constraints. Review naturalness, Cantonese readings and singability separately. Keep the comparison lyrics out of normal skill context.

### Modifying Reference Files

When editing reference files:
- Keep them focused and token-efficient (they're loaded on-demand during writing)
- Use concrete examples over abstract principles
- Update `SKILL.md` if you add/remove/rename a reference file

### Adding New Artists

When updating profiles, follow `references/style-extraction.md` and the format in `references/artist-profiles/README.md`. Use six lyrical dimensions plus vocal characteristics for singers. Follow `references/web-search-strategy.md` for unknown artists and songs.

## Installation and Usage

This skill is designed to be symlinked into `~/.claude/skills/erato`:

```bash
ln -s /path/to/erato-skill ~/.claude/skills/erato
```

Trigger phrases (in Chinese):
- 写歌词 / 作词
- 仿写一首歌
- 让某歌手风格唱另一首
- 创作一首XX风格的歌
- 原创一首歌词
- 填词 / 粤语协音 / 局部改词
- 导出 Suno 或 Udio 歌词格式

The skill does NOT trigger for:
- Pure lyrics translation
- Lyrics interpretation/analysis
- Melody/arrangement composition (but DOES accept 填词 — filling words to existing melody)
