def send_verification_email(
    email: str,
    token: str,
):
    verify_url = (
        f"http://localhost:8000/api/v1/auth/verify-email"
        f"?token={token}"
    )

    # Stub — replace with real provider later
    print("==== EMAIL VERIFICATION ====")
    print(f"To: {email}")
    print(f"Verify your account: {verify_url}")
    print("============================")
