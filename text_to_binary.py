import timeit

text_data = "A" * 200  # 200 ASCII characters

# 1. Text -> Binary String
def text_to_bin(text):
    return ''.join(f'{ord(c):08b}' for c in text)

# 2. Binary String -> Text
def bin_to_text(binary):
    return ''.join(chr(int(binary[i:i+8], 2)) for i in range(0, len(binary), 8))

# Run both operations
def full_cycle():
    b = text_to_bin(text_data)
    t = bin_to_text(b)

# Measure average execution time over 100,000 runs
avg_time_seconds = timeit.timeit(full_cycle, number=100000) / 100000
print(f"Average time: {avg_time_seconds * 1000000:.2f} microseconds")