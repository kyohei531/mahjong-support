"""麻雀初心者支援システム：牌選択式 Streamlit UI
同じフォルダに mahjong_shanten_v3.py を置く。
起動: python -m streamlit run mahjong_web_v2.py
"""
import streamlit as st
from collections import Counter
from mahjong_shanten_v3 import parse_hand, recommendations

st.set_page_config(page_title='麻雀初心者支援', page_icon='🀄', layout='centered')

TILES = [f'{n}{s}' for s in 'mps' for n in range(1, 10)] + list('東南西北白發中')
SUITS = [('萬子（マンズ）', 'm', '萬'), ('筒子（ピンズ）', 'p', '筒'), ('索子（ソーズ）', 's', '索')]

if 'selected_tiles' not in st.session_state:
    st.session_state.selected_tiles = []
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None


def to_hand_text(tiles):
    counts = Counter(tiles)
    chunks = []
    for suit in 'mps':
        nums = ''.join(str(n) * counts[f'{n}{suit}'] for n in range(1, 10))
        if nums:
            chunks.append(nums + suit)
    for tile in '東南西北白發中':
        chunks.append(tile * counts[tile])
    return ''.join(chunks)


def add_tile(tile):
    current = st.session_state.selected_tiles
    if len(current) >= 14 or current.count(tile) >= 4:
        return
    current.append(tile)
    st.session_state.analysis_result = None


def undo_tile():
    if st.session_state.selected_tiles:
        st.session_state.selected_tiles.pop()
    st.session_state.analysis_result = None


def clear_tiles():
    st.session_state.selected_tiles = []
    st.session_state.analysis_result = None


def set_sample():
    st.session_state.selected_tiles = ['1m', '4m', '7m', '2p', '5p', '8p', '3s', '6s', '9s', '東', '南', '白', '中', '5m']
    st.session_state.analysis_result = None


st.title('🀄 麻雀初心者支援システム')
st.write('麻雀牌をタップして14枚選ぶと、アガリ形に近づけるための打牌候補を比較できます。')

selected = st.session_state.selected_tiles
st.subheader(f'選択した手牌：{len(selected)} / 14枚')
if selected:
    st.markdown(' '.join(f'`{t}`' for t in selected))
    st.code(to_hand_text(selected), language=None)
else:
    st.info('下の牌ボタンを押して手牌を作ってください。')

left, middle, right = st.columns(3)
left.button('1枚戻す', on_click=undo_tile, disabled=not selected, use_container_width=True)
middle.button('すべて消す', on_click=clear_tiles, disabled=not selected, use_container_width=True)
right.button('例を入力', on_click=set_sample, use_container_width=True)

st.divider()
st.subheader('牌を選択')
st.caption('同じ牌は最大4枚。14枚になると追加できなくなります。')

for heading, suit, suffix in SUITS:
    st.markdown(f'**{heading}**')
    cols = st.columns(9, gap='small')
    for n, col in enumerate(cols, 1):
        tile = f'{n}{suit}'
        with col:
            st.button(f'{n}{suffix}', key=f'pick_{tile}', on_click=add_tile, args=(tile,),
                      disabled=len(selected) >= 14 or selected.count(tile) >= 4,
                      use_container_width=True)

st.markdown('**字牌（ジハイ）**')
cols = st.columns(7, gap='small')
for tile, col in zip('東南西北白發中', cols):
    with col:
        st.button(tile, key=f'pick_{tile}', on_click=add_tile, args=(tile,),
                  disabled=len(selected) >= 14 or selected.count(tile) >= 4,
                  use_container_width=True)

st.divider()
if st.button('打牌候補を分析する', type='primary', disabled=len(selected) != 14, use_container_width=True):
    try:
        hand = parse_hand(to_hand_text(st.session_state.selected_tiles))
        with st.spinner('分析中です…'):
            st.session_state.analysis_result = recommendations(hand)
    except ValueError as exc:
        st.error(f'入力エラー：{exc}')

ranked = st.session_state.analysis_result
if ranked is not None:
    if not ranked:
        st.warning('打牌候補を表示できませんでした。')
    else:
        tile, shanten, total, improving, shape, reason, potential = ranked[0]
        st.subheader('おすすめ打牌（1位）')
        st.metric('切る牌', tile)
        a, b = st.columns(2)
        a.metric('向聴数', 'テンパイ' if shanten == 0 else f'{shanten}向聴')
        b.metric('有効牌（理論値）', f'{total}枚')
        st.info(f'推薦理由：{reason}')
        if improving:
            st.write('**有効牌候補：** ' + '、'.join(f'{t}（{n}枚）' for t, n in improving))
        st.subheader('上位5件の比較')
        for pos, item in enumerate(ranked[:5], 1):
            t, s, count, tiles, score, why, future = item
            s_label = 'テンパイ' if s == 0 else f'{s}向聴'
            with st.expander(f'{pos}位：{t}を切る｜{s_label}｜有効牌{count}枚', expanded=(pos == 1)):
                st.write(f'**理由：** {why}')
                st.write(f'将来の形の伸び：{future}点 ／ 現在の形：{score}点')
                st.write('**有効牌候補：** ' + ('、'.join(f'{x}（{n}枚）' for x, n in tiles) if tiles else 'なし'))
        st.caption('同点の候補には実質的な優劣がない場合があります。')

st.divider()
st.caption('※通常形（4面子1雀頭）のみ対象。七対子・国士無双は対象外です。')
st.caption('※他家の動向、ドラ、役、鳴き、巡目は考慮していません。アガリには原則として役が必要です。')
st.caption('※有効牌枚数は自分の手牌以外に残る理論上の枚数です。')
st.caption('※評価点は独自指標であり、アガリ確率や最善の打牌を保証しません。')
