def send_email_otp(email: str, otp: str) -> bool:
    """
    Development-only mock email delivery.
    Does not send a real email.
    """

    print("\n========== MOCK EMAIL DELIVERY ==========")
    print(f"Recipient: {email}")
    print(f"Email OTP: {otp}")
    print("=========================================\n")

    return True


def send_sms_otp(mobile_number: str, otp: str) -> bool:
    """
    Development-only mock SMS delivery.
    Does not send a real SMS.
    """

    print("\n========== MOCK SMS DELIVERY ============")
    print(f"Recipient: {mobile_number}")
    print(f"SMS OTP: {otp}")
    print("=========================================\n")

    return True
