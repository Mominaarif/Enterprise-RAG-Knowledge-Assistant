
# from datetime import datetime, timezone
# from bson import ObjectId


# def utc_now():
#     return datetime.now(timezone.utc)


# def create_user_document(
#     full_name: str,
#     email: str,
#     password_hash: str
# ) -> dict:
#     return {
#         "full_name": full_name,
#         "email": email.lower(),
#         "password_hash": password_hash,
#         "is_active": True,
#         "is_verified": False,
#         "created_at": utc_now(),
#         "updated_at": utc_now()
#     }



from datetime import datetime, timezone


def create_user_document(
    full_name: str,
    email: str,
    password_hash: str
) -> dict:

    now = datetime.now(timezone.utc)

    return {
        "full_name": full_name.strip(),
        "email": email.lower().strip(),
        "password_hash": password_hash,
        "is_active": True,
        "created_at": now,
        "updated_at": now
    }
