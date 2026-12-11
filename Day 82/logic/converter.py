def convert_to_morse(text: str, morse_code: dict) -> str:
    result = []
    for char in text.upper():
        if char in morse_code:
            result.append(morse_code.get(char, "?"))
        else:
            result.append("/")
    return " ".join(result)


def convert_from_morse(morse_text: str, morse_code_reverse: dict) -> str:
    result = []
    for code in morse_text.split():
        if code == "/":
            result.append(" ")
        else:
            result.append(morse_code_reverse.get(code, "?"))
    return "".join(result)
