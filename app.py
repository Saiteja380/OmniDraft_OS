import streamlit as st
import requests
import os
import glob
import pandas as pd

st.set_page_config(page_title="OmniDraft OS", page_icon="🤖", layout="centered")

st.title("🤖 OmniDraft OS")
st.subheader("Autonomous Business Document Generation")
st.markdown("---")

# --- Create Tabs ---
tab1, tab2 = st.tabs(["🚀 Generate Document", "📜 Execution History"])

# ==========================================
# TAB 1: Document Generation
# ==========================================
with tab1:
    user_prompt = st.text_area(
        "Enter your document requirements:", 
        placeholder="e.g., Draft a product specification document for a brand new 'Smart Coffee Mug'...",
        height=150
    )

    if st.button("Initialize Agent Execution", type="primary"):
        if not user_prompt.strip():
            st.warning("⚠️ Please provide a prompt for the agent.")
        else:
            with st.spinner("Agent is reasoning, planning, and drafting your document..."):
                try:
                    response = requests.post("http://127.0.0.1:8000/agent", json={"request": user_prompt})
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.success("✅ Execution Complete: Document successfully generated!")
                        
                        # Serve the generated document
                        docx_files = glob.glob("*.docx")
                        if docx_files:
                            latest_file = max(docx_files, key=os.path.getctime)
                            with open(latest_file, "rb") as file:
                                st.download_button(
                                    label="📄 Download Word Document",
                                    data=file,
                                    file_name=latest_file,
                                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                                )
                        
                        st.markdown("### Agent Execution Summary")
                        st.info(data.get("agent_summary", "No summary provided."))
                    else:
                        st.error(f"❌ API Error: {response.status_code} - {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error("🚨 Connection Failed: Ensure your FastAPI server is running.")

# ==========================================
# TAB 2: Database History
# ==========================================
with tab2:
    st.markdown("### Audit Trail: Agent Executions")
    if st.button("🔄 Refresh History"):
        try:
            history_response = requests.get("http://127.0.0.1:8000/history")
            if history_response.status_code == 200:
                history_data = history_response.json()
                if history_data:
                    # Convert JSON to a clean Pandas DataFrame for Streamlit
                    df = pd.DataFrame(history_data)
                    st.dataframe(df, use_container_width=True, hide_index=True)
                else:
                    st.info("No executions logged yet.")
            else:
                st.error("Failed to fetch history.")
        except requests.exceptions.ConnectionError:
             st.error("🚨 Connection Failed: Ensure your FastAPI server is running.")