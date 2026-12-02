from sqlalchemy import inspect
from sqlalchemy.dialects import mysql

from app.db.session import engine, Base
import app.models


def normalize_type(sql_type):
    value = sql_type.compile(dialect=mysql.dialect()).upper()
    value = value.replace(" ", "")

    if value.startswith("NUMERIC"):
        value = value.replace("NUMERIC", "DECIMAL", 1)

    if value in ("BOOL", "BOOLEAN"):
        value = "TINYINT(1)"

    return value


def validate_models():
    inspector = inspect(engine)

    results = {
        "Tables": True,
        "Columns": True,
        "Data Types": True,
        "Nullability": True,
        "Primary Keys": True,
        "Foreign Keys": True,
        "Indexes": True,
        "Unique Constraints": True,
    }

    def fail(check, message):
        results[check] = False
        print("FAIL:", message)

    print("\n===== PROGRESS TRACKER VALIDATION =====")

    db_tables = set(inspector.get_table_names())
    model_tables = set(Base.metadata.tables.keys())

    if db_tables != model_tables:
        fail("Tables", "Table names mismatch")
        print("Database only:", db_tables - model_tables)
        print("Models only:", model_tables - db_tables)
    else:
        print("PASS: Table names")

    for table_name, model_table in sorted(Base.metadata.tables.items()):

        if table_name not in db_tables:
            continue

        db_columns = {
            col["name"]: col
            for col in inspector.get_columns(table_name)
        }

        model_columns = {
            col.name: col
            for col in model_table.columns
        }

        if set(db_columns) != set(model_columns):
            fail("Columns", table_name)
            print("Database only:", set(db_columns) - set(model_columns))
            print("Models only:", set(model_columns) - set(db_columns))

        for name in set(db_columns) & set(model_columns):
            db_col = db_columns[name]
            model_col = model_columns[name]

            if normalize_type(db_col["type"]) != normalize_type(model_col.type):
                fail("Data Types", "{}.{}".format(table_name, name))
                print("Database:", normalize_type(db_col["type"]))
                print("Model:", normalize_type(model_col.type))

            if db_col["nullable"] != model_col.nullable:
                fail("Nullability", "{}.{}".format(table_name, name))

        # Primary Keys
        db_pk = set(
            inspector.get_pk_constraint(table_name)
            .get("constrained_columns") or []
        )

        model_pk = {
            col.name for col in model_table.primary_key.columns
        }

        if db_pk != model_pk:
            fail("Primary Keys", table_name)

        # Foreign Keys
        db_fk = {
            (
                tuple(fk["constrained_columns"]),
                fk["referred_table"],
                tuple(fk["referred_columns"]),
                (fk.get("options") or {}).get("ondelete", "").upper()
            )
            for fk in inspector.get_foreign_keys(table_name)
        }

        model_fk = {
            (
                tuple(element.parent.name for element in fk.elements),
                list(fk.elements)[0].column.table.name,
                tuple(element.column.name for element in fk.elements),
                (fk.ondelete or "").upper()
            )
            for fk in model_table.foreign_key_constraints
        }

        if db_fk != model_fk:
            fail("Foreign Keys", table_name)

        # Normal Indexes
        db_indexes = {
            (
                tuple(idx["column_names"]),
                bool(idx.get("unique", False))
            )
            for idx in inspector.get_indexes(table_name)
            if not idx.get("duplicates_constraint")
            and not idx.get("unique", False)
        }

        model_indexes = {
            (
                tuple(col.name for col in idx.columns),
                bool(idx.unique)
            )
            for idx in model_table.indexes
        }

        if db_indexes != model_indexes:
            fail("Indexes", table_name)
            print("Database:", db_indexes)
            print("Model:", model_indexes)

        # Unique Constraints
        db_unique = {
            tuple(item["column_names"])
            for item in inspector.get_unique_constraints(table_name)
        }

        model_unique = {
            tuple(col.name for col in constraint.columns)
            for constraint in model_table.constraints
            if constraint.__class__.__name__ == "UniqueConstraint"
        }

        if db_unique != model_unique:
            fail("Unique Constraints", table_name)
            print("Database:", db_unique)
            print("Model:", model_unique)

    print("\n===== FINAL RESULTS =====")

    for name, passed in results.items():
        print("{}: {}".format(name, "PASS" if passed else "FAIL"))

    if all(results.values()):
        print("\nALL VALIDATIONS PASSED")
    else:
        print("\nVALIDATION ISSUES FOUND")


if __name__ == "__main__":
    try:
        validate_models()
    except Exception as error:
        print("\nVALIDATION ERROR:", error)
    finally:
        engine.dispose()