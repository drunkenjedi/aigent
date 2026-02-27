from config import MAX_CHARS
from functions.get_file_content import get_file_content


def main():
    content = get_file_content("calculator", "lorem.txt")
    print("Result for 'lorem.txt':")
    if content.startswith("Error:"):
        print(content)
    else:
        truncation_message = (
            f'[...File "lorem.txt" truncated at {MAX_CHARS} characters]'
        )
        print(f"Length: {len(content)}")
        print(f"Truncated: {content.endswith(truncation_message)}")
        print(f"Tail: {content[-len(truncation_message) :]}")
    print()

    print("Result for 'main.py':")
    print(get_file_content("calculator", "main.py"))
    print()

    print("Result for 'pkg/calculator.py':")
    print(get_file_content("calculator", "pkg/calculator.py"))
    print()

    print("Result for '/bin/cat':")
    print(get_file_content("calculator", "/bin/cat"))
    print()

    print("Result for 'pkg/does_not_exist.py':")
    print(get_file_content("calculator", "pkg/does_not_exist.py"))


if __name__ == "__main__":
    main()
