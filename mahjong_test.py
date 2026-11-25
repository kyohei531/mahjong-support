"""麻雀初心者支援システム：複数手牌の自動検証（Python 3.9対応）
同じフォルダに mahjong_shanten_v2.py を置いて実行してください。
"""
import csv
from pathlib import Path
from mahjong_shanten_v2 import parse_hand, recommendations

# 14枚のテスト手牌。必要に応じて追加・変更できます。
TEST_HANDS = [
    ('バラバラ', '147m258p369s東南白中5m'),
    ('テンパイ候補', '123m456p789s東東白白中'),
    ('対子が多い', '112233m445566p東南'),
    ('順子が多い', '123456m345p678s東東'),
    ('刻子が多い', '111m222p333s東東白白中'),
    ('染め手寄り', '123456789m東東南南白'),
]


def run_tests():
    records = []
    print('=== 麻雀初心者支援システム：複数手牌の検証 ===')
    print('通常形（4面子1雀頭）のみ。役・ドラ・他家の動向は未考慮。')
    for case_no, (name, hand_text) in enumerate(TEST_HANDS, 1):
        print('\n' + '=' * 56)
        print('テスト{}：{} / {}'.format(case_no, name, hand_text))
        try:
            hand = parse_hand(hand_text)
            results = recommendations(hand)
        except ValueError as e:
            print('入力エラー：{}'.format(e))
            records.append([case_no, name, hand_text, 'エラー', '', '', '', '', str(e)])
            continue
        for rank, (tile, shanten, total, improving, shape, reason) in enumerate(results[:5], 1):
            label = 'テンパイ' if shanten == 0 else '{}向聴'.format(shanten)
            print('{}位：{}を切る / {} / 有効牌{}枚 / 形{}点'.format(
                rank, tile, label, total, shape))
            print('  理由：{}'.format(reason))
            # 画面では長すぎる場合があるため、候補は先頭8種類のみ表示
            shown = '、'.join('{}({})'.format(t, n) for t, n in improving[:8])
            if len(improving) > 8:
                shown += '、ほか{}種類'.format(len(improving) - 8)
            print('  有効牌候補：{}'.format(shown if shown else 'なし'))
            records.append([
                case_no, name, hand_text, rank, tile, label, total, shape,
                reason + ' / 有効牌：' + '、'.join('{}({}枚)'.format(t, n) for t, n in improving)
            ])

    path = Path(__file__).resolve().parent / 'mahjong_test_results.csv'
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['テスト番号', '手牌の種類', '入力手牌', '順位', '打牌',
                         '向聴数', '有効牌枚数', '形の評価点', '推薦理由・有効牌候補'])
        writer.writerows(records)
    print('\n' + '=' * 56)
    print('検証終了。CSV保存先：{}'.format(path))
    print('※同点候補の順位に実力差があるとは限りません。')
    print('※CSVは試作プログラムの出力記録であり、推薦精度の実証ではありません。')


if __name__ == '__main__':
    run_tests()
