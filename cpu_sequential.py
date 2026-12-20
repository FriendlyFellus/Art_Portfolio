import time

def cpu_work():
    total = 0
    # adjust this number if it's too fast or too slow on your machine
    for i in range(50_000_000):
        total += i
    return total

def main():
    start = time.perf_counter()
    result = cpu_work()
    end = time.perf_counter()
    print("Result:", result)
    print("Elapsed:", end - start, "seconds")

if __name__ == "__main__":
    main()