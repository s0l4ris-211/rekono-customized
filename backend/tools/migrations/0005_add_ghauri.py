import json
from pathlib import Path
from typing import Any

from django.db import migrations

DATA = Path(__file__).resolve().parent.parent / "data"
MIGRATION = Path(__file__).stem


def _entries(file_name: str) -> list[dict[str, Any]]:
    return [entry for entry in json.loads((DATA / file_name).read_text()) if entry["migration"] == MIGRATION]


def create_ghauri_tool(apps: Any, schema_editor: Any) -> None:
    tool_model = apps.get_model("tools", "Tool")
    configuration_model = apps.get_model("tools", "Configuration")
    for entry in _entries("1_tools.json"):
        tool_model.objects.update_or_create(pk=entry["pk"], defaults=entry["fields"])
    for entry in _entries("3_configurations.json"):
        fields = dict(entry["fields"], tool_id=entry["fields"]["tool"])
        del fields["tool"]
        configuration_model.objects.update_or_create(pk=entry["pk"], defaults=fields)


class Migration(migrations.Migration):
    dependencies = [("tools", "0004_remove_argument_unique_argument_and_more")]
    operations = [migrations.RunPython(create_ghauri_tool, migrations.RunPython.noop)]
