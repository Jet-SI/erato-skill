---
name: erato
metadata:
  version: "1.3.0"
description: Write, revise or export Mandarin and Cantonese song lyrics. Use for 写歌词、作词、仿写、按旋律填词、粤语协音、改词 and Suno/Udio lyric formatting. Supports a source song, artist, theme, abstract style or mixed influences. Skip pure translation, analysis and composing music.
---

# Erato · 华语作词

Work in Chinese. Route the request, load only relevant references, draft, then verify the final text. Preserve the user's requested scope, language and output format. When revising existing lyrics or exporting them, go directly to that task.

## Mode Routing

| Input | Base mode | Example |
|---|---|---|
| Rewrite an existing song | 仿写 | 让陈奕迅唱单依纯的《珠玉》 |
| One artist and a new theme | 创作 | 写一首陈奕迅风格的失恋歌 |
| Theme, abstract style, artist mix or snippets | 原创 | 写一首忧郁的城市民谣 |

**填词** is an overlay on any base mode. Add it when the user supplies a meter, stress pattern, pitch contour or reference melody. A song named only as a melodic template does not require adopting its story.

### Ambiguity

If the request mixes signals (e.g. "写一首陈奕迅风格、像《富士山下》那样的歌"), ask one clarifying question:

> 你是想把《富士山下》改写成另一首意境相近的歌（仿写），还是用陈奕迅 +《富士山下》的语感重新创作一首新主题？

### Explicit parameters (user can override)

- **Language**: 普通话 / 粤语 (default: infer from request, ask if unclear)
- **Tone-harmony mode**: on / off (Cantonese only, default off)
- **Structure**: auto / user-specified (e.g. `verse-chorus-verse-chorus-bridge-chorus`)
- **Export**: when the user wants a Suno/Udio or AI music version. Respect exclusions like "不用导出". "直接导出" skips the style confirmation.

### Do NOT trigger for

- Lyric translation
- Lyric interpretation/analysis
- Composing melodies, arrangement, or harmony (but DO accept filling words to an existing melody — see 填词 overlay)
- Lyric copyright/legal questions

---

## What takes priority

1. Keep user-specified text, edit boundaries, language, form and explicit musical constraints. If two requirements cannot coexist (e.g. seven characters and six one-to-one pitch slots), identify the exact conflict and ask which to change. Never silently relax the meter.
2. Preserve meaning, natural diction, the requested voice and any source structure being followed. Replace borrowed signature lines or images with fresh material.
3. Treat craft references as choices. An even meter, recurring image, subdued ending or song without a chorus can be intentional. Do not add sections, change counts or force an emotional peak to pass a style checklist.

## Workflow

### 填词 overlay

Load `references/melody-first-mode.md` for explicit constraints. If the user only says “帮我填词”, ask once for line lengths, stress, pitch or a reference melody. If they have none, use the base mode. Establish the per-line pattern before drafting. For a named melody, verify the exact pattern or ask for it. A range from a song summary cannot establish exact counts or pitch.

### Choose one base mode

- **仿写**. Use the user's source first. If uncertain, follow `references/web-search-strategy.md` (up to 3 lyrics searches), then ask for missing lyrics or a pattern. Consult `references/song-metadata-db.md` for orientation. Identify the emotional core, narrative turns, sections, line counts, rhyme density and any hook placement. Rebuild the scene in the target voice, retaining the arc and structure with new wording. Match each known line length within ±2 characters for ordinary imitation, exactly for 填词. If the styles differ greatly, explain the shift in 【关键转换】.
- **创作**. Establish the speaker, situation and theme. Take a natural reading of a brief request. If an artist and theme clearly clash, offer changing either and follow the user's choice. Keep deliberate contrasts.
- **原创**. For abstract directions, translate the mood, setting and genre into diction and form with `references/abstract-style-keywords.md`. For a mix, identify shared features and complementary strengths. For snippets, extract syntax, register and rhetorical density. A theme alone is sufficient.

### Draft

- For an artist or mix, use `references/style-extraction.md` (six lyrical dimensions plus vocal characteristics for singers). For unfamiliar artists follow the search limits below. For Cantonese, choose a register with `references/cantonese-register.md`.
- Use the requested or source structure first. Otherwise see `references/song-structures.md`. Sketch a plausible arc with `references/emotion-dynamics.md` for the sections that actually exist. In narrative folk, a change in what the listener understands can carry a quiet ending.
- For a song built around a chorus, try writing the hook first with `references/chorus-hook-techniques.md`. A longer line can stick through placement or repetition. For a through-composed song, let a scene, action or change in viewpoint carry the listener forward. For AABA, develop the returning A and the contrast in B.
- Choose details that belong to the speaker. Consult `references/imagery-library.md` for imagery, `references/rhyme-guide.md` for rhyme and `references/lyric-rhythm.md` for phrasing as needed. If there's a second verse, try a new angle, time or consequence. A deliberate refrain can stay unchanged.
- For Cantonese with supplied pitch, align words to the contour while drafting. Do not infer pitch from line length, volume, song title or emotional intensity.

### Verify the finished lyrics

1. Review the relevant items in `references/mode-prompts.md`, including the overlay if active. Use `references/anti-ai-patterns.md` to catch filler and `references/singability.md` for breath points and known sustained notes. Keep intentional repetition. Check originality across all modes.
2. For constrained lines run `python3 scripts/check_lyrics.py` from the skill directory on **each final version**, following `references/melody-first-mode.md`. Use the agreed counts, not counts inferred from the draft. Fix mismatches and recheck after edits. Without Python, count manually and disclose any unverified constraints.
3. **粤语协音** is optional, off by default. For annotation read `references/cantonese-tones.md` and check that every line has one tone per sung character. With complete per-character pitch and reliable tones, use `references/tone-harmony-scoring.md` and the script. If below 75, try a targeted correction, then recheck meter and score. Report remaining issues. Without complete pitch or reliable readings, annotate only, mark uncertainty and omit the score. If the checker is unavailable, describe possible clashes without a numerical score. For missing pitch add `【协音说明】已标注声调，如需优化协音请提供旋律音高信息`. With only counts or stress, use this same branch.
4. On first full output suggest 1–2 titles and show a compact emotion curve for the actual sections, e.g. `[V1] ▂ 雨停 → [V2] ▃ 开门 → [V3] ▂ 留灯`. Omit extras for lyrics-only requests, partial edits and exports.
5. If exporting, use `references/suno-export.md`. Normally present the global style prompt and wait for confirmation before the full export. Skip that pause on direct export. Preserve the lyric text and existing form. Otherwise offer a brief revision or export prompt if useful.

### User requests modifications

When revising, keep the last agreed brief and verify the changed text before delivery.

- **局部改词**. Edit only the requested lines. Keep all other lyrics verbatim, recheck affected constraints and return the complete revised lyric unless the user only wants the change.
- **改情绪/风格**. Revisit the relevant choices while retaining unaffected user constraints.
- **改结构**. Keep the theme, style and compatible lines. When a full rewrite would discard existing work, explain this and confirm before rewriting unless expressly authorized.

### Hook candidates mode

If the user asks for hook options, present 2–3 candidates with short notes and wait for a choice before writing the chorus. For example,

> 副歌 hook 候选：
> 1. "原来你的背影是一封信" — 矛盾感（背影 vs 信）
> 2. "来不及是最诚实的情书" — 抽象概念拟物
> 3. "我在这里像一棵老樟树" — 具象比喻
>
> 你倾向哪个方向？选定后我围绕它展开副歌。

Otherwise, choose a direction suited to the form and proceed.

### Multi-variant mode

When the user says `--variants` or "给我两个版本" or "出几版对比", output 2 versions of the full lyrics with different approaches:

- **Version A**: more faithful to the emotional core / target artist's typical style
- **Version B**: more experimental / unexpected angle on the same theme

Label each version clearly and let the user pick or mix.

---

## Output Format

### Standard

```
【模式】仿写 / 创作 / 原创
【语言】普通话 / 粤语
【目标歌手】陈奕迅                # imitation, creation only
【原曲】单依纯《珠玉》            # imitation only
【主题/情感内核】一句话概括
【关键转换】原曲气质→目标气质     # only when style distance is large
【结构】Verse 1 - Chorus - Verse 2 - Chorus - Bridge - Chorus
【建议歌名】A / B                 # 1-2 candidates based on hook/central image

---

[Verse 1]
歌词第一行
歌词第二行
…

[Chorus]
歌词…

…

---

如需修改某段或某句，告诉我具体位置和方向。
```

### Tone-harmony variant (Cantonese only)

Each line is followed by space-separated tone numbers, one per character, in brackets:

```
[Verse 1]
天光喇    [1 1 3]
開門啦    [1 4 1]
```

Tone numbers use the 9-tone system: `1` 阴平 / `2` 阴上 / `3` 阴去 / `4` 阳平 / `5` 阳上 / `6` 阳去 / `7` 阴入 / `8` 中入 / `9` 阳入. See `references/cantonese-tones.md`.

### Section labels

Use English labels for the chosen sections only, e.g. `[Verse 1]`, `[Verse 2]`, `[Verse 3]` or `[A1]`, `[A2]`, `[B]`, `[A3]`. The pop form above is only an example.

### Don't include

Don't append rhyme analysis, rhetoric breakdowns, or "creation notes" unless the user asks. Output is the lyrics, not a teardown.

---

## Boundaries and Risks

### Copyright and originality

- **Don't reproduce others' full lyrics.** Lyrics found via `WebSearch` are for style profiling only — never quote whole stanzas or even memorable fragments (choruses, hooks, signature lines) in the output.
- **Imitation produces new lyrics.** Preserve the emotional core and structure; the wording must be newly written.
- **Style imitation ≠ lifting signature lines.** Don't pull an artist's iconic phrases verbatim (e.g. "红玫瑰" / "白玫瑰" stay out of an Eason-style imitation; they're tied to specific songs).

### Unfamiliar artists and songs

For saved profiles see `references/artist-profiles/`. If either check fails (three representative songs and concrete examples for four lyrical dimensions), follow `references/web-search-strategy.md` (up to two artist queries). Search only on uncertainty or request. If search is unavailable or inconclusive, ask for 2–3 representative excerpts. Never invent a singer's traits, a source lyric or a pitch contour.
