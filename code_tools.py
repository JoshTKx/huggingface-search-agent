from codeinterpreterapi import CodeInterpreterSession

interpreter = CodeInterpreterSession()

@tool

def execute_code(code: str, language: str = "python") -> str:
    """Execute code in a given language (Python, Java, SQL) and return results

    Args:
        code (str): The source code to execute.
        language (str): The language of the code. Supported: "python", "sql", "java".
    Returns:
        A string summarizing the execution results (stdout, stderr, errors, plots, dataframes if any).
    """

    result = interpreter.execute_code(code, language=language)
    return str(result.get("result")).strip()

    