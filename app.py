"""The screen (UI). AI code is in ai.py. Sheets code is in sheets.py."""
import streamlit as st
from dotenv import load_dotenv

from ai import Lead, LeadError, extract_lead
from sheets import SheetError, save_lead
from notify import NotifyError, notify_n8n

load_dotenv()  # reads .env into environment variables

st.title("Lead follow-up assistant")

transcript = st.text_area(
    "Sales call transcript",
    height=300,
    placeholder="Paste the call transcript here",
)

if st.button("Extract lead details", type="primary"):
    st.session_state.pop("lead", None)  # clear the previous result
    try:
        with st.spinner("Reading the transcript..."):
            st.session_state["lead"] = extract_lead(transcript).model_dump()
        # a new number gives the review form fresh boxes
        st.session_state["version"] = st.session_state.get("version", 0) + 1
        st.session_state["saved"] = False
    except LeadError as error:
        st.error(str(error))

if "lead" in st.session_state:
    lead = st.session_state["lead"]
    levels = ["High", "Medium", "Low"]

    st.subheader("Review before saving")
    # inside a form, nothing reruns until the Save button is clicked
    with st.form(f"review_{st.session_state['version']}"):
        name = st.text_input("Lead name", lead["lead_name"])
        summary = st.text_area("Summary", lead["summary"])
        level = st.selectbox(
            "Interest level", levels, index=levels.index(lead["interest_level"])
        )
        next_steps = st.text_area("Next steps", lead["next_steps"])
        clicked = st.form_submit_button("Save to Google Sheet")

    if clicked:
        if st.session_state["saved"]:
            st.info("Already saved. Extract again to add another row.")
        else:
            # Lead() turns emptied boxes into "Not mentioned"
            edited = Lead(
                lead_name=name,
                summary=summary,
                interest_level=level,
                next_steps=next_steps,
            )
            try:
                with st.spinner("Saving..."):
                    save_lead(edited.model_dump())
                st.session_state["saved"] = True
                st.success("Saved to Google Sheet.")
                try:
                    notify_n8n(edited.model_dump())
                except NotifyError as error:
                    st.warning(str(error))
            except SheetError as error:
                st.error(str(error))