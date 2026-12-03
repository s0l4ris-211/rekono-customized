# Manually written, following the pattern of 0007_add_dalfox.py
# Touched: adds the WPScan tool and its configurations to the Tool/Configuration tables

import json
from pathlib import Path
from typing import Any

from django.db import migrations

DATA = Path(__file__).resolve().parent.parent / "data"
MIGRATION = Path(__file__).stem


def _entries(file_name: str) -> list[dict[str, Any]]:
    return [entry for entry in json.loads((DATA / file_name).read_text()) if entry["migration"] == MIGRATION]


def create_wpscan_tool(apps: Any, schema_editor: Any) -> None:
    tool_model = apps.get_model("tools", "Tool")
    configuration_model = apps.get_model("tools", "Configuration")
    for entry in _entries("1_tools.json"):
        tool_model.objects.update_or_create(pk=entry["pk"], defaults=entry["fields"])
    for entry in _entries("3_configurations.json"):
        fields = dict(entry["fields"], tool_id=entry["fields"]["tool"])
        del fields["tool"]
        configuration_model.objects.update_or_create(pk=entry["pk"], defaults=fields)


class Migration(migrations.Migration):
    dependencies = [("tools", "0007_add_dalfox")]
    operations = [migrations.RunPython(create_wpscan_tool, migrations.RunPython.noop)]
