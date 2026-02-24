import requests

BASE_URL = "http://127.0.0.1:8000/api"

# Login
login_res = requests.post(
    f"{BASE_URL}/auth/login/",
    json={"username": "superadmin@example.com", "password": "password123"},
)
tokens = login_res.json()
headers = {"Authorization": f"Bearer {tokens['access']}"}

print("Tokens obtained.")

# Valid Request
res = requests.get(f"{BASE_URL}/exams/exams/", headers=headers)
print("Exams:", res.status_code)

res2 = requests.get(f"{BASE_URL}/fees/payments/", headers=headers)
print("Fees Payments:", res2.status_code, res2.text)
