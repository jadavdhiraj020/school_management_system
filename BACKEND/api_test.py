import requests

BASE_URL = "http://127.0.0.1:8000/api"


def print_result(name, expected, actual, message=""):
    status = (
        "✅ PASS"
        if expected == actual
        else f"❌ FAIL (Expected {expected}, got {actual})"
    )
    print(f"{status} | {name} {message}")


def test_apis():
    print("\n--- PHASE 2: API AUTOMATED TESTING ---")

    # 1. AUTH Testing
    print("\n[Testing Authentication]")
    res = requests.post(
        f"{BASE_URL}/auth/login/",
        json={"username": "superadmin@example.com", "password": "password123"},
    )
    print_result("Login SuperAdmin", 200, res.status_code)
    if res.status_code != 200:
        print("Stopping tests: cannot authenticate.")
        print("Reason:", res.text)
        return

    tokens = res.json().get("data", res.json())
    access = tokens.get("access")
    refresh = tokens.get("refresh")
    headers = {"Authorization": f"Bearer {access}"}

    # Refresh Token
    res = requests.post(f"{BASE_URL}/auth/refresh/", json={"refresh": refresh})
    print_result("Refresh Token", 200, res.status_code)

    # Invalid Credentials
    res = requests.post(
        f"{BASE_URL}/auth/login/",
        json={"username": "wrong@example.com", "password": "wrong"},
    )
    print_result("Invalid Credentials Auth", 401, res.status_code)

    # 2. Module Testing
    print("\n[Testing Students API]")
    res = requests.get(f"{BASE_URL}/students/students/", headers=headers)
    print_result("GET Student List", 200, res.status_code)

    if res.status_code == 200 and res.json().get("results"):
        student_id = res.json()["results"][0]["id"]
        res_det = requests.get(
            f"{BASE_URL}/students/students/{student_id}/", headers=headers
        )
        print_result("GET Student Detail", 200, res_det.status_code)

    print("\n[Testing Teachers API]")
    res = requests.get(f"{BASE_URL}/teachers/teachers/", headers=headers)
    print_result("GET Teacher List", 200, res.status_code)

    print("\n[Testing Classes API]")
    res = requests.get(f"{BASE_URL}/academics/classes/", headers=headers)
    print_result("GET Classes List", 200, res.status_code)

    print("\n[Testing Attendance API]")
    res = requests.get(f"{BASE_URL}/attendance/", headers=headers)
    print_result("GET Attendance List", 200, res.status_code)

    print("\n[Testing Exams API]")
    res = requests.get(f"{BASE_URL}/exams/exams/", headers=headers)
    print_result("GET Exams List", 200, res.status_code)

    print("\n[Testing Fees API]")
    res = requests.get(f"{BASE_URL}/fees/payments/", headers=headers)
    print_result("GET Fee Payments", 200, res.status_code)
    if res.status_code != 200:
        print("Fees Fail Reason:", res.text)

    # 3. Role Restrictions Testing
    print("\n[Testing Role Restrictions]")

    # Get a student email from the students list
    res = requests.get(f"{BASE_URL}/students/students/", headers=headers)
    if res.status_code == 200 and res.json().get("results"):
        student_email = res.json()["results"][0]["user"]["email"]

        # Login as student
        res_student = requests.post(
            f"{BASE_URL}/auth/login/",
            json={"username": student_email, "password": "password123"},
        )
        print_result("Student Login", 200, res_student.status_code)

        if res_student.status_code == 200:
            student_tokens = res_student.json().get("data", res_student.json())
            student_access = student_tokens.get("access")
            student_headers = {"Authorization": f"Bearer {student_access}"}

            # Student accessing admin endpoint (should fail)
            res_denied = requests.get(
                f"{BASE_URL}/teachers/teachers/", headers=student_headers
            )
            print_result(
                "Student accessing Teachers (Forbidden)", 403, res_denied.status_code
            )

            # Student accessing own profile (should pass)
            users_res = requests.get(f"{BASE_URL}/users/me/", headers=student_headers)
            print_result("Student GET /users/me/", 200, users_res.status_code)

    print("\n--- TEST RUN COMPLETE ---")


if __name__ == "__main__":
    try:
        test_apis()
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Is the Django dev server running?")
