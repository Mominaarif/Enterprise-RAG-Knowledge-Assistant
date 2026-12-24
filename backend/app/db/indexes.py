
from app.db.mongodb import database


async def create_indexes():

    # Users
    await database.users.create_index(
        "email",
        unique=True
    )

    # Organization membership
    await database.organization_members.create_index(
        [
            ("organization_id", 1),
            ("user_id", 1)
        ],
        unique=True
    )

    # Workspaces
    await database.workspaces.create_index(
        [
            ("organization_id", 1),
            ("name", 1)
        ]
    )

    # Documents
    await database.documents.create_index(
        [
            ("workspace_id", 1),
            ("created_at", -1)
        ]
    )

    await database.documents.create_index(
        [
            ("organization_id", 1),
            ("status", 1)
        ]
    )

    # Document chunks
    await database.document_chunks.create_index(
        [
            ("document_id", 1),
            ("chunk_index", 1)
        ],
        unique=True
    )

    # Conversations
    await database.conversations.create_index(
        [
            ("workspace_id", 1),
            ("user_id", 1),
            ("updated_at", -1)
        ]
    )

    # Messages
    await database.messages.create_index(
        [
            ("conversation_id", 1),
            ("created_at", 1)
        ]
    )

    # Audit logs
    await database.audit_logs.create_index(
        [
            ("organization_id", 1),
            ("created_at", -1)
        ]
    )

    print("MongoDB indexes created")
