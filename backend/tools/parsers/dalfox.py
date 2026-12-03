"""Parser of the Dalfox XSS scanning tool."""

from typing import Any

from findings.enums import Severity
from findings.models import Vulnerability
from tools.parsers.base import BaseParser

# Dalfox's "severity" field is a free-text label; mapped case-insensitively to
# Rekono's Severity, defaulting to MEDIUM for any value not in this table.
_SEVERITY_MAP = {
    "critical": Severity.HIGH,  # Rekono's Severity has no CRITICAL tier; HIGH is the ceiling
    "high": Severity.HIGH,
    "medium": Severity.MEDIUM,
    "low": Severity.LOW,
    "info": Severity.INFO,
    "informational": Severity.INFO,
}


class Dalfox(BaseParser):
    """Findings discovered by Dalfox, read from its JSON report."""

    def _parse(self) -> None:
        """Create one Vulnerability finding per XSS finding in the report."""
        data = self.load_json_report()
        if not data or not isinstance(data, dict):
            return
        for item in data.get("findings", []):
            self._parse_finding(item)

    def _parse_finding(self, item: dict[str, Any]) -> None:
        """Create a single Vulnerability finding from one Dalfox finding entry.

        Args:
            item: One entry of the report's "findings" list.
        """
        severity_label = str(item.get("severity", "")).strip().lower()
        severity = _SEVERITY_MAP.get(severity_label, Severity.MEDIUM)
        cwe = item.get("cwe")
        inject_type = item.get("inject_type", "")
        param = item.get("param", "")
        name = f"Cross-Site Scripting (XSS) - {inject_type}" if inject_type else "Cross-Site Scripting (XSS)"
        description_parts = []
        if param:
            description_parts.append(f"Parameter: {param}")
        if item.get("method"):
            description_parts.append(f"Method: {item['method']}")
        if item.get("payload"):
            description_parts.append(f"Payload: {item['payload']}")
        if item.get("evidence"):
            description_parts.append(f"Evidence: {item['evidence']}")
        self.create_finding(
            Vulnerability,
            name=name,
            description="\n".join(description_parts) or None,
            severity=severity,
            cwes=[cwe] if cwe else [],
            reference="https://owasp.org/www-community/attacks/xss/",
        )
