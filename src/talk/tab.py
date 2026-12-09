"""Minimal slide deck for a finance audience. Display only; not the wealth model."""

from __future__ import annotations

import html

import streamlit as st

from talk.prices import common_from, load_price_deck, month_label, quarter_label

_CSS = """
<style>
.rvb-talk h2 {
    font-size: 2.05rem;
    font-weight: 560;
    line-height: 1.18;
    margin: 0 0 1.15rem;
}
.rvb-talk ul {
    font-size: 1.22rem;
    line-height: 1.45;
    margin: 0.2rem 0 0.8rem;
    padding-left: 1.2rem;
}
.rvb-talk li { margin: 0.42rem 0; }
.rvb-talk .deck-title {
    font-size: 2.7rem;
    font-weight: 560;
    line-height: 1.12;
    margin: 1.6rem 0 0.8rem;
}
.rvb-talk .deck-sub {
    font-size: 1.35rem;
    line-height: 1.4;
    opacity: 0.8;
    margin: 0 0 0.4rem;
}
.rvb-card {
    border: 1px solid color-mix(in srgb, currentColor 16%, transparent);
    border-radius: 12px;
    padding: 0.15rem 1.15rem 0.3rem;
    min-height: 11rem;
}
.rvb-card.rvb-word {
    min-height: 8rem;
    display: flex;
    align-items: center;
    justify-content: center;
}
.rvb-card.rvb-word p {
    font-size: 1.8rem;
    margin: 1.2rem 0;
    text-align: center;
}
</style>
"""


def _title(title: str) -> None:
    st.markdown(
        f'<div class="rvb-talk"><h2>{html.escape(title)}</h2></div>',
        unsafe_allow_html=True,
    )


def _bullets(lines: list[str]) -> None:
    items = "".join(f"<li>{html.escape(line)}</li>" for line in lines)
    st.markdown(f'<div class="rvb-talk"><ul>{items}</ul></div>', unsafe_allow_html=True)


def _word(word: str) -> None:
    st.markdown(
        '<div class="rvb-card rvb-word">'
        f"<p>{html.escape(word)}</p>"
        "</div>",
        unsafe_allow_html=True,
    )


def _slide_title() -> None:
    st.markdown(
        '<div class="rvb-talk">'
        '<div class="deck-title">A home + mortgage,<br>as an investment</div>'
        '<p class="deck-sub">The alternative is a global equity index.</p>'
        '<p class="deck-sub">Fixed-rate amortizing mortgage. Goal: model wealth evolution.</p>'
        "</div>",
        unsafe_allow_html=True,
    )


def _slide_question() -> None:
    _title("Two wealth paths, at one date")
    _bullets(
        [
            "The output is wealth at time N, for two paths that start from the same choice.",
            "Path one: buy the home with a fully fixed-rate amortizing mortgage.",
            "Path two: rent + equity index",
            "Each month, the path with the smaller net outlay invests the difference.",
        ]
    )


def _slide_unknown() -> None:
    _title("Challenge")
    st.markdown(
        '<div class="rvb-talk"><p class="deck-sub">Main drivers:</p></div>',
        unsafe_allow_html=True,
    )
    _bullets(
        [
            "House-price evolution.",
            "Stock-market account evolution.",
        ]
    )
    st.markdown(
        '<div class="rvb-talk"><p class="deck-sub">Good luck.</p></div>',
        unsafe_allow_html=True,
    )


def _slide_goals() -> None:
    _title("New Goals")
    _bullets(
        [
            "at least try. have a clean wealth model that at least gives some reasonable estimates",
            "understand how does a home + mortgage expected to behave as an investment",
            "see how does expected wealth behave with respect to the parameters, how to optimize purchase",
        ]
    )


def _slide_mortgage() -> None:
    _title("Mortgage 101")
    _bullets(
        [
            "fully amortizing loan (no principal at the end)",
            "payment: interest on outstanding principal + some principal",
            "fixed or variable rate",
            "collateral: home",
        ]
    )


def _slide_worth() -> None:
    _title("What a home is worth")
    _bullets(
        [
            "The home price: appreciation + utility",
            "With a mortgage, this is a (highly) leveraged position on that price",
            "two separate positions: an asset paired with a liability",
            'home price = "present value of all future cashflows"...',
        ]
    )


def _slide_unscored() -> None:
    _title("What the model does not score")
    st.caption("These can decide the choice when the two numbers are close.")
    left, right = st.columns(2)
    with left:
        _word("Liquidity")
    with right:
        _word("Diversification")


def _slide_rates() -> None:
    _title("Short term: interest-rate + macro bet")
    _bullets(
        [
            "If rates fall, the house tends to appreciate, and the mortgage may be refinanced.",
            "If real rates rise, house prices come under pressure. The market value of the fixed debt rises, and there is little to do with that gain. It is a hedge, not a position that can be traded.",
        ]
    )


def _slide_inflation() -> None:
    _title("Long term: inflation bet")
    _bullets(
        [
            "House value tracks utility: rent, and what people can pay for a home. Both move with the price level.",
            "The debt is fixed in nominal HUF, so its real burden shrinks when the price level rises.",
        ]
    )
    st.markdown(
        "\n".join(
            [
                "| Scenario | Real rate | Inflation | House (asset) | Fixed mortgage (liability) |",
                "| --- | --- | --- | --- | --- |",
                "| Inflation shock, real rates flat | Flat | Up | Nominal price tends to rise | Real burden falls |",
                "| Hawkish tightening | Up | Down or flat | Pressured | Payment locked; debt value falls |",
                "| Stagflation (central bank behind the curve) | Down or flat | Up | Mixed | Real burden falls |",
                "| Disinflation or deflation | Down | Down | Mixed to weak | Real burden rises |",
            ]
        )
    )


def _slide_currency() -> None:
    _title("HUF exposure, diversification")
    _bullets(
        [
            "Outside the eurozone, inflation tends to be higher and more volatile. In real HUF, that hurts a global equity index if the forint weakens by less than prices rise.",
            "The home plus a fixed HUF mortgage is a hedge for that book.",
            "A weaker HUF is very good for the mortgage. It is a milder story for the house price, including in the capital.",
        ]
    )


def _slide_europe() -> None:
    _title("Hungary and Budapest against the euro area")
    try:
        deck = load_price_deck()
    except (FileNotFoundError, ValueError) as exc:
        st.warning(str(exc))
        return

    real_first, real_last, hu0, hu1, ea0, ea1 = common_from(
        deck.real_hungary, deck.real_euro_area, "2015-01-01"
    )
    nom_first, nom_last, nhu0, nhu1, nea0, nea1 = common_from(
        deck.nominal_hungary, deck.nominal_euro_area, "2015-01-01"
    )
    bp0 = deck.ksh_budapest_real[0]
    bp1 = deck.ksh_budapest_real[-1]
    hu_k0 = deck.ksh_hungary_real[0]
    hu_k1 = deck.ksh_hungary_real[-1]
    st.caption(
        "OECD real house prices, private-consumption deflator, 2015 = 100. "
        "National Hungary, not the city. "
        f"From {quarter_label(real_first)} to {quarter_label(real_last)}: "
        f"Hungary {hu0:.0f} → {hu1:.0f} (×{hu1 / hu0:.2f}), "
        f"euro area {ea0:.0f} → {ea1:.0f} (×{ea1 / ea0:.2f}). "
        "Nominal Eurostat index, total dwellings, same idea: "
        f"Hungary {nhu0:.0f} → {nhu1:.0f} (×{nhu1 / nhu0:.2f}), "
        f"euro area {nea0:.0f} → {nea1:.0f} (×{nea1 / nea0:.2f}), "
        f"{quarter_label(nom_first)} to {quarter_label(nom_last)}. "
        "These are indices, not euros per square metre."
    )
    st.caption(
        "KSH real home-price index, Budapest and Hungary, as published. "
        f"{month_label(deck.ksh_dates[0])} to {month_label(deck.ksh_dates[-1])}: "
        f"Budapest ×{bp1 / bp0:.2f}, Hungary ×{hu_k1 / hu_k0:.2f}. "
        "Over this window the city has moved with the national index, "
        "so the gap versus the euro area is a Hungarian story, not a Budapest-only spike."
    )


_SLIDES: list[tuple[str, object]] = [
    ("A home + mortgage", _slide_title),
    ("Two wealth paths", _slide_question),
    ("Challenge", _slide_unknown),
    ("New Goals", _slide_goals),
    ("Mortgage 101", _slide_mortgage),
    ("What a home is worth", _slide_worth),
    ("What the model does not score", _slide_unscored),
    ("Short term", _slide_rates),
    ("Long term", _slide_inflation),
    ("HUF exposure", _slide_currency),
    ("Budapest and Europe", _slide_europe),
]


def _step(delta: int) -> None:
    current = int(st.session_state.talk_slide)
    st.session_state.talk_slide = min(len(_SLIDES) - 1, max(0, current + delta))


def render_talk_tab() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)
    n_slides = len(_SLIDES)
    if "talk_slide" not in st.session_state:
        st.session_state.talk_slide = 0
    elif int(st.session_state.talk_slide) >= n_slides:
        st.session_state.talk_slide = n_slides - 1

    _pad, mid, _pad_r = st.columns([1, 8, 1])
    with mid:
        prev, menu, nxt = st.columns([1, 6, 1])
        with prev:
            st.button(
                "Previous",
                on_click=_step,
                args=(-1,),
                disabled=int(st.session_state.talk_slide) == 0,
                width="stretch",
                shortcut="Left",
                key="talk_prev",
            )
        with menu:
            st.selectbox(
                "Slide",
                options=list(range(len(_SLIDES))),
                format_func=lambda i: f"{i + 1} / {len(_SLIDES)}    {_SLIDES[i][0]}",
                key="talk_slide",
                label_visibility="collapsed",
            )
        with nxt:
            st.button(
                "Next",
                on_click=_step,
                args=(1,),
                disabled=int(st.session_state.talk_slide) >= len(_SLIDES) - 1,
                width="stretch",
                shortcut="Right",
                key="talk_next",
            )
        _SLIDES[int(st.session_state.talk_slide)][1]()
