from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("login", sa.String(length=32), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_login"), "users", ["login"], unique=True)

    op.create_table("roles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=32), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table("permissions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table("user_roles",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "role_id"),
    )

    op.create_table("role_permissions",
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.Column("permission_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["permission_id"], ["permissions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("role_id", "permission_id"),
    )

    op.create_table("posts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=100), nullable=False),
        sa.Column("content", sa.String(length=500), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.bulk_insert(sa.table("roles", sa.column("id"), sa.column("name")), [
        {"id": 1, "name": "user"}, 
        {"id": 2, "name": "moderator"}, 
        {"id": 3, "name": "admin"},
    ])
    op.bulk_insert(sa.table("permissions", sa.column("id"), sa.column("code")), [
        {"id": 1, "code": "profile:read"}, 
        {"id": 2, "code": "comments:moderate"}, 
        {"id": 3, "code": "admin:panel"},
    ])
    op.bulk_insert(sa.table("role_permissions", sa.column("role_id"), sa.column("permission_id")), [
        {"role_id": 1, "permission_id": 1},
        {"role_id": 2, "permission_id": 1}, {"role_id": 2, "permission_id": 2},
        {"role_id": 3, "permission_id": 1}, {"role_id": 3, "permission_id": 2}, {"role_id": 3, "permission_id": 3},
    ])

    op.execute("""
        INSERT INTO posts (title, content) VALUES 
        ('Добро пожаловать!', 'Это первый пост на нашем форуме. Давайте общаться!'),
        ('Как установить Docker?', 'У меня возникла ошибка при установке. Кто-нибудь сталкивался?'),
        ('Правила форума', 'Будьте вежливы и не спамьте.');
    """)

def downgrade() -> None:
    op.drop_table("posts")
    op.drop_table("role_permissions")
    op.drop_table("user_roles")
    op.drop_table("permissions")
    op.drop_table("roles")
    op.drop_index(op.f("ix_users_login"), table_name="users")
    op.drop_table("users")