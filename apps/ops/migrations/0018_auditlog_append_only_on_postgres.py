"""The audit log is append-only on Postgres too (TR-21), as 0010 made it on SQLite.

Its own migration, not a branch of 0010: a database that has already applied 0010 never runs it
again. One function does for every row what 0010's triggers do: an UPDATE passes only when the
sole change is `actor_id` going to NULL, which is what deleting an account does to its rows
(on_delete=SET_NULL). TRUNCATE is not stopped: a row trigger never sees it. Written to run twice
safely. The error code is SQLSTATE 23000, so Django raises IntegrityError, as on SQLite.
"""

from django.db import migrations

CREATE = [
    """CREATE OR REPLACE FUNCTION ops_auditlog_append_only() RETURNS trigger
    LANGUAGE plpgsql AS $$
    BEGIN
        IF TG_OP = 'UPDATE' AND NEW.actor_id IS NULL
           AND to_jsonb(NEW) - 'actor_id' = to_jsonb(OLD) - 'actor_id' THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION 'The audit log is append-only (TR-21).'
            USING ERRCODE = 'integrity_constraint_violation';
    END $$;""",
    "DROP TRIGGER IF EXISTS ops_auditlog_append_only ON ops_auditlog;",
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
    dependencies = [("ops", "0017_auditlog_indexes")]

    operations = [migrations.RunPython(create, drop)]
