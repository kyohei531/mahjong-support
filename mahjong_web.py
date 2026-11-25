"""麻雀初心者支援システム：Streamlit Web UI
同じフォルダに mahjong_shanten_v3.py を置いてください。
起動: python -m streamlit run mahjong_web.py
"""
import streamlit as st

try:
    from mahjong_shanten_v3 import parse_hand, recommendations
except ImportError:
    st.error('mahjong_shanten_v3.py が見つかりません。mahjong_web.py と同じフォルダに置いてください。')
    st.stop()

st.set_page_config(page_title='麻雀初心者支援', page_icon='🀄', layout='centered')
st.title('🀄 麻雀初心者支援システム')
st.write('ツモ牌を含めた14枚の手牌から、アガリ形に近づけるための打牌候補を比較します。')

with st.form('hand_form'):
    hand_text = st.text_input('手牌を入力（14枚）', value='147m258p369s東南白中5m', help='m＝萬子、p＝筒子、s＝索子。字牌は東南西北白發中で入力します。')
    submitted = st.form_submit_button('打牌候補を分析する', type='primary', use_container_width=True)

st.caption('入力例：123m456p789s東東白白中')

if submitted:
    try:
        hand = parse_hand(hand_text)
    except ValueError as exc:
        st.error(f'入力エラー：{exc}')
    else:
        with st.spinner('分析中です。少しお待ちください…'):
            ranked = recommendations(hand)
        if not ranked:
            st.warning('打牌候補を表示できませんでした。')
        else:
            top = ranked[0]
            tile, shanten, total, improving, shape, reason, potential = top
            label = 'テンパイ' if shanten == 0 else f'{shanten}向聴'
            st.subheader('おすすめ打牌（1位）')
            st.metric('切る牌', tile)
            a, b = st.columns(2)
            a.metric('向聴数', label)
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
st.caption('※有効牌枚数は自分の手牌以外に残る理論上の枚数で、実際に山に残っている枚数ではありません。')
st.caption('※評価点は独自指標であり、アガリ確率や最善の打牌を保証するものではありません。')
