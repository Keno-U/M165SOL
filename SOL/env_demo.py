import os


def main() -> None:
    path_value = os.environ.get("PATH", "")
    print("PATH environment variable:")
    print(path_value)


if __name__ == "__main__":
    main()
