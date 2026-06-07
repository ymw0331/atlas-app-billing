# Alembic Manual Migrations

This directory contains **manually created migrations** for data operations and custom database changes.

## Purpose

This configuration is for database operations that require **manual scripting**:
- Backfilling data in existing tables
- Updating/correcting existing data
- Data cleanup and archival
- Seeding reference/lookup data
- Data transformations
- Deleting obsolete records
- One-time data operations
- Complex schema changes requiring custom SQL

**DO NOT** use this for standard schema changes - use `alembic_autoddl` instead.

## Version Tracking

Manual migrations are tracked in the `alembic_version_manual` table in the database.

## Key Principle

**Everything in this directory is manually created.** There is NO auto-generation.

## Developer Workflow

### Creating a Manual Migration

**1. Create a New Migration File**

```bash
alembic -n alembic_manual revision -m "descriptive message"
```

Examples:
```bash
alembic -n alembic_manual revision -m "backfill user status to active"
alembic -n alembic_manual revision -m "normalize email domains to lowercase"
alembic -n alembic_manual revision -m "cleanup sessions older than 90 days"
alembic -n alembic_manual revision -m "seed default client groups"
alembic -n alembic_manual revision -m "migrate legacy data format"
```

This creates a blank migration file in `alembic_manual/versions/`.

**2. Edit the Migration File**

Open the generated file and implement your `upgrade()` and `downgrade()` functions:

```python
"""backfill user status to active

Revision ID: abc123
Revises: xyz789
Create Date: 2025-12-13 20:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'abc123'
down_revision = 'xyz789'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Write your upgrade logic here
    op.execute("""
        UPDATE users
        SET status = 'active'
        WHERE status IS NULL
    """)


def downgrade() -> None:
    # Write your downgrade logic here (if reversible)
    op.execute("""
        UPDATE users
        SET status = NULL
        WHERE status = 'active'
    """)
```

**3. Test the Migration**

```bash
# Apply the migration
alembic -n alembic_manual upgrade head

# Verify the changes in your database
# Check data integrity

# Test rollback if applicable
alembic -n alembic_manual downgrade -1

# Re-apply
alembic -n alembic_manual upgrade head
```

**4. Commit and Push**

```bash
git add alembic_manual/versions/<your_migration_file>.py
git commit -m "Add migration: backfill user status"
git push
```

## Writing Effective Manual Migrations

### Using SQL

```python
def upgrade() -> None:
    op.execute("""
        UPDATE client_groups
        SET client_group_status = 'active'
        WHERE client_group_status IS NULL
    """)
```

### Using SQLAlchemy

```python
def upgrade() -> None:
    connection = op.get_bind()
    connection.execute(
        sa.text("UPDATE users SET verified = true WHERE email IS NOT NULL")
    )
```

### Batch Operations for Large Datasets

```python
def upgrade() -> None:
    connection = op.get_bind()

    # Process in batches to avoid timeouts
    batch_size = 1000
    offset = 0

    while True:
        result = connection.execute(
            sa.text(f"""
                UPDATE users
                SET normalized_email = LOWER(email)
                WHERE id IN (
                    SELECT id FROM users
                    WHERE normalized_email IS NULL
                    LIMIT {batch_size}
                )
            """)
        )

        if result.rowcount == 0:
            break

        offset += batch_size
```

### Idempotent Operations

Make migrations safe to run multiple times:

```python
def upgrade() -> None:
    # Use ON CONFLICT for inserts
    op.execute("""
        INSERT INTO roles (role_id, role_name)
        VALUES
            ('admin', 'Administrator'),
            ('user', 'Standard User')
        ON CONFLICT (role_id) DO NOTHING
    """)
```

## Common Commands

All commands use `-n alembic_manual` flag.

### Create Migration

```bash
alembic -n alembic_manual revision -m "your description"
```

### Apply Migrations

```bash
# Apply all pending migrations
alembic -n alembic_manual upgrade head

# Apply one migration at a time
alembic -n alembic_manual upgrade +1

# Apply to specific revision
alembic -n alembic_manual upgrade <revision_id>
```

### Rollback Migrations

```bash
# Rollback one migration
alembic -n alembic_manual downgrade -1

# Rollback to specific revision
alembic -n alembic_manual downgrade <revision_id>

# Rollback all
alembic -n alembic_manual downgrade base
```

### Check Status

```bash
# Show current version
alembic -n alembic_manual current

# Show migration history
alembic -n alembic_manual history

# Show pending migrations
alembic -n alembic_manual show head
```

## Migration Examples

### Example 1: Backfill Default Values

```python
"""backfill client group status

Revision ID: 20251213_001
"""
from alembic import op

def upgrade() -> None:
    op.execute("""
        UPDATE client_groups
        SET client_group_status = 'active'
        WHERE client_group_status IS NULL
    """)

def downgrade() -> None:
    # This operation is not reversible
    pass
```

### Example 2: Normalize Data

```python
"""normalize email addresses to lowercase

Revision ID: 20251213_002
"""
from alembic import op

def upgrade() -> None:
    op.execute("""
        UPDATE users
        SET email = LOWER(TRIM(email))
        WHERE email IS NOT NULL
          AND email != LOWER(TRIM(email))
    """)

def downgrade() -> None:
    # Cannot reverse normalization
    pass
```

### Example 3: Seed Reference Data

```python
"""seed default roles

Revision ID: 20251213_003
"""
from alembic import op

def upgrade() -> None:
    op.execute("""
        INSERT INTO roles (role_id, role_name, description)
        VALUES
            ('admin', 'Administrator', 'Full system access'),
            ('user', 'Standard User', 'Regular user access'),
            ('viewer', 'Read Only', 'View-only access')
        ON CONFLICT (role_id) DO NOTHING
    """)

def downgrade() -> None:
    op.execute("""
        DELETE FROM roles
        WHERE role_id IN ('admin', 'user', 'viewer')
    """)
```

### Example 4: Data Cleanup

```python
"""cleanup old sessions

Revision ID: 20251213_004
"""
from alembic import op

def upgrade() -> None:
    # Delete sessions older than 90 days
    op.execute("""
        DELETE FROM sessions
        WHERE created_at < NOW() - INTERVAL '90 days'
          AND status = 'expired'
    """)

def downgrade() -> None:
    # Cannot restore deleted data
    pass
```

### Example 5: Data Migration

```python
"""migrate user preferences to new format

Revision ID: 20251213_005
"""
from alembic import op
import sqlalchemy as sa
import json

def upgrade() -> None:
    connection = op.get_bind()

    # Get all users with old format preferences
    users = connection.execute(
        sa.text("SELECT user_id, old_preferences FROM users WHERE old_preferences IS NOT NULL")
    )

    for user in users:
        # Transform old format to new format
        old_prefs = json.loads(user.old_preferences)
        new_prefs = {
            'theme': old_prefs.get('color_scheme', 'light'),
            'notifications': old_prefs.get('notify', True),
            'language': old_prefs.get('lang', 'en')
        }

        # Update with new format
        connection.execute(
            sa.text("""
                UPDATE users
                SET new_preferences = :prefs
                WHERE user_id = :user_id
            """),
            {'prefs': json.dumps(new_prefs), 'user_id': user.user_id}
        )

def downgrade() -> None:
    # Reverse migration if needed
    pass
```

## Best Practices

### Do's ✅

- **Test locally first** before pushing to production
- **Write descriptive migration messages** that explain what and why
- **Use transactions** where appropriate
- **Make idempotent** when possible (safe to run multiple times)
- **Handle edge cases** and validate data
- **Add comments** explaining complex logic
- **Consider performance** for large datasets (use batches)
- **Document irreversible operations** in downgrade()
- **Backup production data** before running migrations
- **Test rollback** if the operation is reversible

### Don'ts ❌

- ❌ Don't use auto-generate for this configuration
- ❌ Don't modify schema structure (use `alembic_autoddl` instead)
- ❌ Don't assume data exists without checking
- ❌ Don't run untested migrations in production
- ❌ Don't leave empty upgrade() functions
- ❌ Don't forget to handle NULL values
- ❌ Don't skip batch processing for large tables
- ❌ Don't hardcode values that should be configurable

## When to Use Manual vs Auto-DDL

| Operation | Configuration |
|-----------|--------------|
| Create table | `alembic_autoddl` (auto) |
| Add column | `alembic_autoddl` (auto) |
| Create index | `alembic_autoddl` (auto) |
| Add constraint | `alembic_autoddl` (auto) |
| Backfill data | `alembic_manual` (manual) |
| Update values | `alembic_manual` (manual) |
| Seed data | `alembic_manual` (manual) |
| Cleanup data | `alembic_manual` (manual) |
| Complex schema + data change | Both (DDL first, then manual) |

## Deployment Order

During deployment, always apply migrations in this order:

```bash
# 1. Apply auto-generated schema changes first
alembic -n alembic_autoddl upgrade head

# 2. Apply manual migrations second
alembic -n alembic_manual upgrade head
```

This ensures the schema is ready before data operations run.

## Migration Files Location

All manual migration scripts are stored in `alembic_manual/versions/`

## Configuration

The `alembic.ini` file contains the configuration for this migration type:

```ini
[alembic_manual]
script_location = %(here)s/alembic_manual
version_table = alembic_version_manual
sqlalchemy.url = postgresql+psycopg2://user:password@localhost/dbname
```

- **Configuration name:** `alembic_manual`
- **Version table:** `alembic_version_manual`
- **Script location:** `alembic_manual/`
- **Generation:** Fully manual
- **Command flag:** `-n alembic_manual`
- **Database URL:** Must be defined in the `[alembic_manual]` section

## Troubleshooting

### Migration fails during execution

- Check SQL syntax
- Verify data exists
- Check for NULL values
- Look for constraint violations
- Review database logs

### Migration takes too long

- Use batch processing
- Add indexes before processing
- Consider running during maintenance window
- Split into multiple smaller migrations

### Cannot rollback

- Some operations are irreversible (deletes, transformations)
- Document this in downgrade()
- Always backup before running
- Test thoroughly in staging

### Data inconsistency after migration

- Review migration logic
- Check for race conditions
- Verify all edge cases handled
- May need a corrective migration

## See Also

- `alembic_autoddl/` - For auto-generated schema migrations
- `alembic.ini` - Configuration file
- Main project `README.md` - Overview
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
