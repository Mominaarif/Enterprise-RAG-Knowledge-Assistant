
# from datetime import datetime, timezone


# def create_workspace_document(
#     name: str,
#     organization_id,
#     created_by
# ):
#     now = datetime.now(timezone.utc)

#     return {
#         "name": name,
#         "organization_id": organization_id,
#         "created_by": created_by,
#         "description": "",
#         "is_active": True,
#         "created_at": now,
#         "updated_at": now
#     }

from datetime import datetime, timezone


def create_workspace_document(
    organization_id,
    name: str,
    description: str | None,
    created_by
) -> dict:

    now = datetime.now(timezone.utc)

    return {
        "organization_id": organization_id,
        "name": name.strip(),
        "name_normalized": name.strip().casefold(),
        "description": description,
        "created_by": created_by,
        "created_at": now,
        "updated_at": now
    }