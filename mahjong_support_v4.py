from collections import Counter

HONORS = '東南西北白發中'
SUITS = 'mps'

def parse_hand(raw):
    tiles, digits = [], ''
    for ch in raw.strip():
        if ch in '123456789':
            digits += ch
        elif ch in SUITS:
            if not digits:
                raise ValueError('数字のない色記号があります')
            tiles.extend(n + ch for n in digits)
            digits = ''
        elif ch in HONORS:
            if digits:
                raise ValueError('数字の後にはm・p・sを入力してください')
            tiles.append(ch)
        else:
            raise ValueError('使用できない文字: ' + ch)
    if digits:
        raise ValueError('数字の後にはm・p・sを入力してください')
    if len(tiles) != 13:
        raise ValueError(f'手牌は13枚で入力してください（現在{len(tiles)}枚）')
    counts = Counter(tiles)
    if any(n > 4 for n in counts.values()):
        raise ValueError('同じ牌が5枚以上あります')
    return tiles, counts

def best_disjoint_sequences(counts):
    best = 0
    def dfs(left, total):
        nonlocal best
        best = max(best, total)
        for suit in SUITS:
            for n in range(1, 8):
                seq = [str(k) + suit for k in range(n, n + 3)]
                if all(left[t] > 0 for t in seq):
                    for t in seq:
                        left[t] -= 1
                    dfs(left, total + 1)
                    for t in seq:
                        left[t] += 1
    dfs(counts.copy(), 0)
    return best

def recommend_yaku(tiles, counts):
    candidates = []
    def add(name, score, reason):
        score = max(0, min(100, round(score)))
        if score >= 45:
            candidates.append((name, score, reason))
    simple = sum(t not in HONORS and t[0] not in '19' for t in tiles)
    add('断么九', 100 - 12 * (13 - simple), f'2〜8の数牌が{simple}枚あります')
    dragon = max('白發中', key=lambda t: counts[t])
    if counts[dragon] >= 2:
        add('役牌', 95 if counts[dragon] >= 3 else 60, f'{dragon}が{counts[dragon]}枚あります')
    pairs = sum(v == 2 for v in counts.values())
    add('七対子', 100 - 17 * (6 - pairs), f'対子が{pairs}種類あります')
    triplets = sum(v >= 3 for v in counts.values())
    add('対々和', triplets * 25 + pairs * 8, f'刻子が{triplets}組、対子が{pairs}組あります')
    honors = sum(t in HONORS for t in tiles)
    for suit in SUITS:
        suit_count = sum(t.endswith(suit) for t in tiles)
        other = 13 - suit_count - honors
        if honors >= 1:
            add('混一色', 100 - 18 * other, f'{suit}が{suit_count}枚、字牌が{honors}枚あります')
        add('清一色', 100 - 18 * (13 - suit_count), f'{suit}の数牌が{suit_count}枚あります')
    for suit in SUITS:
        for n in range(1, 8):
            seq = [str(k) + suit for k in range(n, n + 3)]
            matched = sum(min(2, counts[t]) for t in seq)
            if matched >= 5:
                add('一盃口', 100 - 18 * (6 - matched), f'{suit}の{n}{n+1}{n+2}を2組作る牌が{matched}/6枚あります')
    for n in range(1, 8):
        matched = sum(counts[str(k) + suit] >= 1 for suit in SUITS for k in range(n, n + 3))
        if matched >= 7:
            add('三色同順', 100 - 16 * (9 - matched), f'3色の{n}{n+1}{n+2}に必要な牌が{matched}/9種類あります')
    for suit in SUITS:
        matched = sum(counts[str(k) + suit] >= 1 for k in range(1, 10))
        if matched >= 7:
            add('一気通貫', 100 - 16 * (9 - matched), f'{suit}の1〜9が{matched}/9種類あります')
    seq_count = best_disjoint_sequences(counts)
    number_pairs = sum(v >= 2 for t, v in counts.items() if t not in HONORS)
    if seq_count >= 2 and number_pairs >= 1:
        add('平和', min(85, seq_count * 18 + number_pairs * 8 + 20), f'重複しない順子が{seq_count}組、数牌の対子が{number_pairs}種類あります')
    best = {}
    for name, score, reason in candidates:
        if name not in best or score > best[name][0]:
            best[name] = (score, reason)
    return sorted(((name, *v) for name, v in best.items()), key=lambda x: x[1], reverse=True)

def analyze_shapes(tiles, counts):
    # 「搭子」は2枚だけで順子の一部になる組。既存の完成順子との重複はあり得る。
    tatsu = set()
    for suit in SUITS:
        for n in range(1, 10):
            a = str(n) + suit
            if not counts[a]:
                continue
            for distance in (1, 2):
                if n + distance <= 9:
                    b = str(n + distance) + suit
                    if counts[b]:
                        tatsu.add((a, b))
    # 牌の近くに同種牌または数牌の±2以内の牌があるかを調べる
    isolated = []
    for tile in counts:
        if counts[tile] >= 2:
            continue
        if tile in HONORS:
            isolated.append(tile)
        else:
            n, suit = int(tile[0]), tile[1]
            if not any(counts[str(k) + suit] > 0 for k in range(max(1, n - 2), min(9, n + 2) + 1) if k != n):
                isolated.append(tile)
    return sorted(tatsu), isolated

def tile_sort_key(tile):
    if tile in HONORS:
        return (3, HONORS.index(tile))
    return (SUITS.index(tile[1]), int(tile[0]))

def main():
    print('=== 麻雀初心者向け手牌分析支援システム 第3版 ===')
    try:
        tiles, counts = parse_hand(input('13枚の手牌を入力してください: '))
    except ValueError as e:
        print('エラー：', e)
        return
    print('\n入力チェック：正常')
    print('認識した牌：', ' '.join(tiles))
    ranking = recommend_yaku(tiles, counts)
    print('\n=== おすすめ役ランキング ===')
    if ranking:
        for i, (name, score, reason) in enumerate(ranking, 1):
            print(f'{i}位：{name}（{score}点）')
            print('  理由：' + reason)
    else:
        print('明確な役候補は見つかりませんでした。')
    tatsu, isolated = analyze_shapes(tiles, counts)
    print('\n=== 手牌の形 ===')
    if tatsu:
        print('搭子候補：' + '、'.join('・'.join(pair) for pair in tatsu))
    else:
        print('搭子候補：なし')
    if isolated:
        print('孤立牌候補：' + '、'.join(sorted(isolated, key=tile_sort_key)))
    else:
        print('孤立牌候補：なし')
    print('\n=== 初心者向けアドバイス ===')
    if not ranking:
        print('今は特定の役に絞らず、対子や搭子を増やす方針を検討しましょう。')
    else:
        print('役候補を参考にしつつ、手牌のつながりも確認しましょう。')
    if isolated:
        print('整理を検討する牌：' + '、'.join(sorted(isolated, key=tile_sort_key)))
        print('理由：現時点では同じ牌や近い数字の牌とのつながりがありません。')
    else:
        print('孤立牌は見つかりません。現在の組み合わせを活用しましょう。')
    if tatsu:
        print('搭子候補は、あと1枚で順子になる可能性があります。')
    print('※搭子・孤立牌は簡易判定です。完成順子と重複する場合があります。')
    print('※整理候補は捨て牌の断定ではありません。場況・ドラ・巡目は未考慮です。')
    print('※役の評価点は独自の目安であり、アガリ確率ではありません。')

if __name__ == '__main__':
    main()
