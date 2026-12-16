
import requests

# API endpoint returning multiple posts instead of one post.
api_url = "https://jsonplaceholder.typicode.com/posts"

print("\n========== SENDING API REQUEST ==========")

# Send GET request to retrieve all posts.
response = requests.get(api_url, timeout=15)

# Check whether the API request succeeded.
print("Status Code:", response.status_code)

# Convert JSON response into Python objects.
posts = response.json()

print("\n========== RESPONSE TYPE ==========")
print("Python Data Type:", type(posts))

print("\n========== TOTAL POSTS ==========")
print("Total Posts:", len(posts))

print("\n========== FIRST POST ==========")

# Access the first dictionary inside the list.
first_post = posts[0]

print("User ID:", first_post["userId"])
print("Post ID:", first_post["id"])
print("Title:", first_post["title"])

print("\n========== DISPLAY FIRST 5 POSTS ==========")

# Loop through the first five posts.
for post in posts[:5]:

    print("\nPost ID:", post["id"])
    print("Title:", post["title"])

print("\n========== COMPLETE ==========")
