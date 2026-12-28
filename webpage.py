from src import password_scorer, utils
from src.password_scorer import PasswordScores

from streamlit.components.v2 import component
import streamlit as st
import json


def clear_pass():
    st.session_state.password = ""


def set_password():
    def get_pass(password: str) -> PasswordScores: 
        return PasswordScores(password)

    password = "1"
    password_score = get_pass(password)


    with st.spinner("Generating secure password..."):
        while password_score.common_password != 0 or password == "1":
            password = utils.generate_password(
                st.session_state.num_words,
                st.session_state.seperator_char,
                st.session_state.upper,
                st.session_state.nums,
            )
            password_score = PasswordScores(password)

            if not st.session_state.guarentee:
                break

    st.session_state.password = password


st.title("Passguard Web Page")

password = st.text_input("Password", type="password", key="password")

gen_left, gen_right, copy = st.columns([2, 1, 1])
with gen_left.popover("Generation Options", width="stretch"):
    st.slider("Number of words", 1, 5, 3, key="num_words")
    st.selectbox(
        "Seperator",
        ["[-] Hyphen", "[_] Underscore", "[,] Comma", "[.] Dot", "[ ] Space"],
        key="seperator_char",
    )
    pl, pr = st.columns(2)
    pl.checkbox("Uppercase", width="stretch", key="upper", value=True)
    pr.checkbox("Numbers", width="stretch", key="nums", value=True)
    st.checkbox("Guarentee secure", key="guarentee")
    st.warning("Longer word count can take a while to generate a secure password")

gen_right.button("Generate Password", on_click=set_password, width="stretch")

with copy:
    component(
        "copy_password",
        html="<button>📋 Copy password</button>",
        css="button { width: 100%; padding: 0.5rem; cursor: pointer; }",
        js="""
        export default ({ data, parentElement }) => {
            const button = parentElement.querySelector("button");
            button.textContent = "📋 Copy password";
            button.onclick = async () => {
                try {
                    await navigator.clipboard.writeText(data);
                    button.textContent = "✅ Copied";
                } catch {
                    button.textContent = "❌ Copy failed";
                }
            };
        };
        """,
    )(data=password)


if not password:
    st.info("Enter a password to be evaluated")
    st.stop()

with st.spinner("Evaluating..."):
    scores = PasswordScores(password)

strength = scores.strength_label()

score = max(0, min(scores.total_score(), 6))  # penalties can go below 0
colour = {"Strong": "green", "Medium": "orange", "Weak": "red"}[strength]

st.progress(score / 6, text=f":{colour}[{strength}]")


st.subheader("Hints")
hints = {
    "Uppercase": scores.uppercase_score,
    "Lowercase": scores.lowercase_score,
    "Numeric": scores.digit_score,
    "Special": scores.special_char_score,
}
for column, (name, found) in zip(st.columns(len(hints)), hints.items()):
    column.markdown(f"{'✅' if found else '❌'} {name}")

if scores.length_score == -2:
    st.error("Password is too short")
if scores.length_score == 0:
    st.warning("Password length is good, but 16+ is recommended")
if scores.length_score == 2:
    st.success("Password length is secure")

st.subheader("Warnings")
if scores.year_check_score:
    st.warning("Password contains a year")
if scores.repeating_char:
    st.warning("Password contains repeating characters")
if scores.consecutive_pattern_score:
    st.warning("Password contains consecutive characters")
if scores.keyboard_pattern_score:
    st.warning("Password contains a keyboard pattern")
if scores.common_password:
    st.error("Password contains a common word")
if scores.been_pwned:
    st.error(f"Password has been breached {scores.been_pwned * -1} times")

st.subheader("Entropy")

guess_time = utils.format_time(pow(2, scores.entropy_score - 1) // 10_000_000_000)

left, right = st.columns([1, 2])
left.metric("Estimated Entropy", f"{scores.entropy_score} bits")
right.metric("Estimated time to guess at 10 billion guesses/sec", f"{guess_time}")
st.info("Time estimate is reduced by patterns and wordlists\n")
