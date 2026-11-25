from collections import Counter
from functools import lru_cache

HONORS = '東南西北白發中'
TILES = [f'{n}{s}' for s in 'mps' for n in range(1, 10)] + list(HONORS)
INDEX = {tile: i for i, tile in enumerate(TILES)}

def parse_hand(text):
    tiles = []
    digits = ''
    for ch in text.strip():
        if ch in '123456789':
            digits += ch
        elif ch in 'mps':
            if not digits:
                raise ValueError('数字のない m・p・s があります。')
            tiles.extend(n + ch for n in digits)
            digits = ''
        elif ch in HONORS:
            if digits:
                raise ValueError('数字の後には m・p・s が必要です。')
            tiles.append(ch)
        else:
            raise ValueError(f'使用できない文字があります：{ch}')
    if digits:
        raise ValueError('数字の後には m・p・s が必要です。')
    if len(tiles) != 14:
        raise ValueError(f'14枚で入力してください（現在{len(tiles)}枚）。')
    counts = Counter(tiles)
    if any(v > 4 for v in counts.values()):
        raise ValueError('同じ牌は4枚までです。')
    return tuple(counts.get(t, 0) for t in TILES)

@lru_cache(maxsize=100000)
def standard_shanten(hand):
    arr = list(hand)
    best = 8

    def search(start, melds, pairs, taatsu):
        nonlocal best
        if melds > 4:
            return
        if start == 34:
            useful_taatsu = min(taatsu, 4 - melds)
            value = 8 - 2 * melds - useful_taatsu - pairs
            if value < best:
                best = value
            return
        i = start
        while i < 34 and arr[i] == 0:
            i += 1
        if i == 34:
            search(34, melds, pairs, taatsu)
            return
        c = arr[i]
        # 刻子
        if c >= 3:
            arr[i] -= 3
            search(i, melds + 1, pairs, taatsu)
            arr[i] += 3
        # 順子
        if i < 27 and i % 9 <= 6 and arr[i+1] and arr[i+2]:
            arr[i] -= 1; arr[i+1] -= 1; arr[i+2] -= 1
            search(i, melds + 1, pairs, taatsu)
            arr[i] += 1; arr[i+1] += 1; arr[i+2] += 1
        # 雀頭
        if c >= 2 and pairs == 0:
            arr[i] -= 2
            search(i, melds, 1, taatsu)
            arr[i] += 2
        # 対子を搭子として使う
        if c >= 2:
            arr[i] -= 2
            search(i, melds, pairs, taatsu + 1)
            arr[i] += 2
        # 両面・辺張搭子
        if i < 27 and i % 9 <= 7 and arr[i+1]:
            arr[i] -= 1; arr[i+1] -= 1
            search(i, melds, pairs, taatsu + 1)
            arr[i] += 1; arr[i+1] += 1
        # 嵌張搭子
        if i < 27 and i % 9 <= 6 and arr[i+2]:
            arr[i] -= 1; arr[i+2] -= 1
            search(i, melds, pairs, taatsu + 1)
            arr[i] += 1; arr[i+2] += 1
        # 孤立牌
        arr[i] -= 1
        search(i, melds, pairs, taatsu)
        arr[i] += 1

    search(0, 0, 0, 0)
    return best

def recommendations(hand):
    results = []
    for discard in range(34):
        if hand[discard] == 0:
            continue
        remaining = list(hand)
        remaining[discard] -= 1
        remaining = tuple(remaining)
        shanten = standard_shanten(remaining)
        improving = []
        total = 0
        for draw in range(34):
            copies = 4 - hand[draw]
            if copies <= 0:
                continue
            next_hand = list(remaining)
            next_hand[draw] += 1
            # ツモ後にどれかを切って向聴数を下げられるかを判定
            next_best = standard_shanten(tuple(next_hand))
            if shanten > 0:
                next_best = min(next_best, *(
                    standard_shanten(tuple(next_hand[:j] + [next_hand[j]-1] + next_hand[j+1:]))
                    for j in range(34) if next_hand[j]
                ))
            if next_best < shanten:
                improving.append((TILES[draw], copies))
                total += copies
        results.append((TILES[discard], shanten, total, improving))
    results.sort(key=lambda x: (x[1], -x[2], TILES.index(x[0])))
    return results

def main():
    print('=== 麻雀初心者支援：向聴数・打牌候補（通常形） ===')
    print('例：123m456p789s東東白白中')
    try:
        hand = parse_hand(input('14枚の手牌を入力してください：'))
    except ValueError as exc:
        print('入力エラー：', exc)
        return
    print('\n分析中です。少しお待ちください...')
    ranked = recommendations(hand)
    print('\n【おすすめ打牌候補：上位5件】')
    for pos, (tile, shanten, total, improving) in enumerate(ranked[:5], 1):
        label = 'テンパイ' if shanten == 0 else f'{shanten}向聴'
        print(f'\n{pos}位：{tile} を切る → {label}')
        print(f'有効牌：{total}枚（自分の手牌以外に残る理論上の枚数）')
        if improving:
            print('候補：' + '、'.join(f'{t}({n}枚)' for t,n in improving))
        else:
            print('向聴数を改善する牌は見つかりませんでした。')
    print('\n※通常形（4面子1雀頭）のみを計算。七対子・国士無双は対象外。')
    print('※他家の手牌・河・ドラ・役・鳴き・巡目は未考慮。')
    print('※有効牌枚数は見えていない牌をすべて山にあると仮定した上限です。')
    print('※アガリには原則として役が必要です。')

if __name__ == '__main__':
    main()
