import re

from sqlalchemy import inspect
from sqlalchemy.dialects import mysql

from app.db.session import engine, Base
import app.models


def normalize(value):
    if value is None:
        return None

    value = str(value).strip().lower()
    value = value.replace(" ", "")

    # Normalize equivalent timestamp expressions
    value = re.sub(
        r"current_timestamp(?:\(\))?",
        "current_timestamp",
        value
    )

    # Remove surrounding quotes
    if len(value) >= 2:
        if value[0] == "'" and value[-1] == "'":
            value = value[1:-1]
        elif value[0] == '"' and value[-1] == '"':
            value = value[1:-1]

    return value


def get_model_default(column):
    if column.server_default is None:
        return None

    arg = column.server_default.arg

    try:
        return normalize(
            str(arg.compile(dialect=mysql.dialect()))
        )
    except AttributeError:
        return normalize(str(arg))


def validate_advanced():
    inspector = inspect(engine)

    results = {
        "ENUM Values": True,
        "DEFAULT Values": True,
        "ON UPDATE Timestamps": True,
    }

    def fail(check, message):
        results[check] = False
        print("FAIL:", message)

    print("\n===== ADVANCED VALIDATION =====")

    db_tables = set(inspector.get_table_names())

    for table_name, model_table in sorted(Base.metadata.tables.items()):

        if table_name not in db_tables:
            continue

        db_columns = {
            col["name"]: col
            for col in inspector.get_columns(table_name)
        }

        # Read actual MySQL table definition
        with engine.connect() as connection:
            row = connection.exec_driver_sql(
                "SHOW CREATE TABLE `{}`".format(table_name)
            ).fetchone()

        create_sql = row[1]

        ddl_lines = create_sql.splitlines()

        for name, model_col in model_table.columns.items():

            if name not in db_columns:
                continue

            db_col = db_columns[name]
            model_type = model_col.type

            # ENUM validation
            db_enum = getattr(db_col["type"], "enums", None)
            model_enum = getattr(model_type, "enums", None)

            if db_enum is not None or model_enum is not None:
                if list(db_enum or []) != list(model_enum or []):
                    fail(
                        "ENUM Values",
                        "{}.{}".format(table_name, name)
                    )
                    print("  Database:", db_enum)
                    print("  Model:", model_enum)

            # DEFAULT validation
            db_default = normalize(db_col.get("default"))
            model_default = get_model_default(model_col)

            if db_default != model_default:
                fail(
                    "DEFAULT Values",
                    "{}.{}".format(table_name, name)
                )
                print("  Database:", db_default)
                print("  Model:", model_default)

            # ON UPDATE validation
            db_on_update = False

            for line in ddl_lines:
                if re.match(
                    r"\s*`{}`\s".format(re.escape(name)),
                    line
                ):
                    db_on_update = bool(
                        re.search(r"\bON\s+UPDATE\b", line, re.I)
                    )
                    break

            model_on_update = (
                model_col.server_onupdate is not None
            )

            if db_on_update != model_on_update:
                fail(
                    "ON UPDATE Timestamps",
                    "{}.{}".format(table_name, name)
                )
                print("  Database:", db_on_update)
                print("  Model:", model_on_update)

    print("\n===== ADVANCED FINAL RESULTS =====")

    for name, passed in results.items():
        print("{}: {}".format(
            name,
            "PASS" if passed else "FAIL"
        ))

    if all(results.values()):
        print("\nALL ADVANCED VALIDATIONS PASSED")
    else:
        print("\nADVANCED VALIDATION ISSUES FOUND")


if __name__ == "__main__":
    try:
        validate_advanced()
    except Exception as error:
        print("\nVALIDATION ERROR:", error)
    finally:
        engine.dispose()