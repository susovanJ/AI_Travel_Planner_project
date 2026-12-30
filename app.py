"""UI for TravelMate AI. Run: streamlit run app.py"""
import os
import time
import streamlit as st
from agent.travel_agent import run_agent   # also loads .env and adds the project folder
from tools.pdf_tools import make_pdf, short_links

st.set_page_config(
    page_title="TravelMate AI", 
    page_icon="✈️"
)

st.session_state.setdefault("history", [])    # messages for the agent
st.session_state.setdefault("messages", [])   # messages shown on screen

# Put Streamlit Secrets into environment variables (no secrets file on your PC is fine)
try:
    for name, value in st.secrets.items():
        os.environ[name] = str(value)
except FileNotFoundError:
    pass

# ---------- Sidebar ----------
with st.sidebar:
    st.title("✈️ :blue[TravelMate] AI")
    st.caption("Your smart travel planner")
    st.button("➕ New chat", 
        on_click=st.session_state.clear,
        type="primary", 
        use_container_width=True
    )
    st.divider()

    st.subheader("I can plan", anchor=False)
    st.markdown("✈️ Flights  \n🚆 Trains  \n🚌 Buses  \n🏨 Hotels  \n📍 Places  \n💰 Budget")

question = st.chat_input("Where do you want to travel?") or st.session_state.pop("prompt", None)

# ---------- Welcome screen ----------
if not st.session_state.messages and not question:
    st.title(":rainbow[Explore the World with AI] 🌏", anchor=False)
    st.markdown("##### Tell me your city, date and days. I will plan the rest.")
    st.markdown(":blue-badge[Tickets] :green-badge[Hotels] "
                ":orange-badge[Day plan] :violet-badge[PDF]")

    trips = [("🏖️", "Goa", ":blue-background[Beaches and sunsets]"),
             ("🏙️", "Dubai", ":orange-background[Skyline and desert safari]"),
             ("🗼", "Paris", ":violet-background[Art, food and the Eiffel Tower]"),
             ("🌴", "Bali", ":green-background[Temples and beaches]")]
    columns = st.columns(2) + st.columns(2)
    for column, (icon, city, line) in zip(columns, trips):
        with column.container(border=True):
            st.subheader(f"{icon} {city}", anchor=False)
            st.markdown(line)
            st.button(f"Plan {city} trip", key=city, on_click=st.session_state.update,
                      kwargs={"prompt": f"Plan a trip to {city}"}, use_container_width=True)

# ---------- Chat ----------
for number, message in enumerate(st.session_state.messages):
    avatar = "👤" if message["role"] == "user" else "🤖"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(short_links(message["text"]).replace("$", "\\$").replace("\n", "  \n"))

        if message.get("pdf"):
            file_name, data = message["pdf"]
            st.divider()
            st.markdown("🎉 :green[**Your travel plan is ready!**]")
            st.download_button("📄 Download PDF", data, file_name=file_name,
                               mime="application/pdf", key=f"pdf_{number}",
                               type="primary", use_container_width=True)

# ---------- New message ----------
if question:
    with st.chat_message("user", avatar="👤"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="🤖"):
        try:
            with st.spinner("Planning your journey..."):
                history = run_agent(st.session_state.history
                                    + [{"role": "user", "content": question}])
        except Exception as error:
            st.error(f"Something went wrong: {error}")
            st.stop()

        answer = history[-1].content
        shown = short_links(answer).replace("$", "\\$").replace("\n", "  \n")
        # show the answer word by word, like typing
        st.write_stream(time.sleep(0.01) or word + " " for word in shown.split(" "))

    pdf = None
    if "DAY WISE PLAN" in answer:
        city = answer.partition("TRIP CITY:")[2].split("\n")[0].strip(" *") or "Trip"
        file_name = f"{city.replace(' ', '_').replace('/', '_')}_plan.pdf"
        pdf = (file_name, make_pdf(city, answer))

    st.session_state.history = history
    st.session_state.messages.append({"role": "user", "text": question})
    st.session_state.messages.append({"role": "assistant", "text": answer, "pdf": pdf})
    st.rerun()