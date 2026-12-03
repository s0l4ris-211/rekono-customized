"""Parser of the Feroxbuster path enumeration tool."""

import json

from findings.enums import PathType
from findings.models import Path
from tools.parsers.base import BaseParser


class Feroxbuster(BaseParser):
    """Findings discovered by Feroxbuster, read from its JSON report.

    Feroxbuster's --json output is newline-delimited JSON (one object per line)
    rather than a single JSON document, so it's read with load_report_by_lines()
    and each line is parsed on its own instead of using load_json_report(). Lines
    other than a "response" entry (e.g. "scan-config" or "report" status lines)
    are skipped.
    """

    def _parse(self) -> None:
        """Create one path per response entry found in the report."""
        for line in self.load_report_by_lines():
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(item, dict) or item.get("type") != "response":
                continue
            path = item.get("path")
            if not path:
                continue
            self.create_finding(
                Path,
                path=Path.clean_path(path.strip()),
                status=item.get("status", 0),
                type=PathType.ENDPOINT,
            )
