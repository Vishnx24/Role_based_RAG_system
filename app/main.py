import streamlit as st

from app.rag import search
from app.guidline import validate_query


st.set_page_config(
    page_title="Role-Based RAG",
    page_icon="🔐"
)

st.title("🔐 Role-Based RAG Company Assistant")

role = st.selectbox(
    "Select your role",
    [
        "employee",
        "hr",
        "finance",
        "engineering",
        "admin"
    ]
)

question = st.text_input(
    "Ask a question about company documents"
)


if st.button("Search") and question:

    valid, message = validate_query(question)

    if not valid:

        st.error(message)

    else:

        with st.spinner("Searching authorized documents..."):

            result = search(
                question,
                role
            )

        if result["blocked"]:

            st.warning(result["answer"])

        else:

            st.subheader("Answer")

            st.write(result["answer"])

            st.subheader("Sources")

            for source in result["sources"]:

                st.write("📄", source)