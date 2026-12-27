from src import password_scorer, utils
from src.password_scorer import PasswordScores

import streamlit as st

st.title("Passguard Web Page")
password = st.text_input("Enter Password", type="password")

if not password:
    st.info("Enter a password to be evaluated")
    st.stop()

with st.spinner("Evaluating..."):
    scores = PasswordScores(password)

strength = scores.strength_label()

if strength == "Strong":
    st.success(strength)

if strength == "Medium":
    st.warning(strength)

if strength == "Weak":
    st.error(strength)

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
