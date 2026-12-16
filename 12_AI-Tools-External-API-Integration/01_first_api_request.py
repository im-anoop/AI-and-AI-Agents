
# ==================================================
# CHAPTER 12 - LESSON 12.2
# FIRST API REQUEST USING PYTHON REQUESTS
# ==================================================

# Import requests to communicate with external APIs.
import requests


# --------------------------------------------------
# 1. DEFINE API ENDPOINT
# --------------------------------------------------

# This URL points to a sample post from JSONPlaceholder.
api_url = "https://jsonplaceholder.typicode.com/posts/1"


# --------------------------------------------------
# 2. SEND HTTP GET REQUEST
# --------------------------------------------------

print("\n========== SENDING API REQUEST ==========")

# requests.get() sends an HTTP GET request.
# timeout prevents our program from waiting forever.
response = requests.get(api_url, timeout=15)


# --------------------------------------------------
# 3. INSPECT HTTP RESPONSE
# --------------------------------------------------

print("\n========== RESPONSE DETAILS ==========")

# HTTP status code tells us whether the request succeeded.
print("Status Code:", response.status_code)

# The URL that was requested.
print("Response URL:", response.url)

# Check whether the HTTP response indicates success.
print("Request Successful:", response.ok)


# --------------------------------------------------
# 4. CONVERT JSON RESPONSE INTO PYTHON DATA
# --------------------------------------------------

# The API returns JSON.
# response.json() converts that JSON into Python objects.
data = response.json()


# --------------------------------------------------
# 5. DISPLAY API DATA
# --------------------------------------------------

print("\n========== API DATA ==========")

print("User ID:", data["userId"])
print("Post ID:", data["id"])
print("Title:", data["title"])
print("Body:", data["body"])


# --------------------------------------------------
# 6. DISPLAY COMPLETE RESPONSE
# --------------------------------------------------

print("\n========== COMPLETE API RESPONSE ==========")

print(data)
