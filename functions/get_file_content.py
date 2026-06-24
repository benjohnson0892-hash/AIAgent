import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read file contents",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Read file contents",
            ),
        },
        required=["file_path"]
    ),
)


def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if os.path.commonpath([abs_working_dir, target_file]) != abs_working_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        Max_Chars = 10000
        with open(target_file, "r") as f:
            file_content_string = f.read(Max_Chars)
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {Max_Chars} characters]'
                return file_content_string
            return file_content_string

    except Exception as e:
        return f"Error: {e}"