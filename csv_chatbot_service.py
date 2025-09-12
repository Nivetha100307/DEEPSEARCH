#!/usr/bin/env python3
"""
CSV Chatbot Service for KMRL Document Management System
This service provides AI-powered CSV data analysis using Ollama
"""

import json
import sys
import pandas as pd
import ollama
import traceback
from io import StringIO

def get_system_prompt(df):
    """Generates the system prompt for the local AI model based on the DataFrame."""
    df_head_str = df.head().to_string()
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

def process_csv_query(csv_data, query):
    """Process a CSV query using Ollama AI"""
    try:
        # Check if Ollama is running
        try:
            ollama.list()
        except Exception:
            return {
                "success": False,
                "error": "Ollama is not running. Please make sure Ollama is installed and running on your computer.",
                "result": None
            }

        # Read CSV data
        df = pd.read_csv(StringIO(csv_data))
        
        # Generate system prompt
        system_prompt = get_system_prompt(df)
        
        # Get AI response
        response = ollama.chat(
            model='llama3:8b',
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ]
        )
        
        pandas_code = clean_code(response['message']['content'])
        
        # Process the result
        if pandas_code.startswith("Please specify which column"):
            result = pandas_code
            result_type = "text"
        elif pandas_code == "I can only answer questions about the data.":
            result = pandas_code
            result_type = "text"
        else:
            # Execute the pandas code
            result = eval(pandas_code)
            if isinstance(result, pd.DataFrame):
                result = result.to_dict('records')
                result_type = "dataframe"
            else:
                result = str(result)
                result_type = "text"
        
        return {
            "success": True,
            "result": result,
            "result_type": result_type,
            "pandas_code": pandas_code
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Error processing query: {str(e)}",
            "result": None,
            "traceback": traceback.format_exc()
        }

def analyze_csv_structure(csv_data):
    """Analyze CSV structure and return metadata"""
    try:
        df = pd.read_csv(StringIO(csv_data))
        
        return {
            "success": True,
            "columns": df.columns.tolist(),
            "shape": df.shape,
            "dtypes": {str(k): str(v) for k, v in df.dtypes.to_dict().items()},
            "sample_data": df.head(5).to_dict('records'),
            "numerical_columns": df.select_dtypes(include='number').columns.tolist(),
            "categorical_columns": df.select_dtypes(include='object').columns.tolist()
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Error analyzing CSV: {str(e)}"
        }

def main():
    """Main function to handle command line input"""
    try:
        # Read input from stdin
        input_data = json.loads(sys.stdin.read())
        
        action = input_data.get('action')
        
        if action == 'analyze':
            csv_data = input_data.get('csv_data')
            result = analyze_csv_structure(csv_data)
        elif action == 'query':
            csv_data = input_data.get('csv_data')
            query = input_data.get('query')
            result = process_csv_query(csv_data, query)
        else:
            result = {
                "success": False,
                "error": "Invalid action. Use 'analyze' or 'query'"
            }
        
        # Output result as JSON
        print(json.dumps(result, indent=2))
        
    except Exception as e:
        error_result = {
            "success": False,
            "error": f"Service error: {str(e)}",
            "traceback": traceback.format_exc()
        }
        print(json.dumps(error_result, indent=2))

if __name__ == "__main__":
    main()
