# Melody-First Mode (填词模式)

When the user provides rhythmic or melodic constraints (syllable counts, stress patterns, or pitch contours), switch to melody-first writing. This is how professional 填词人 work — the melody exists first, and words are fitted to it.

## Trigger

Activate this mode ONLY when the user provides **explicit constraints**:
- Per-line syllable/character counts (e.g. "7-7-5-7")
- Stress/accent patterns (e.g. "x-X-x-X-x-X-x" where X = stressed)
- Pitch contours (e.g. "高-中-低-高-高")
- A reference melody (e.g. "按《富士山下》的旋律填词")

**Do NOT activate** if user only says "帮我填词" without providing constraints. Ask for constraints first: "你有具体的旋律约束吗？比如每行字数、节奏重音、或音高走向？如果没有，我就按常规模式写词。"

## Constraints

Record the requested sung slots per line. Counts and explicit one-to-one patterns take precedence over style tips. Confirm the mapping if one syllable spans several notes or the supplied patterns disagree. Use stress and sustained notes to select natural words. If a singer's pronunciation or exact rhythm is unknown, explain the limit instead of inventing evidence.

## Input formats the user might provide

### Format A: Character counts only
```
第一段：7-7-5-7-7-5
副歌：8-8-6-8
```

### Format B: Counts + stress
```
7: x-X-x-X-x-X-x
5: X-x-X-x-X
```
(X = stressed/strong beat, x = weak beat)

### Format C: Pitch contour (Cantonese)
```
高-高-中-低-中-高-高
中-低-低-中-高-高
```

### Format D: Reference song
```
按《富士山下》的旋律填新词
```
Use an exact source or user-provided pattern. A song title, a summary like “9–12字/行” or a melody name alone cannot establish the exact grid. Ask for missing data before promising a match.

## Verify each draft

1. Combine with 仿写, 创作 or 原创. Keep the agreed line count, order and individual lengths. If only a stress pattern or contour is provided, each slot represents one sung character unless otherwise specified.
2. Write to the grid. For Cantonese prefer matching tones where pitch is known. For equal lines, vary internal pauses, syntax or viewpoint. Preserve the number of characters.
3. From the skill directory, send only the lyric body to the checker. Omit commentary, titles, curve, style prompts and instructions. Line numbers count nonempty sung lines across sections.

```sh
python3 scripts/check_lyrics.py --counts 7-7-5-7 <<'LYRICS'
[Verse 1]
末班车停在桥边
你把车窗推开点
风吹进袖口
我才想起该挥手
LYRICS
```

Use the full list even for identical counts. Without `--counts` the script just counts. Ordinary imitation with a known original grid may add `--tolerance 2`. Never add tolerance for 填词.

The script ignores punctuation, spaces, blank lines, `[...]` tags and `【...】` headings. Each letter or digit counts once. For abbreviations, numbers and melisma, confirm the intended reading and check a separate phonetic rendering if needed. It cannot infer syllables from audio.

### Stress, pitch and sustained notes

Use `--json` instead of `--counts` for per-line constraints. Provide a JSON array with one object per sung line. Do not put section labels on separate rows.

```sh
python3 scripts/check_lyrics.py --json <<'LYRICS'
[
  {"text":"推開門","count":3,"beats":"x-X-x","tones":"114","pitch":"高-高-低","held":[2],"rhyme":[3]},
  {"text":"關好門","count":3,"beats":"x-X-x","tones":"124","pitch":"高-高-低","rhyme":[3]}
]
LYRICS
```

- `text` is required. Supply `count` whenever a target length exists. `beats` uses X for strong or pre-pause positions and x elsewhere. `held` and `rhyme` are lists of one-based positions within that line.
- `tones` uses 1–9 and `pitch` uses 高中低. Spaces and hyphens are optional. Omit unknown patterns. Never derive a target contour from the tones being checked. For partial contours, only check complete pairs and omit the overall score.
- Exit 0 means the supplied lengths and formats agree. Exit 1 reports mismatches in `errors`, exit 2 indicates invalid input. Inspect `clashes` separately. The script checks slot counts and scores supplied annotations. A human or model still checks pronunciation, word stress, phrasing and meaning.
- Repair mismatches and rerun on the final lyrics. Never change the requested grid to fit a draft. If meaning and constraints still conflict, explain the specific issue and ask which constraint may change.

For the standard header include `【填词模式】是` and `【字数格律】7-7-5-7 / …` with the real pattern. Omit this header on lyrics-only requests.
