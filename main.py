def find_valid_coconuts(coconuts: int, depth: int = 1) -> bool:
    if depth == 5:
        return coconuts % 5 == 1

    if coconuts % 5 == 1:
        remaining = coconuts - (coconuts // 5) - 1
        return find_valid_coconuts(remaining, depth + 1)

    return False


for i in range(1, 100000000):
    if find_valid_coconuts(i):
        print(f"Valid coconut count: {i}")
