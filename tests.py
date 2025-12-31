import os
from functions.run_python_file import run_python_file

def test(working_directory, file_path, args=[]):
    
    print(f"Result for '{os.path.join(working_directory, file_path)}' script with arguments {', '.join(args)}:")
    print(run_python_file(working_directory, file_path, args))
    print()
    

def main():
    # test_cases are of the form (directory, file_path, args)
    test_cases = [
        ("calculator", "main.py", []),
        ("calculator", "main.py", ["3 + 5"]),
        ("calculator", "tests.py", []),
        ("calculator", "../main.py", []),
        ("calculator", "nonexistent.py", []),
        ("calculator", "lorem.txt", [])
        ]
    
    print()

    for working_directory, file_path, args in test_cases:
        test(working_directory, file_path, args)


if __name__ == "__main__":
    main()
