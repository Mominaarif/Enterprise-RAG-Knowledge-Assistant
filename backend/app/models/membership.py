from datetime import datetime, timezone


def create_membership_document(
    organization_id,
    user_id,
    role: str = "member"
) -> dict:

    return {
        "organization_id": organization_id,
        "user_id": user_id,
        "role": role,
        "joined_at": datetime.now(timezone.utc)
    }