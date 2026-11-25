"""麻雀初心者支援システム：牌記号付きの選択式 Web UI。
同じフォルダに mahjong_shanten_v3.py を置く。
起動: python -m streamlit run mahjong_web_v3.py
"""
from collections import Counter
import html
import streamlit as st
from mahjong_shanten_v3 import parse_hand, recommendations

st.set_page_config(page_title='麻雀初心者支援', page_icon='🀄', layout='centered')

SUITS = [('萬子（マンズ）', 'm', 0x1F007, '萬'), ('筒子（ピンズ）', 'p', 0x1F019, '筒'), ('索子（ソーズ）', 's', 0x1F010, '索')]
HONORS = '東南西北白發中'
HONOR_SYMBOLS = {'東':'🀀', '南':'🀁', '西':'🀂', '北':'🀃', '白':'🀆', '發':'🀅', '中':'🀄'}

st.markdown('''<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
.stButton button {min-height: 3.2rem; font-size: 1.05rem; padding: .35rem .1rem;}
.tile-strip {display:flex; flex-wrap:wrap; gap:5px; padding:12px; border-radius:12px; background:#e8f3ec; margin:10px 0;}
.mahjong-tile {display:inline-flex; flex-direction:column; align-items:center; justify-content:center; width:46px; height:64px; border:1px solid #a3b6a6; border-bottom:5px solid #9ab59f; border-radius:5px; background:white; color:#162c23; box-shadow:0 2px 2px #0002;}
.mahjong-tile .symbol {font-size:31px; line-height:1.1; font-family:'Segoe UI Symbol','Noto Sans Symbols 2',sans-serif;}
.mahjong-tile .fallback {font-size:11px; color:#415d4c;}
@media(max-width:480px) {.mahjong-tile{width:37px;height:53px}.mahjong-tile .symbol{font-size:25px}.mahjong-tile .fallback{font-size:10px}.stButton button{font-size:.86rem; min-height:2.8rem}}
</style>''', unsafe_allow_html=True)

if 'selected_tiles' not in st.session_state:
    st.session_state.selected_tiles = []
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None


def tile_symbol(tile):
    if tile in HONOR_SYMBOLS:
        return HONOR_SYMBOLS[tile]
    n, suit = int(tile[0]), tile[1]
    base = {'m':0x1F007, 'p':0x1F019, 's':0x1F010}[suit]
    return chr(base+n-1)


def tile_label(tile):
    if tile in HONORS:
        return tile
    return tile[0]+{'m':'萬','p':'筒','s':'索'}[tile[1]]


def to_hand_text(tiles):
    counts = Counter(tiles)
    parts = []
    for suit in 'mps':
        nums = ''.join(str(n)*counts[f'{n}{suit}'] for n in range(1,10))
        if nums:
            parts.append(nums+suit)
    parts.extend(t*counts[t] for t in HONORS)
    return ''.join(parts)


def add_tile(tile):
    hand = st.session_state.selected_tiles
    if len(hand)<14 and hand.count(tile)<4:
        hand.append(tile)
        st.session_state.analysis_result = None


def undo_tile():
    if st.session_state.selected_tiles:
        st.session_state.selected_tiles.pop()
    st.session_state.analysis_result = None


def clear_tiles():
    st.session_state.selected_tiles = []
    st.session_state.analysis_result = None


def set_sample():
    st.session_state.selected_tiles = ['1m','4m','7m','2p','5p','8p','3s','6s','9s','東','南','白','中','5m']
    st.session_state.analysis_result = None


def show_tiles(tiles):
    if not tiles:
        st.info('下の牌ボタンを押して手牌を作ってください。')
        return
    cards = ''.join(
        '<span class="mahjong-tile"><span class="symbol">'+html.escape(tile_symbol(t))+'</span>'
        '<span class="fallback">'+html.escape(tile_label(t))+'</span></span>'
        for t in tiles
    )
    st.markdown('<div class="tile-strip">'+cards+'</div>', unsafe_allow_html=True)


st.title('🀄 麻雀初心者支援システム')
st.write('牌をタップして14枚選び、アガリ形に近づけるための打牌候補を確認できます。')
st.caption('牌の記号は端末のフォントによって表示が異なります。小さな文字も併記しています。')

selected = st.session_state.selected_tiles
st.subheader(f'現在の手牌：{len(selected)} / 14枚')
show_tiles(selected)
if selected:
    st.caption('入力データ：'+to_hand_text(selected))

left, middle, right = st.columns(3)
left.button('↩ 1枚戻す', on_click=undo_tile, disabled=not selected, use_container_width=True)
middle.button('すべて消す', on_click=clear_tiles, disabled=not selected, use_container_width=True)
right.button('例を入力', on_click=set_sample, use_container_width=True)

st.divider()
st.subheader('牌を選択')
st.caption('同じ牌は最大4枚。14枚選ぶと追加できなくなります。')
for heading, suit, base, suffix in SUITS:
    st.markdown(f'**{heading}**')
    cols = st.columns(9, gap='small')
    for n, col in enumerate(cols, 1):
        tile = f'{n}{suit}'
        with col:
            st.button(f'{chr(base+n-1)}\n{n}{suffix}', key=f'pick_{tile}',
                      on_click=add_tile, args=(tile,),
                      disabled=len(selected)>=14 or selected.count(tile)>=4,
                      use_container_width=True)

st.markdown('**字牌（ジハイ）**')
cols = st.columns(7, gap='small')
for tile, col in zip(HONORS, cols):
    with col:
        st.button(f'{tile_symbol(tile)}\n{tile}', key=f'pick_{tile}',
                  on_click=add_tile, args=(tile,),
                  disabled=len(selected)>=14 or selected.count(tile)>=4,
                  use_container_width=True)

st.divider()
if st.button('打牌候補を分析する', type='primary', disabled=len(selected)!=14, use_container_width=True):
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
        st.markdown(f'### {tile_symbol(tile)} {tile_label(tile)} を切る')
        a,b = st.columns(2)
        a.metric('向聴数', 'テンパイ' if shanten==0 else f'{shanten}向聴')
        b.metric('有効牌（理論値）', f'{total}枚')
        st.info('推薦理由：'+reason)
        if improving:
            st.write('**有効牌候補：** '+ '、'.join(f'{tile_label(t)}（{n}枚）' for t,n in improving))
        st.subheader('上位5件の比較')
        for pos, item in enumerate(ranked[:5],1):
            t,s,count,tiles,score,why,future = item
            label = 'テンパイ' if s==0 else f'{s}向聴'
            with st.expander(f'{pos}位：{tile_label(t)}を切る｜{label}｜有効牌{count}枚', expanded=(pos==1)):
                st.write('**理由：** '+why)
                st.write(f'将来の形の伸び：{future}点 ／ 現在の形：{score}点')
                st.write('**有効牌候補：** '+ ('、'.join(f'{tile_label(x)}（{n}枚）' for x,n in tiles) if tiles else 'なし'))
        st.caption('同点の候補には実質的な優劣がない場合があります。')

st.divider()
st.caption('※通常形（4面子1雀頭）のみ対象。七対子・国士無双は対象外です。')
st.caption('※他家の動向、ドラ、役、鳴き、巡目は考慮していません。アガリには原則として役が必要です。')
st.caption('※有効牌枚数は自分の手牌以外に残る理論上の枚数です。')
st.caption('※評価点は独自指標であり、アガリ確率や最善の打牌を保証しません。')
