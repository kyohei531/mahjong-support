
from collections import Counter

print("=== 麻雀初心者向け手牌分析支援システム ===")

hai = input("13枚の手牌を入力してください: ")

tiles = []
numbers = ""
jihai = "東南西北白發中"

# 1. 手牌を読み取る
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

# 2. 入力チェック
if len(tiles) != 13:
    print("エラー：13枚で入力してください")
    exit()

if any(count > 4 for count in counts.values()):
    print("エラー：同じ牌が5枚以上あります")
    exit()

print("\n入力チェック：正常")
print("認識した牌：", tiles)

# 3. 手牌の特徴を調べる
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

# 4. 役候補の評価
ranking = []

def add_candidate(name, score, reason):
    ranking.append((name, score, reason))

# 断么九
simple_count = 13 - yaochu

if simple_count >= 8:
    score = round(simple_count / 13 * 100)
    add_candidate(
        "断么九",
        score,
        f"2〜8の数牌が{simple_count}枚あります"
    )

# 役牌（三元牌）
for tile in "白發中":
    if counts[tile] >= 2:
        score = 60 if counts[tile] == 2 else 90
        add_candidate(
            f"役牌（{tile}）",
            score,
            f"{tile}が{counts[tile]}枚あります"
        )

# 七対子
if pairs >= 3:
    score = round(pairs / 6 * 100)
    add_candidate(
        "七対子",
        score,
        f"対子が{pairs}種類あります"
    )

# 対々和
if triplets >= 2 or pair_groups >= 4:
    score = min(
        100,
        round((triplets * 2 + pair_groups) / 10 * 100)
    )
    add_candidate(
        "対々和",
        score,
        f"刻子候補が{triplets}種類、対子以上が{pair_groups}種類あります"
    )

# 混一色・清一色
for suit, count in suits.items():

    other_suits = sum(suits.values()) - count

    # 混一色
    if honors >= 1 and count + honors >= 10:
        score = round((count + honors) / 13 * 100)
        add_candidate(
            "混一色",
            score,
            f"{suit}系の数牌が{count}枚、字牌が{honors}枚あります"
        )

    # 清一色
    if count >= 9:
        score = round(count / 13 * 100)
        add_candidate(
            "清一色",
            score,
            f"{suit}系の数牌が{count}枚あります"
        )

# 5. おすすめ順に並べる
ranking.sort(key=lambda x: x[1], reverse=True)

print("\n=== おすすめ役ランキング ===")

if not ranking:
    print("明確な候補は見つかりませんでした。")
else:
    for i, (name, score, reason) in enumerate(ranking, 1):
        print(f"\n{i}位：{name}")
        print(f"評価点：{score}点")
        print(f"理由：{reason}")

print("\n※評価点は試作段階の独自指標です。")
print("※アガリ確率や役の成立を保証するものではありません。")
print("\n分析終了")
