# Read open .txt file for the questions

def read_file(filename):
    with open(filename, "r") as file:
        content = file.read
        return content
