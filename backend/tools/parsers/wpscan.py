"""Parser of the WPScan WordPress security scanner."""

from typing import Any

from findings.enums import Severity
from findings.models import Credential, Technology, Vulnerability
from tools.parsers.base import BaseParser

# Known "interesting_findings" types that are worth a Vulnerability finding even without
# a WPScan API token. Other types (e.g. generic headers, robots.txt) are too noisy to report.
_INTERESTING_FINDINGS_MAP = {
    "debug_log": ("Debug log exposed", Severity.HIGH, "CWE-215"),
    "upload_directory_listing": ("Upload directory listing enabled", Severity.LOW, "CWE-548"),
    "xmlrpc": ("XML-RPC enabled", Severity.LOW, "CWE-16"),
    "readme": ("WordPress readme exposed", Severity.LOW, "CWE-200"),
}


class Wpscan(BaseParser):
    """Findings discovered by WPScan, read from its JSON report.

    WPScan doesn't rate its vulnerabilities with a CVSS score, so every one gets
    the same severity. Enumerated usernames are reported as Credential findings
    without a secret, and successful brute force attempts as Credential findings
    with the password that was found. Every finding is linked to a WordPress
    Technology finding, since Credential and Vulnerability both require a parent
    to be kept by Rekono.
    """

    def _parse(self) -> None:
        data = self.load_json_report()
        if not data or not isinstance(data, dict):
            return
        version = data.get("version") or {}
        technology = self.create_finding(
            Technology,
            name="WordPress",
            version=version.get("number"),
            description="CMS",
            reference="https://wordpress.org/",
        )
        if not technology:
            return
        self._parse_vulnerabilities(version, "WordPress core", technology)
        self._parse_vulnerabilities(data.get("main_theme") or {}, "Active theme", technology)
        for name, plugin in (data.get("plugins") or {}).items():
            self._parse_vulnerabilities(plugin or {}, f"Plugin: {name}", technology)
        for name, theme in (data.get("themes") or {}).items():
            self._parse_vulnerabilities(theme or {}, f"Theme: {name}", technology)
        for username in (data.get("users") or {}).keys():
            self.create_finding(
                Credential,
                linked_finding=True,
                technology=technology,
                username=username,
                context="WPScan user enumeration",
            )
        for username, result in ((data.get("password_attack") or {}).get("users") or {}).items():
            if isinstance(result, dict) and result.get("password"):
                self.create_finding(
                    Credential,
                    linked_finding=True,
                    technology=technology,
                    username=username,
                    secret=result["password"],
                    context="WPScan password brute force",
                )
        self._parse_interesting_findings(data.get("interesting_findings") or [], technology)

    def _parse_vulnerabilities(self, item: dict[str, Any], source: str, technology: Technology) -> None:
        """Create one Vulnerability finding per vulnerability reported for one component.

        Args:
            item: Component entry (version/main_theme/plugin/theme) from the report.
            source: Human readable label of the component, prefixed to the finding name.
            technology: WordPress Technology finding that every vulnerability links to.
        """
        for vuln in item.get("vulnerabilities", []) or []:
            title = vuln.get("title") or "WordPress vulnerability"
            references = vuln.get("references") or {}
            reference = (references.get("url") or [None])[0]
            cve = (references.get("cve") or [None])[0]
            self.create_finding(
                Vulnerability,
                linked_finding=True,
                technology=technology,
                name=f"{source}: {title}",
                severity=Severity.MEDIUM,
                cve=f"CVE-{cve}" if cve else None,
                reference=reference,
            )

    def _parse_interesting_findings(self, items: list[dict[str, Any]], technology: Technology) -> None:
        """Create a Vulnerability finding for each recognized hygiene issue WPScan reports.

        These don't need the WPScan API token, unlike the CVE-based vulnerabilities above.

        Args:
            items: Entries of the report's "interesting_findings" list.
            technology: WordPress Technology finding that every vulnerability links to.
        """
        for item in items:
            mapping = _INTERESTING_FINDINGS_MAP.get(item.get("type"))
            if not mapping:
                continue
            name, severity, cwe = mapping
            self.create_finding(
                Vulnerability,
                linked_finding=True,
                technology=technology,
                name=name,
                description=item.get("to_s"),
                severity=severity,
                cwes=[cwe],
                reference=(item.get("references") or {}).get("url", [None])[0],
            )
