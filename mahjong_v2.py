
from collections import Counter

print("=== 麻雀初心者向け手牌分析支援システム ===")

hai = input("13枚の手牌を入力してください: ")

tiles = []
numbers = ""
jihai = "東南西北白發中"

# --------------------------------
# 1. 手牌の読み取り
# --------------------------------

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

if any(count > 4 for count in counts.values()):
    print("エラー：同じ牌が5枚以上あります")
    exit()

print("\n入力チェック：正常")
print("認識した牌：", tiles)

# --------------------------------
# 2. 基本的な特徴を調べる
# --------------------------------

yaochu = sum(
    tile in jihai or tile[0] in "19"
    for tile in tiles
)

pairs = sum(
    count == 2 for count in counts.values()
)

triplets = sum(
    count >= 3 for count in counts.values()
)

pair_groups = sum(
    count >= 2 for count in counts.values()
)

suits = {
    suit: sum(tile.endswith(suit) for tile in tiles)
    for suit in "mps"
}

honors = sum(tile in jihai for tile in tiles)

ranking = []

def add_candidate(name, score, reason):
    ranking.append((name, min(100, round(score)), reason))

# --------------------------------
# 3. 断么九
# --------------------------------

simple_count = 13 - yaochu

if simple_count >= 8:
    add_candidate(
        "断么九",
        simple_count / 13 * 100,
        f"2〜8の数牌が{simple_count}枚あります"
    )

# --------------------------------
# 4. 役牌（三元牌）
# --------------------------------

yakuhai_count = max(counts[t] for t in "白發中")

if yakuhai_count >= 2:
    add_candidate(
        "役牌",
        60 if yakuhai_count == 2 else 90,
        "白・發・中の対子または刻子があります"
    )

# --------------------------------
# 5. 七対子
# --------------------------------

if pairs >= 3:
    add_candidate(
        "七対子",
        pairs / 6 * 100,
        f"対子が{pairs}種類あります"
    )

# --------------------------------
# 6. 対々和
# --------------------------------

if triplets >= 2 or pair_groups >= 4:
    add_candidate(
        "対々和",
        (triplets * 2 + pair_groups) / 10 * 100,
        f"刻子候補が{triplets}種類、対子以上が{pair_groups}種類あります"
    )

# --------------------------------
# 7. 混一色・清一色
# --------------------------------

for suit, count in suits.items():

    if honors >= 1 and count + honors >= 10:
        add_candidate(
            "混一色",
            (count + honors) / 13 * 100,
            f"{suit}の数牌が{count}枚、字牌が{honors}枚あります"
        )

    if count >= 9:
        add_candidate(
            "清一色",
            count / 13 * 100,
            f"{suit}の数牌が{count}枚あります"
        )

# --------------------------------
# 8. 順子の候補を調べる
# --------------------------------

sequences = []

for suit in "mps":
    for n in range(1, 8):
        seq = [
            str(n) + suit,
            str(n + 1) + suit,
            str(n + 2) + suit
        ]

        if all(counts[t] >= 1 for t in seq):
            sequences.append((suit, n))

# --------------------------------
# 9. 一盃口
# --------------------------------

for suit in "mps":
    for n in range(1, 8):
        seq = [
            str(n) + suit,
            str(n + 1) + suit,
            str(n + 2) + suit
        ]

        available = sum(
            min(counts[t], 2) for t in seq
        )

        if available >= 5:
            add_candidate(
                "一盃口",
                available / 6 * 100,
                f"{suit}の{n}{n+1}{n+2}を2組作る候補があります"
            )

# --------------------------------
# 10. 三色同順
# --------------------------------

for n in range(1, 8):

    available = 0

    for suit in "mps":
        for k in range(n, n + 3):
            if counts[str(k) + suit] >= 1:
                available += 1

    if available >= 7:
        add_candidate(
            "三色同順",
            available / 9 * 100,
            f"3種類の数牌で{n}{n+1}{n+2}を作る候補があります"
        )

# --------------------------------
# 11. 一気通貫
# --------------------------------

for suit in "mps":

    available = sum(
        counts[str(n) + suit] >= 1
        for n in range(1, 10)
    )

    if available >= 7:
        add_candidate(
            "一気通貫",
            available / 9 * 100,
            f"{suit}の1〜9が{available}種類あります"
        )

# --------------------------------
# 12. 平和（簡易評価）
# --------------------------------

# 順子候補の数を数える
sequence_count = len(sequences)

# 字牌以外の対子があるか
number_pairs = sum(
    counts[tile] >= 2
    for tile in counts
    if tile not in jihai
)

if sequence_count >= 2 and number_pairs >= 1:
    add_candidate(
        "平和",
        min(85, sequence_count * 15 + 25),
        "順子候補が複数あり、数牌の対子もあります"
    )

# --------------------------------
# 13. 同じ役の候補をまとめる
# --------------------------------

best = {}

for name, score, reason in ranking:
    if name not in best or score > best[name][0]:
        best[name] = (score, reason)

ranking = [
    (name, score, reason)
    for name, (score, reason) in best.items()
]

# --------------------------------
# 14. おすすめランキング
# --------------------------------

ranking.sort(key=lambda x: x[1], reverse=True)

print("\n=== おすすめ役ランキング ===")

if not ranking:
    print("明確な役候補は見つかりませんでした。")

else:
    for i, (name, score, reason) in enumerate(ranking, 1):
        print(f"\n{i}位：{name}")
        print(f"評価点：{score}点")
        print(f"理由：{reason}")

print("\n※評価点は試作段階の独自指標です。")
print("※アガリ確率や役の成立を保証するものではありません。")
print("\n分析終了")
