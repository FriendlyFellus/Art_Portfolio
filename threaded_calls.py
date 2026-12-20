import time
import threading
import httpx

URL = "http://localhost:5001/nutrition"  # use the same URL as your baseline

def make_call(n):
    # one HTTP request, like in your baseline
    resp = httpx.get(URL)
    print(f"Call {n} status:", resp.status_code)

def main():
    start = time.perf_counter()

    threads = []
    for i in range(3):
        t = threading.Thread(target=make_call, args=(i + 1,))
        threads.append(t)

    # start all threads
    for t in threads:
        t.start()

    # wait for all threads to finish
    for t in threads:
        t.join()

    end = time.perf_counter()
    print("Total time:", end - start, "seconds")

if __name__ == "__main__":
    main()