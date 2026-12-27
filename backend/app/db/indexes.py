
# from app.db.mongodb import database


# async def create_indexes():

#     await database.users.create_index(
#         [("email", 1)],
#         unique=True,
#         name="unique_user_email"
#     )

#     await database.organization_members.create_index(
#         [
#             ("organization_id", 1),
#             ("user_id", 1)
#         ],
#         unique=True,
#         name="unique_organization_membership"
#     )

#     await database.workspaces.create_index(
#         [
#             ("organization_id", 1),
#             ("name", 1)
#         ],
#         name="workspace_lookup"
#     )

#     await database.documents.create_index(
#         [
#             ("organization_id", 1),
#             ("workspace_id", 1),
#             ("created_at", -1)
#         ],
#         name="workspace_documents"
#     )

#     await database.documents.create_index(
#         [
#             ("organization_id", 1),
#             ("status", 1)
#         ],
#         name="document_status"
#     )

#     await database.document_chunks.create_index(
#         [
#             ("document_id", 1),
#             ("chunk_index", 1)
#         ],
#         unique=True,
#         name="unique_document_chunk"
#     )

#     await database.conversations.create_index(
#         [
#             ("workspace_id", 1),
#             ("user_id", 1),
#             ("updated_at", -1)
#         ],
#         name="user_conversations"
#     )

#     await database.messages.create_index(
#         [
#             ("conversation_id", 1),
#             ("created_at", 1)
#         ],
#         name="conversation_messages"
#     )

#     await database.audit_logs.create_index(
#         [
#             ("organization_id", 1),
#             ("created_at", -1)
#         ],
#         name="organization_audit_logs"
#     )

#     print("MongoDB indexes created successfully.")



# from app.db.mongodb import database


# async def create_indexes():

#     await database.users.create_index(
#         [("email", 1)],
#         unique=True,
#         name="unique_user_email"
#     )

#     await database.organization_members.create_index(
#         [
#             ("organization_id", 1),
#             ("user_id", 1)
#         ],
#         unique=True,
#         name="unique_organization_membership"
#     )

#     await database.workspaces.create_index(
#         [
#             ("organization_id", 1),
#             ("name", 1)
#         ],
#         name="workspace_lookup"
#     )

#     await database.documents.create_index(
#         [
#             ("organization_id", 1),
#             ("workspace_id", 1),
#             ("created_at", -1)
#         ],
#         name="workspace_documents"
#     )

#     await database.documents.create_index(
#         [
#             ("organization_id", 1),
#             ("status", 1)
#         ],
#         name="document_status"
#     )

#     await database.document_chunks.create_index(
#         [
#             ("document_id", 1),
#             ("chunk_index", 1)
#         ],
#         unique=True,
#         name="unique_document_chunk"
#     )

#     await database.conversations.create_index(
#         [
#             ("workspace_id", 1),
#             ("user_id", 1),
#             ("updated_at", -1)
#         ],
#         name="user_conversations"
#     )

#     await database.messages.create_index(
#         [
#             ("conversation_id", 1),
#             ("created_at", 1)
#         ],
#         name="conversation_messages"
#     )

#     await database.audit_logs.create_index(
#         [
#             ("organization_id", 1),
#             ("created_at", -1)
#         ],
#         name="organization_audit_logs"
#     )

#     print("MongoDB indexes created successfully.")



from app.db.mongodb import database


# ==========================================
# 1. COLLECTION DEFINITIONS
# ==========================================

COLLECTIONS = [
    "users",
    "organizations",
    "organization_members",
    "workspaces",
    "documents",
    "document_chunks",
    "conversations",
    "messages",
    "audit_logs",
]


# ==========================================
# 2. CREATE COLLECTIONS
# ==========================================

async def create_collections():

    existing_collections = await database.list_collection_names()

    for collection_name in COLLECTIONS:

        if collection_name not in existing_collections:

            await database.create_collection(collection_name)

            print(f"Created collection: {collection_name}")

        else:
            print(f"Collection already exists: {collection_name}")


# ==========================================
# 3. CREATE INDEXES
# ==========================================

async def create_indexes():

    # --------------------------------------
    # USERS
    # --------------------------------------

    await database.users.create_index(
        [("email", 1)],
        unique=True,
        name="unique_user_email"
    )

    await database.users.create_index(
        [("is_active", 1)],
        name="user_active_status"
    )


    # --------------------------------------
    # ORGANIZATIONS
    # --------------------------------------

    await database.organizations.create_index(
        [("owner_id", 1)],
        name="organization_owner"
    )

    await database.organizations.create_index(
        [("created_at", -1)],
        name="organization_created_at"
    )


    # --------------------------------------
    # ORGANIZATION MEMBERS
    # --------------------------------------

    await database.organization_members.create_index(
        [
            ("organization_id", 1),
            ("user_id", 1)
        ],
        unique=True,
        name="unique_organization_membership"
    )

    await database.organization_members.create_index(
        [
            ("user_id", 1),
            ("organization_id", 1)
        ],
        name="user_organizations"
    )

    await database.organization_members.create_index(
        [
            ("organization_id", 1),
            ("role", 1)
        ],
        name="organization_member_roles"
    )


    # --------------------------------------
    # WORKSPACES
    # --------------------------------------

    await database.workspaces.create_index(
        [
            ("organization_id", 1),
            ("name_normalized", 1)
        ],
        unique=True,
        name="unique_workspace_name_per_organization"
    )

    await database.workspaces.create_index(
        [
            ("organization_id", 1),
            ("created_at", -1)
        ],
        name="organization_workspaces"
    )


    # --------------------------------------
    # DOCUMENTS
    # --------------------------------------

    await database.documents.create_index(
        [
            ("organization_id", 1),
            ("workspace_id", 1),
            ("created_at", -1)
        ],
        name="workspace_documents"
    )

    await database.documents.create_index(
        [
            ("organization_id", 1),
            ("status", 1)
        ],
        name="document_processing_status"
    )

    await database.documents.create_index(
        [
            ("workspace_id", 1),
            ("uploaded_by", 1)
        ],
        name="documents_uploaded_by_user"
    )

    await database.documents.create_index(
        [
            ("organization_id", 1),
            ("workspace_id", 1),
            ("file_hash", 1)
        ],
        name="document_hash_lookup"
    )


    # --------------------------------------
    # DOCUMENT CHUNKS
    # --------------------------------------

    await database.document_chunks.create_index(
        [
            ("document_id", 1),
            ("chunk_index", 1)
        ],
        unique=True,
        name="unique_document_chunk"
    )

    await database.document_chunks.create_index(
        [("vector_id", 1)],
        unique=True,
        name="unique_vector_id"
    )

    await database.document_chunks.create_index(
        [
            ("organization_id", 1),
            ("workspace_id", 1),
            ("document_id", 1)
        ],
        name="workspace_document_chunks"
    )

    await database.document_chunks.create_index(
        [("chunk_id", 1)],
        unique=True,
        name="unique_chunk_id"
    )

#     await database.document_chunks.create_index(
#     [("chunk_id", 1)],
#     unique=True
# )

    await database.document_chunks.create_index(
        [
            ("organization_id", 1),
            ("workspace_id", 1),
            ("document_id", 1),
            ("chunk_index", 1)
        ]
    )

    await database.documents.create_index(
        [
            ("organization_id", 1),
            ("workspace_id", 1),
            ("ingestion_status", 1)
        ]
    )


    # --------------------------------------
    # CONVERSATIONS
    # --------------------------------------

    await database.conversations.create_index(
        [
            ("workspace_id", 1),
            ("user_id", 1),
            ("updated_at", -1)
        ],
        name="user_conversation_history"
    )

    await database.conversations.create_index(
        [
            ("organization_id", 1),
            ("workspace_id", 1),
            ("updated_at", -1)
        ],
        name="workspace_conversations"
    )


    # --------------------------------------
    # MESSAGES
    # --------------------------------------

    await database.messages.create_index(
        [
            ("conversation_id", 1),
            ("created_at", 1),
            ("_id", 1)
        ],
        name="conversation_message_history"
    )


    # --------------------------------------
    # AUDIT LOGS
    # --------------------------------------

    await database.audit_logs.create_index(
        [
            ("organization_id", 1),
            ("created_at", -1)
        ],
        name="organization_audit_history"
    )

    await database.audit_logs.create_index(
        [
            ("user_id", 1),
            ("created_at", -1)
        ],
        name="user_audit_history"
    )

    await database.audit_logs.create_index(
        [
            ("action", 1),
            ("created_at", -1)
        ],
        name="audit_action_lookup"
    )

    print("All MongoDB indexes created successfully.")


# ==========================================
# 4. INITIALIZE DATABASE
# ==========================================

async def initialize_database():

    print("Initializing Enterprise RAG database...")

    await create_collections()

    await create_indexes()

    print("Database initialization completed successfully.")
