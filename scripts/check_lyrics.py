#!/usr/bin/env python3
"""Check Chinese lyric lines and optional, explicitly supplied Cantonese contours."""

import argparse
import json
import re
import sys
import unicodedata


def sung_text(text):
    """One letter or digit per position. Exclude section labels and tone marks."""
    text = re.sub(r"\[[^\]]*\]|【[^】]*】", "", text)
    return "".join(c for c in unicodedata.normalize("NFC", text) if c.isalnum())


def pattern(row, key, alphabet, size):
    value = row.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{key} 请使用字符串")
    value = re.sub(r"[\s-]", "", value)
    if len(value) != size or not set(value) <= set(alphabet):
        raise ValueError(f"{key} 需逐字给出 {size} 个标记，可用 {alphabet}")
    return value


def positions(row, key, size):
    values = row.get(key, [])
    if not isinstance(values, list) or any(
        type(i) is not int or not 1 <= i <= size for i in values
    ):
        raise ValueError(f"{key} 应为 1 到 {size} 之间的字位列表")
    return set(values)


def check(rows, tolerance=0):
    if not isinstance(rows, list) or not rows:
        raise ValueError("请提供非空歌词行数组")
    if tolerance not in (0, 2):
        raise ValueError("允许误差只能为 0 或 2")

    counts, errors, clashes = [], [], []
    endings, rhymes = [], []
    for line, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not isinstance(row.get("text"), str):
            raise ValueError(f"第 {line} 行缺少歌词 text")
        unknown = set(row) - {"text", "count", "tones", "pitch", "beats", "held", "rhyme"}
        if unknown:
            raise ValueError(f"第 {line} 行未知字段 {sorted(unknown)}")
        text = sung_text(row["text"])
        size = len(text)
        counts.append(size)
        expected = row.get("count", size)
        if not size or type(expected) is not int or expected < 1:
            raise ValueError(f"第 {line} 行歌词或目标字数无效")
        if abs(size - expected) > tolerance:
            errors.append(f"第 {line} 行目标 {expected}±{tolerance} 字，实际 {size} 字")

        try:
            tones = pattern(row, "tones", "123456789", size)
            pitch = pattern(row, "pitch", "高中低", size)
            beats = pattern(row, "beats", "xX", size)
            held = positions(row, "held", size)
            rhyme = positions(row, "rhyme", size)
        except ValueError as exc:
            errors.append(f"第 {line} 行{exc}")
            continue
        if not (pitch and tones):
            continue

        for i, (char, tone, note) in enumerate(zip(text, tones, pitch), 1):
            bucket = "高" if tone in "127" else "中" if tone in "38" else "低"
            if i == size:
                endings.append(bucket)
            if i in rhyme:
                rhymes.append(bucket)
            reasons = []
            if bucket != note:
                reasons.append(f"字调{bucket}，旋律{note}")
            if i in held and tone in "789":
                reasons.append("长音位入声")
            if not reasons:
                continue
            if i in (1, size) or i in held or i in rhyme:
                cost = 8
            elif beats and beats[i - 1] == "X":
                cost = 4
            else:
                cost = 2
            clashes.append(dict(line=line, position=i, char=char, reasons=reasons, cost=cost))

    result = dict(counts=counts, total=sum(counts), errors=errors, score=None, clashes=clashes)
    if not errors and len(endings) == len(rows):
        bonus = 0
        if len(rhymes) >= 2 and len(set(rhymes)) == 1:
            bonus += 5
        if len(endings) >= 2 and len(set(endings)) == 1:
            bonus += 3
        penalty = sum(c["cost"] for c in clashes)
        score = max(0, min(100, 100 - penalty + bonus))
        grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D"
        result.update(score=score, grade=grade, penalty=penalty, bonus=bonus)
    return result


def main():
    parser = argparse.ArgumentParser(description="从标准输入检查歌词字数、格律和粤语协音")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--counts", help="每行目标字数，例 7-7-5-7")
    mode.add_argument("--json", action="store_true", help="读取逐行 JSON 对象数组")
    parser.add_argument("--tolerance", type=int, choices=(0, 2), default=0,
                        help="默认严格对齐，仅普通仿写可选 2")
    args = parser.parse_args()
    try:
        if args.json:
            rows = json.load(sys.stdin)
        else:
            rows = [{"text": line} for line in sys.stdin if sung_text(line)]
            if args.counts is not None:
                targets = [int(n) for n in args.counts.split("-")]
                if len(rows) != len(targets):
                    raise ValueError(f"目标 {len(targets)} 行，实际 {len(rows)} 行")
                for row, target in zip(rows, targets):
                    row["count"] = target
        result = check(rows, args.tolerance)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    sys.exit(main())
