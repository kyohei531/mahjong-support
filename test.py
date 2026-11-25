
from collections import Counter

print("=== 麻雀初心者向け手牌分析支援システム 第2版 ===")

hai = input("13枚の手牌を入力してください: ")

tiles = []
numbers = ""
jihai = "東南西北白發中"

# 1. 入力処理
for char in hai:
    if char in "123456789":
        numbers += char
    elif char in "mps":
        if not numbers:
            print("エラー：数字がありません")
            exit()
        for number in numbers:
            tiles.append(number + char)
        numbers = ""
    elif char in jihai:
        if numbers:
            print("エラー：数字の後にm・p・sが必要です")
            exit()
        tiles.append(char)
    else:
        print("エラー：使用できない文字です", char)
        exit()

if numbers:
    print("エラー：数字の後にm・p・sが必要です")
    exit()

counts = Counter(tiles)

if len(tiles) != 13:
    print("エラー：13枚で入力してください")
    exit()

if any(v > 4 for v in counts.values()):
    print("エラー：同じ牌が5枚以上あります")
    exit()

print("\n入力チェック：正常")
print("認識した牌：", tiles)

ranking = []

def add_candidate(name, score, reason):
    score = max(0, min(100, round(score)))
    if score >= 45:
        ranking.append((name, score, reason))

# 2. 断么九
simple = sum(
    t not in jihai and t[0] not in "19"
    for t in tiles
)

add_candidate(
    "断么九",
    100 - 12 * (13 - simple),
    f"2〜8の数牌が{simple}枚あります"
)

# 3. 役牌（三元牌）
dragon_count, dragon = max(
    (counts[t], t) for t in "白發中"
)

if dragon_count >= 2:
    add_candidate(
        "役牌",
        95 if dragon_count >= 3 else 60,
        f"{dragon}が{dragon_count}枚あります"
    )

# 4. 七対子
pairs = sum(v == 2 for v in counts.values())

add_candidate(
    "七対子",
    100 - 17 * (6 - pairs),
    f"対子が{pairs}種類あります"
)

# 5. 対々和
triplets = sum(v >= 3 for v in counts.values())
pair_only = sum(v == 2 for v in counts.values())

add_candidate(
    "対々和",
    triplets * 25 + pair_only * 8,
    f"刻子が{triplets}組、対子が{pair_only}組あります"
)

# 6. 混一色・清一色
honors = sum(t in jihai for t in tiles)

for suit in "mps":
    suit_count = sum(t.endswith(suit) for t in tiles)
    other = 13 - suit_count - honors

    if honors >= 1:
        add_candidate(
            "混一色",
            100 - 18 * other,
            f"{suit}が{suit_count}枚、字牌が{honors}枚あります"
        )

    add_candidate(
        "清一色",
        100 - 18 * (13 - suit_count),
        f"{suit}の数牌が{suit_count}枚あります"
    )

# 7. 一盃口
for suit in "mps":
    for n in range(1, 8):
        seq = [
            str(k) + suit
            for k in range(n, n + 3)
        ]

        matched = sum(
            min(2, counts[t]) for t in seq
        )

        if matched >= 5:
            add_candidate(
                "一盃口",
                100 - 18 * (6 - matched),
                f"{suit}の{n}{n+1}{n+2}を2組作るための牌が{matched}/6枚あります"
            )

# 8. 三色同順
for n in range(1, 8):
    matched = sum(
        counts[str(k) + suit] >= 1
        for suit in "mps"
        for k in range(n, n + 3)
    )

    if matched >= 7:
        add_candidate(
            "三色同順",
            100 - 16 * (9 - matched),
            f"3色の{n}{n+1}{n+2}に必要な牌が{matched}/9種類あります"
        )

# 9. 一気通貫
for suit in "mps":
    matched = sum(
        counts[str(k) + suit] >= 1
        for k in range(1, 10)
    )

    if matched >= 7:
        add_candidate(
            "一気通貫",
            100 - 16 * (9 - matched),
            f"{suit}の1〜9が{matched}/9種類あります"
        )

# 10. 重複しない順子の最大数を求める
def max_sequences(original_counts):
    best = 0

    def search(remaining, found):
        nonlocal best
        best = max(best, found)

        for suit in "mps":
            for n in range(1, 8):
                seq = [
                    str(k) + suit
                    for k in range(n, n + 3)
                ]

                if all(remaining[t] >= 1 for t in seq):
                    for t in seq:
                        remaining[t] -= 1

                    search(remaining, found + 1)

                    for t in seq:
                        remaining[t] += 1

    search(original_counts.copy(), 0)
    return best

# 11. 平和（簡易評価）
seq_count = max_sequences(counts)

number_pairs = sum(
    v >= 2
    for t, v in counts.items()
    if t not in jihai
)

if seq_count >= 2 and number_pairs >= 1:
    add_candidate(
        "平和",
        min(85, seq_count * 18 + number_pairs * 8 + 20),
        f"重複しない順子が{seq_count}組、数牌の対子が{number_pairs}種類あります"
    )

# 12. 同じ役は最高点の候補だけを残す
best_candidates = {}

for name, score, reason in ranking:
    if name not in best_candidates:
        best_candidates[name] = (score, reason)
    elif score > best_candidates[name][0]:
        best_candidates[name] = (score, reason)

ranking = [
    (name, score, reason)
    for name, (score, reason) in best_candidates.items()
]

ranking.sort(key=lambda x: x[1], reverse=True)

# 13. 結果表示
print("\n=== おすすめ役ランキング ===")

if not ranking:
    print("明確な役候補は見つかりませんでした。")
else:
    for i, (name, score, reason) in enumerate(ranking, 1):
        print(f"\n{i}位：{name}")
        print(f"評価点：{score}点")
        print(f"理由：{reason}")

print("\n※評価点は試作段階の独自指標です。")
print("※役ごとの点数は確率ではなく、厳密な比較もできません。")
print("※平和の待ち・雀頭条件、自風・場風、鳴きは未判定です。")
print("\n分析終了")
