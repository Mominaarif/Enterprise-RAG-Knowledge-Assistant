
# from datetime import datetime, timezone


# def create_organization_document(
#     name: str,
#     slug: str,
#     owner_id
# ):
#     now = datetime.now(timezone.utc)

#     return {
#         "name": name,
#         "slug": slug,
#         "owner_id": owner_id,
#         "is_active": True,
#         "created_at": now,
#         "updated_at": now
#     }

from datetime import datetime, timezone


def create_organization_document(
    name: str,
    owner_id
) -> dict:

    return {
        "name": name.strip(),
        "owner_id": owner_id,
        "created_at": datetime.now(timezone.utc)
    }