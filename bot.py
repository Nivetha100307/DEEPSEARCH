import streamlit as st
import pandas as pd
import ollama # The library for running local models

# --- Page Configuration ---
st.set_page_config(
    page_title="Local AI CSV Chatbot",
    page_icon="🤖",
    layout="centered"
)

# --- App Title ---
st.title("🤖 Free, Local AI-Powered CSV Chatbot")
st.write("This chatbot uses Llama 3 running on your computer. No API key needed!")

# --- Helper Functions ---
def get_system_prompt(df):
    """Generates the system prompt for the local AI model based on the DataFrame."""
    df_head_str = df.head().to_string()
    # Get a list of numerical columns for the prompt
    numerical_columns = df.select_dtypes(include='number').columns.tolist()

    return f"""
    You are an expert Python data analyst specializing in the pandas library. Your task is to act as a code generation engine.
    You will be given a user's natural language query and the schema of a pandas DataFrame.
    The DataFrame is named `df`.

    Your ONLY output must be a single line of executable Python code using the pandas DataFrame to answer the user's question.

    RULES:
    1. The DataFrame is ALWAYS named `df`.
    2. DO NOT output any explanation, commentary, or any text other than the Python code.
    3. DO NOT wrap your code in markdown backticks (```python ... ``` or ``` ... ```).
    4. Your code must be a single line that can be executed by Python's `eval()` function.
    5. If the user's query cannot be answered by the data or is conversational (e.g., "hello"), output the string: "I can only answer questions about the data."

    CODE GENERATION LOGIC:

    A) For simple lookups:
       - "nayantara's department" -> `df[df['Name'].str.contains('Nayantara', case=False)][['Department']]`
       - "show all software engineer details" -> `df[df['Job Role'].str.contains('Software Engineer', case=False)]`

    B) For numerical comparisons:
       - "show users with Performance Score greater than 98" -> `df[df['Performance Score'] > 98]`
       - If the column is not specified (e.g., 'greater than 98'), output the string: "Please specify which column you are referring to for the numerical comparison (e.g., '{numerical_columns[0]} > 98')."

    C) For multiple conditions (AND logic):
       - "show software engineers in the IT department" -> `df[(df['Job Role'].str.contains('Software Engineer', case=False)) & (df['Department'].str.contains('IT', case=False))]`
       - Each condition MUST be enclosed in parentheses `()` and combined with the `&` operator.

    D) For multiple conditions (OR logic):
       - "show me people from sales or marketing" -> `df[(df['Department'].str.contains('Sales', case=False)) | (df['Department'].str.contains('Marketing', case=False))]`

    CRITICAL REMINDERS:
    - String methods like `.str.contains()` can only be applied to a single column (a pandas Series, e.g., `df['Name']`), never to the whole DataFrame `df`.
    - Always return a DataFrame where possible (use double brackets `[['Column']]` when selecting one column).

    Here is the schema of the DataFrame:
    Columns: {', '.join(df.columns)}
    First 5 rows:
    {df_head_str}
    """

def clean_code(code_string):
    """Cleans the AI's response to extract only the Python code."""
    if "```python" in code_string:
        code_string = code_string.split("```python")[1]
    if "```" in code_string:
        code_string = code_string.split("```")[0]
    return code_string.strip()

def reset_app():
    """Clears the session state to allow for a new file upload."""
    st.session_state.clear()
    st.rerun()

# --- Main App Logic ---
# Check if Ollama is running
try:
    ollama.list()
    st.session_state.ollama_running = True
except Exception:
    st.error("Ollama is not running. Please make sure the Ollama application is running on your computer and restart this app.")
    st.session_state.ollama_running = False

if st.session_state.get("ollama_running", False):
    if 'df' not in st.session_state:
        st.subheader("1. Upload Your CSV File")
        uploaded_file = st.file_uploader(
            "Choose a CSV file to begin.", type="csv", label_visibility="collapsed"
        )
        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
                st.session_state.df = df
                st.session_state.filename = uploaded_file.name
                st.session_state.messages = [
                    {"role": "assistant", "content": "File uploaded successfully! Ask me anything about your data."}
                ]
                st.rerun()
            except Exception as e:
                st.error(f"Error reading the file: {e}")
    else:
        # --- CHATBOT INTERFACE ---
        col1, col2 = st.columns([3, 1])
        with col1:
            st.subheader(f"Chatting with `{st.session_state.filename}`")
        with col2:
            st.button("Upload New File", on_click=reset_app, use_container_width=True)

        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                if isinstance(message["content"], pd.DataFrame):
                    st.dataframe(message["content"])
                else:
                    st.markdown(message["content"])
        
        if prompt := st.chat_input("Ask a question about your data..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        # Use the specific local llama3:8b model via Ollama
                        response = ollama.chat(
                            model='llama3:8b', # Use the specific 8B model
                            messages=[
                                {"role": "system", "content": get_system_prompt(st.session_state.df)},
                                {"role": "user", "content": prompt}
                            ]
                        )
                        pandas_code = clean_code(response['message']['content'])

                        if pandas_code.startswith("Please specify which column"):
                             result = pandas_code
                        elif pandas_code == "I can only answer questions about the data.":
                            result = pandas_code
                        else:
                            df = st.session_state.df
                            result = eval(pandas_code)

                        st.session_state.messages.append({"role": "assistant", "content": result})
                        st.rerun()
                    except Exception as e:
                        error_message = f"Sorry, I couldn't process that. Please try rephrasing.\n\n**Debug Info:** {e}"
                        st.error(error_message)
                        st.session_state.messages.append({"role": "assistant", "content": error_message})