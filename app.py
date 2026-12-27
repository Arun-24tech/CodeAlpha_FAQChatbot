"""Chat UI. Run with: python -m streamlit run app.py"""
import streamlit as st

from chatbot import FAQBot

st.set_page_config(page_title="Shop help", page_icon="🛍️")
st.markdown("""
<style>
.block-container {max-width: 760px; padding-top: 2rem;}
.banner {background: #0F6B5C; border-radius: 18px; padding: 1.4rem 1.6rem; margin-bottom: 1rem;}
.banner h1 {color: #fff; font-size: 1.8rem; margin: 0; padding: 0;}
.banner p {color: #D5EDE7; margin: .3rem 0 0;}
[data-testid="stChatMessage"] {background: #fff; border: 1px solid #D9E6E2; border-radius: 14px; padding: 1rem;}
.stButton button {width: 100%; border-radius: 999px;}
</style>
<div class="banner"><h1>🛍️ Shop help</h1><p>Quick answers about orders, delivery, returns and payments.</p></div>
""", unsafe_allow_html=True)

bot = st.cache_resource(FAQBot)()
st.session_state.setdefault("history", [])

QUICK = {
    "📦 Track order": "How can I track my order?",
    "↩️ Returns": "What is your return policy?",
    "💳 Payments": "What payment methods do you accept?",
    "🎧 Contact us": "How can I contact customer support?",
}
clicked = None
for column, (label, question) in zip(st.columns(len(QUICK)), QUICK.items()):
    if column.button(label):
        clicked = question

typed = st.chat_input("Type your question")
prompt = typed or clicked
if prompt:
    answer = bot.match(prompt)[0]
    st.session_state.history += [("user", prompt), ("assistant", answer)]

AVATARS = {"user": "🙂", "assistant": "🛍️"}
welcome = [("assistant", "Hi! Pick a topic above or type your question.")]
for role, message in welcome + st.session_state.history:
    st.chat_message(role, avatar=AVATARS[role]).markdown(message)

if st.session_state.history:
    st.button("Clear chat", on_click=st.session_state.history.clear)
