import time
import httpx

start = time.perf_counter()

response = httpx.get("http://127.0.0.1:5001/nutrition/eggs")
print(response.status_code)
print(response.json())

response = httpx.get("http://127.0.0.1:5001/nutrition/rice")
print(response.status_code)
print(response.json())

response = httpx.get("http://127.0.0.1:5001/nutrition/milk")
print(response.status_code)
print(response.json())

end = time.perf_counter()
print("Total elapsed:", end - start, "seconds")