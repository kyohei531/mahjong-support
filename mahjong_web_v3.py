
"""麻雀初心者支援システム：手牌固定表示付きの選択式 Web UI。

同じフォルダに mahjong_shanten_v3.py を置く。
起動: python -m streamlit run mahjong_web_v3.py
"""

from collections import Counter
import html

import streamlit as st
from mahjong_shanten_v3 import parse_hand, recommendations


# ==========================================
# 画面設定
# ==========================================

st.set_page_config(
    page_title="麻雀初心者支援",
    page_icon="🀄",
    layout="centered"
)

SUITS = [
    ("萬子（マンズ）", "m", 0x1F007, "萬"),
    ("筒子（ピンズ）", "p", 0x1F019, "筒"),
    ("索子（ソーズ）", "s", 0x1F010, "索"),
]

HONORS = "東南西北白發中"

HONOR_SYMBOLS = {
    "東": "🀀",
    "南": "🀁",
    "西": "🀂",
    "北": "🀃",
    "白": "🀆",
    "發": "🀅",
    "中": "🀄",
}


# ==========================================
# CSS（デザイン・手牌固定表示）
# ==========================================

st.markdown(
    """
<style>

/* ページ全体 */
.block-container {
    padding-top: 1.6rem;
    padding-bottom: 2rem;
}

/* ボタン */
.stButton button {
    min-height: 3.2rem;
    font-size: 1.05rem;
    padding: 0.35rem 0.1rem;
}

/* 選択した手牌の表示 */
.tile-strip {
    display: flex;
    flex-wrap: nowrap;
    gap: 5px;
    padding: 10px;
    border-radius: 10px;
    background: #e8f3ec;
    overflow-x: auto;
    overflow-y: hidden;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: thin;
}

/* 麻雀牌 */
.mahjong-tile {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;

    flex: 0 0 auto;

    width: 46px;
    height: 64px;

    border: 1px solid #a3b6a6;
    border-bottom: 5px solid #9ab59f;
    border-radius: 5px;

    background: white;
    color: #162c23;

    box-shadow: 0 2px 2px #0002;
}

/* 牌の記号 */
.mahjong-tile .symbol {
    font-size: 31px;
    line-height: 1.1;
    font-family:
        "Segoe UI Symbol",
        "Noto Sans Symbols 2",
        sans-serif;
}

/* 牌の補助文字 */
.mahjong-tile .fallback {
    font-size: 11px;
    color: #415d4c;
}

/* ========================================
   新機能：選択中の手牌を上部に固定
   ======================================== */

.st-key-sticky_hand {
    position: sticky;
    top: 0;
    z-index: 1000;

    background: #ffffff;

    padding: 8px 10px;
    border-radius: 10px;

    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.12);
}

/* 固定エリアの文字 */
.st-key-sticky_hand p {
    margin-bottom: 0;
}

/* ダークモード対応 */
@media (prefers-color-scheme: dark) {
    .st-key-sticky_hand {
        background: #202020;
        color: white;
    }
}

/* ========================================
   スマホ向け表示
   ======================================== */

@media (max-width: 480px) {

    .block-container {
        padding-top: 1rem;
    }

    .stButton button {
        font-size: 0.86rem;
        min-height: 2.8rem;
    }

    .st-key-sticky_hand {
        padding: 6px;
        border-radius: 8px;
    }

    .tile-strip {
        gap: 3px;
        padding: 6px;
    }

    .mahjong-tile {
        width: 35px;
        height: 49px;
    }

    .mahjong-tile .symbol {
        font-size: 24px;
    }

    .mahjong-tile .fallback {
        font-size: 9px;
    }
}

</style>
""",
    unsafe_allow_html=True
)


# ==========================================
# セッション状態
# ==========================================

if "selected_tiles" not in st.session_state:
    st.session_state.selected_tiles = []

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None


# ==========================================
# 牌に関する関数
# ==========================================

def tile_symbol(tile):
    """牌をUnicodeの麻雀牌記号に変換する。"""

    if tile in HONOR_SYMBOLS:
        return HONOR_SYMBOLS[tile]

    n = int(tile[0])
    suit = tile[1]

    base = {
        "m": 0x1F007,
        "p": 0x1F019,
        "s": 0x1F010,
    }[suit]

    return chr(base + n - 1)


def tile_label(tile):
    """牌の補助表示文字を返す。"""

    if tile in HONORS:
        return tile

    return tile[0] + {
        "m": "萬",
        "p": "筒",
        "s": "索",
    }[tile[1]]


def to_hand_text(tiles):
    """選択した牌を解析用の文字列に変換する。"""

    counts = Counter(tiles)
    parts = []

    for suit in "mps":

        nums = "".join(
            str(n) * counts[f"{n}{suit}"]
            for n in range(1, 10)
        )

        if nums:
            parts.append(nums + suit)

    parts.extend(
        tile * counts[tile]
        for tile in HONORS
    )

    return "".join(parts)


# ==========================================
# 牌の操作
# ==========================================

def add_tile(tile):
    """牌を1枚追加する。"""

    hand = st.session_state.selected_tiles

    if len(hand) < 14 and hand.count(tile) < 4:
        hand.append(tile)
        st.session_state.analysis_result = None


def undo_tile():
    """最後に選択した牌を1枚戻す。"""

    if st.session_state.selected_tiles:
        st.session_state.selected_tiles.pop()

    st.session_state.analysis_result = None


def clear_tiles():
    """選択した牌をすべて消す。"""

    st.session_state.selected_tiles = []
    st.session_state.analysis_result = None


def set_sample():
    """サンプルの14枚を入力する。"""

    st.session_state.selected_tiles = [
        "1m", "4m", "7m",
        "2p", "5p", "8p",
        "3s", "6s", "9s",
        "東", "南", "白", "中",
        "5m"
    ]

    st.session_state.analysis_result = None


# ==========================================
# 手牌表示
# ==========================================

def show_tiles(tiles):
    """選択した牌をグラフィカルに表示する。"""

    if not tiles:
        st.caption(
            "下の牌ボタンを押して手牌を作ってください。"
        )
        return

    cards = "".join(
        '<span class="mahjong-tile">'
        '<span class="symbol">'
        + html.escape(tile_symbol(t))
        + '</span>'
        '<span class="fallback">'
        + html.escape(tile_label(t))
        + '</span>'
        '</span>'
        for t in tiles
    )

    st.markdown(
        '<div class="tile-strip">'
        + cards
        + '</div>',
        unsafe_allow_html=True
    )


# ==========================================
# タイトル
# ==========================================

st.title("🀄 麻雀初心者支援システム")

st.write(
    "牌をタップして14枚選び、"
    "アガリ形に近づけるための"
    "打牌候補を確認できます。"
)

st.caption(
    "牌の記号は端末のフォントによって"
    "表示が異なります。"
    "小さな文字も併記しています。"
)


# ==========================================
# 新機能：固定表示される手牌
# ==========================================

selected = st.session_state.selected_tiles

with st.container(key="sticky_hand"):

    st.markdown(
        f"**🀄 現在の手牌：{len(selected)} / 14枚**"
    )

    show_tiles(selected)


# 解析用の入力文字列
if selected:
    st.caption(
        "入力データ：" + to_hand_text(selected)
    )


# ==========================================
# 操作ボタン
# ==========================================

left, middle, right = st.columns(3)

left.button(
    "↩ 1枚戻す",
    on_click=undo_tile,
    disabled=not selected,
    use_container_width=True
)

middle.button(
    "すべて消す",
    on_click=clear_tiles,
    disabled=not selected,
    use_container_width=True
)

right.button(
    "例を入力",
    on_click=set_sample,
    use_container_width=True
)


st.divider()


# ==========================================
# 牌選択エリア
# ==========================================

st.subheader("牌を選択")

st.caption(
    "同じ牌は最大4枚。"
    "14枚選ぶと追加できなくなります。"
)


# 萬子・筒子・索子
for heading, suit, base, suffix in SUITS:

    st.markdown(f"**{heading}**")

    cols = st.columns(9, gap="small")

    for n, col in enumerate(cols, 1):

        tile = f"{n}{suit}"

        with col:

            st.button(
                f"{chr(base + n - 1)}\n{n}{suffix}",
                key=f"pick_{tile}",
                on_click=add_tile,
                args=(tile,),
                disabled=(
                    len(selected) >= 14
                    or selected.count(tile) >= 4
                ),
                use_container_width=True
            )


# 字牌
st.markdown("**字牌（ジハイ）**")

cols = st.columns(7, gap="small")

for tile, col in zip(HONORS, cols):

    with col:

        st.button(
            f"{tile_symbol(tile)}\n{tile}",
            key=f"pick_{tile}",
            on_click=add_tile,
            args=(tile,),
            disabled=(
                len(selected) >= 14
                or selected.count(tile) >= 4
            ),
            use_container_width=True
        )


st.divider()


# ==========================================
# 打牌候補の分析
# ==========================================

if st.button(
    "打牌候補を分析する",
    type="primary",
    disabled=len(selected) != 14,
    use_container_width=True
):

    try:

        hand = parse_hand(
            to_hand_text(
                st.session_state.selected_tiles
            )
        )

        with st.spinner("分析中です…"):

            st.session_state.analysis_result = (
                recommendations(hand)
            )

    except ValueError as exc:

        st.session_state.analysis_result = None
        st.error(f"入力エラー：{exc}")


# ==========================================
# 分析結果の表示
# ==========================================

ranked = st.session_state.analysis_result

if ranked is not None:

    if not ranked:

        st.warning(
            "打牌候補を表示できませんでした。"
        )

    else:

        (
            tile,
            shanten,
            total,
            improving,
            shape,
            reason,
            potential
        ) = ranked[0]

        # 1位の打牌候補
        st.subheader("おすすめ打牌（1位）")

        st.markdown(
            f"### {tile_symbol(tile)} "
            f"{tile_label(tile)} を切る"
        )

        a, b = st.columns(2)

        a.metric(
            "向聴数",
            "テンパイ"
            if shanten == 0
            else f"{shanten}向聴"
        )

        b.metric(
            "有効牌（理論値）",
            f"{total}枚"
        )

        st.info(
            "推薦理由：" + reason
        )

        if improving:

            st.write(
                "**有効牌候補：** "
                + "、".join(
                    f"{tile_label(t)}（{n}枚）"
                    for t, n in improving
                )
            )

        # 上位5件
        st.subheader("上位5件の比較")

        for pos, item in enumerate(
            ranked[:5], 1
        ):

            (
                t,
                s,
                count,
                tiles,
                score,
                why,
                future
            ) = item

            label = (
                "テンパイ"
                if s == 0
                else f"{s}向聴"
            )

            with st.expander(
                f"{pos}位："
                f"{tile_label(t)}を切る｜"
                f"{label}｜"
                f"有効牌{count}枚",
                expanded=(pos == 1)
            ):

                st.write(
                    "**理由：** " + why
                )

                st.write(
                    f"将来の形の伸び：{future}点"
                    f" ／ 現在の形：{score}点"
                )

                st.write(
                    "**有効牌候補：** "
                    + (
                        "、".join(
                            f"{tile_label(x)}（{n}枚）"
                            for x, n in tiles
                        )
                        if tiles
                        else "なし"
                    )
                )

        st.caption(
            "同点の候補には実質的な優劣が"
            "ない場合があります。"
        )


# ==========================================
# 注意事項
# ==========================================

st.divider()

st.caption(
    "※通常形（4面子1雀頭）のみ対象。"
    "七対子・国士無双は対象外です。"
)

st.caption(
    "※他家の動向、ドラ、役、鳴き、巡目は"
    "考慮していません。"
    "アガリには原則として役が必要です。"
)

st.caption(
    "※有効牌枚数は自分の手牌以外に残る"
    "理論上の枚数です。"
)

st.caption(
    "※評価点は独自指標であり、"
    "アガリ確率や最善の打牌を保証しません。"
)
