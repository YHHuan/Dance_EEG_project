def parse_input(input_str):
    """
    Parses the input string and returns a sorted list of integers.
    The input can have comma separated values and/or ranges (e.g., "3-7").
    """
    numbers = []
    tokens = input_str.split(',')
    for token in tokens:
        token = token.strip()
        if '-' in token:
            try:
                start_str, end_str = token.split('-')
                start, end = int(start_str.strip()), int(end_str.strip())
                numbers.extend(range(start, end + 1))
            except ValueError:
                print(f"Error parsing range: {token}")
        elif token:
            try:
                numbers.append(int(token))
            except ValueError:
                print(f"Error parsing number: {token}")
    return sorted(numbers)


def number_to_interval(n):
    """
    Converts a number n (1 <= n <= 20) to its corresponding interval.
    Mapping: 1 -> "1-5", 2 -> "6-10", 3 -> "11-15", ..., 20 -> "96-100".
    """
    start = (n - 1) * 5 + 1
    end = n * 5
    return (start, end)


def merge_intervals(intervals):
    """
    Merges contiguous intervals.
    For example, [(11,15), (16,20), (21,25)] becomes [(11,25)].
    """
    if not intervals:
        return []

    merged = [intervals[0]]
    for current in intervals[1:]:
        last = merged[-1]
        if last[1] + 1 == current[0]:
            merged[-1] = (last[0], current[1])
        else:
            merged.append(current)
    return merged


def convert_line(input_line):
    """
    Converts an input line (which may contain ranges or comma-separated numbers)
    into a formatted string of intervals.
    """
    numbers = parse_input(input_line)
    intervals = [number_to_interval(n) for n in numbers]
    merged_intervals = merge_intervals(intervals)
    return ", ".join(f"{start}-{end}" for start, end in merged_intervals)


def main():
    print("Paste your input lines (one per conversion). Enter an empty line to finish:")
    input_lines = []
    while True:
        line = input().strip()
        if not line:
            break
        input_lines.append(line)
    
    for line in input_lines:
        print(convert_line(line))


if __name__ == '__main__':
    main()
