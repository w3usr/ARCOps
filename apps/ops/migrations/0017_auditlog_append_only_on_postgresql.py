"""TR-21 on PostgreSQL: the audit log is append-only there too.

Migration 0010 makes SQLite's triggers and does nothing on any other database. This is the same
rule for PostgreSQL: no row is deleted, and the one change allowed is clearing `actor_id`, which
is what deleting an account does to its rows (on_delete=SET_NULL). The row is compared whole,
so a column added later is covered without changing this trigger. TRUNCATE is not row-level and
is left to the database's own privileges.
"""

from django.db import migrations

CREATE = [
    """
    CREATE FUNCTION ops_auditlog_append_only() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
        IF TG_OP = 'UPDATE' AND NEW.actor_id IS NULL
           AND to_jsonb(NEW) - 'actor_id' = to_jsonb(OLD) - 'actor_id' THEN
            RETURN NEW;
        END IF;
        -- class 23, so the application sees an IntegrityError, as on SQLite
        RAISE EXCEPTION 'The audit log is append-only (TR-21).'
            USING ERRCODE = 'integrity_constraint_violation';
    END
    $$;
    """,
    "CREATE TRIGGER ops_auditlog_append_only BEFORE UPDATE OR DELETE ON ops_auditlog "
    "FOR EACH ROW EXECUTE FUNCTION ops_auditlog_append_only();",
]
DROP = [
    "DROP TRIGGER IF EXISTS ops_auditlog_append_only ON ops_auditlog;",
    "DROP FUNCTION IF EXISTS ops_auditlog_append_only();",
]


def create(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        for sql in CREATE:
            schema_editor.execute(sql)


def drop(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        for sql in DROP:
            schema_editor.execute(sql)


class Migration(migrations.Migration):
    dependencies = [("ops", "0016_deleting_accounts_is_sysadmin_only")]

    operations = [migrations.RunPython(create, drop)]
