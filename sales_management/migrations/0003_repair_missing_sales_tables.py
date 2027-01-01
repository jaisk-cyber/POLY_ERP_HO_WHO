
from django.db import migrations


def repair_missing_sales_tables(apps, schema_editor):
    """
    Create missing Sales Management tables without modifying
    existing tables or deleting existing business records.
    """

    connection = schema_editor.connection

    existing_tables = set(
        connection.introspection.table_names()
    )

    model_names = [
        "SalesOrder",
        "SalesOrderItem",
        "StockReservation",
        "DeliveryChallan",
        "DeliveryChallanItem",
        "SalesInvoice",
        "SalesInvoiceItem",
    ]

    for model_name in model_names:
        model = apps.get_model(
            "sales_management",
            model_name,
        )

        table_name = model._meta.db_table

        if table_name not in existing_tables:
            schema_editor.create_model(model)
            existing_tables.add(table_name)


class Migration(migrations.Migration):

    dependencies = [
        (
            "sales_management",
            "0002_deliveryorder_deliveryorderitem",
        ),
    ]

    operations = [
        migrations.RunPython(
            repair_missing_sales_tables,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
