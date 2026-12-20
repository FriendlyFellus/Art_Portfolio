import time
import threading

def cpu_work():
    total = 0
    for i in range(50_000_000):  # use the SAME limit as cpu_sequential.py
        total += i
    return total

def run_cpu_work():
    cpu_work()

def main():
    start = time.perf_counter()

    t1 = threading.Thread(target=run_cpu_work)
    t2 = threading.Thread(target=run_cpu_work)

    t1.start()
    t2.start()

    t1.join()
    t2.join()

    end = time.perf_counter()
    print("Elapsed with 2 threads:", end - start, "seconds")

if __name__ == "__main__":
    main()