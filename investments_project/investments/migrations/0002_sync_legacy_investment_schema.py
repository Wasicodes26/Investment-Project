from django.db import migrations


def sync_legacy_schema(apps, schema_editor):
    table = schema_editor.connection.ops.quote_name("investments_investment")
    cursor = schema_editor.connection.cursor()
    columns = {
        row[1] for row in cursor.execute(f"PRAGMA table_info({table})").fetchall()
    }

    missing_columns = {
        "settlement_period": "integer NOT NULL DEFAULT 6",
        "product_purchase_cost": "decimal NOT NULL DEFAULT 0",
        "sales_revenue": "decimal NOT NULL DEFAULT 0",
        "taxes": "decimal NOT NULL DEFAULT 0",
    }

    for column, definition in missing_columns.items():
        if column not in columns:
            cursor.execute(
                f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
            )

    investor_table = schema_editor.connection.ops.quote_name(
        "investments_investor"
    )
    investor_columns = {
        row[1]
        for row in cursor.execute(
            f"PRAGMA table_info({investor_table})"
        ).fetchall()
    }

    if "name" in investor_columns and "investor_name" not in investor_columns:
        cursor.execute(
            f"ALTER TABLE {investor_table} "
            "RENAME COLUMN name TO investor_name"
        )

    updates = []
    if "full_demand_product_cost" in columns:
        updates.append(("product_purchase_cost", "full_demand_product_cost"))
    if "full_demand_selling_value" in columns:
        updates.append(("sales_revenue", "full_demand_selling_value"))
    if "full_demand_taxes" in columns:
        updates.append(("taxes", "full_demand_taxes"))

    for target, source in updates:
        cursor.execute(
            f"UPDATE {table} SET {target} = {source} "
            f"WHERE {target} = 0 AND {source} IS NOT NULL"
        )

    for column, default in {
        "settlement_period": 1,
        "product_purchase_cost": 0,
        "sales_revenue": 0,
        "operating_expenses": 0,
        "taxes": 0,
        "other_expenses": 0,
    }.items():
        cursor.execute(
            f"UPDATE {table} SET {column} = %s "
            f"WHERE {column} IN (%s, %s)",
            [default, column, ""],
        )


class Migration(migrations.Migration):
    dependencies = [
        ("investments", "0002_alter_investment_created_at"),
    ]

    operations = [
        migrations.RunPython(sync_legacy_schema, migrations.RunPython.noop),
    ]
