# Read open .txt file for the questions

# def read_file(filename):
#     try:
#         with open(filename, "r") as file:
#             content = file.read()
#             return content
#     except FileNotFoundError:
#         return f"Error: '{filename}' file not found." 


def get_file_content(filename):
    try:
        with open(filename, "r") as file:
            content = file.read()
            return content
    except FileNotFoundError:
        return f"Error: '{filename}' file not found."