"""Parser of the Ghauri SQL injection tool.

Ghauri writes no report file, only console output, so the findings are
extracted from that text directly instead of from a report file.

The 5 Ghauri configurations map to Rekono's Database -> Table -> Column
finding chain:
    52: Enumerate databases  -> creates Database findings
    53: Enumerate tables     -> creates Table findings under the given Database
    54: Enumerate columns    -> creates Column findings under the given Table
    55: Dump selected cols   -> creates a Vulnerability finding with the dump
    56: Dump everything      -> creates a Vulnerability finding with the dump
"""

import re

from findings.enums import Severity
from findings.models import Column, Credential, Database, Host, Port, Table, Technology, Vulnerability
from tools.parsers.base import BaseParser

# Ordered pks of the 5 configurations, matching tools/data/3_configurations.json
_ENUMERATE_DATABASES_PK = 52
_ENUMERATE_TABLES_PK = 53
_ENUMERATE_COLUMNS_PK = 54
_DUMP_SELECTED_PK = 55
_DUMP_ALL_PK = 56

_DBMS = re.compile(r"the back-end DBMS is (?P<dbms>[\w\s]+)", re.IGNORECASE)
# Lines look like "[*] name" once Ghauri lists the enumerated databases
_ITEM = re.compile(r"^\[\*\]\s+(?P<name>\S+)$", re.MULTILINE)
# Tables and columns are listed instead as ASCII box-drawing rows: "| name |" or
# "| name | type |", one per line, between a pair of "+---+" border lines
_BOX_ROW = re.compile(r"^\|\s*([^|]+?)\s*\|", re.MULTILINE)


class Ghauri(BaseParser):
    """Findings discovered by Ghauri, read from its standard output."""

    def _parse(self) -> None:
        """Dispatch to the right handler based on which configuration ran."""
        if not self.output:
            return
        configuration_pk = self.executor.execution.configuration_id
        if configuration_pk == _ENUMERATE_DATABASES_PK:
            self._parse_databases()
        elif configuration_pk == _ENUMERATE_TABLES_PK:
            self._parse_tables()
        elif configuration_pk == _ENUMERATE_COLUMNS_PK:
            self._parse_columns()
        elif configuration_pk in (_DUMP_SELECTED_PK, _DUMP_ALL_PK):
            self._parse_dump()

    def _items_after(self, marker: str) -> list[str]:
        """Return the "[*] name" items that follow a marker line in the output.

        Args:
            marker: Text that precedes the list, e.g. "available databases".

        Returns:
            The names found after the marker, or an empty list if the marker
            isn't in the output.
        """
        if marker not in self.output:
            return []
        after = self.output.split(marker, 1)[1]
        return self._ITEM.findall(after) if hasattr(self, "_ITEM") else _ITEM.findall(after)

    def _box_items_after(self, marker: str) -> list[str]:
        """Return the names listed in a box-drawing table that follows a marker.

        Ghauri lists tables and columns as ASCII box rows ("| name |"), unlike the
        "[*] name" bullet lines it uses for databases.

        Args:
            marker: Text that precedes the box, e.g. "Database:" or "Table:".

        Returns:
            The names found in the box rows, or an empty list if the marker isn't
            in the output. The border rows ("+---+") don't match the pattern, and
            a header row would too, but Ghauri's tables/columns output has none.
        """
        if marker not in self.output:
            return []
        after = self.output.split(marker, 1)[1]
        return [m.group(1).strip() for m in _BOX_ROW.finditer(after)]

    def _parse_databases(self) -> None:
        """Create one Database finding per database that Ghauri enumerated.

        The generic parent-resolution in BaseParser.create_finding() only knows
        how to link findings via a "host"/"port" field (matching what
        Target.create_finding_from_user_input() produces), so it can't resolve
        Database.target, which is a direct ForeignKey to the raw Target model,
        not to a Host finding. The target is set explicitly here instead, with
        linked_finding=True to skip that auto-resolution entirely.
        """
        target = self.executor.execution.task.target
        for name in self._items_after("available databases"):
            self.create_finding(Database, target=target, name=name, linked_finding=True)

    def _parse_tables(self) -> None:
        """Create one Table finding per table, linked to the scanned Database."""
        database = self.executor.findings_used_in_execution.get(Database)
        if not database:
            self.executor.logger.warning(
                "[Ghauri] No Database finding found in this execution's inputs; tables are discarded"
            )
            return
        for name in self._box_items_after("Database:"):
            self.create_finding(Table, database=database, name=name, linked_finding=True)

    def _parse_columns(self) -> None:
        """Create one Column finding per column, linked to the scanned Table."""
        table = self.executor.findings_used_in_execution.get(Table)
        if not table:
            self.executor.logger.warning(
                "[Ghauri] No Table finding found in this execution's inputs; columns are discarded"
            )
            return
        for name in self._box_items_after("Table:"):
            self.create_finding(Column, table=table, name=name, linked_finding=True)

    def _parse_dump(self) -> None:
        """Create a Vulnerability finding with the dumped data in its description.

        Ghauri works from a raw request file, so it never resolves a Port itself.
        The best-guess HTTP port already discovered for this target's host (if
        any) is used to host a DBMS Technology finding, and the Vulnerability is
        linked to that Technology, so it appears under the right host/port in the
        UI and in the report, and so the DBMS name lives in the Technology field
        rather than the Vulnerability's own name.
        """
        dbms_match = _DBMS.search(self.output)
        dbms = dbms_match.group("dbms").strip() if dbms_match else None
        technology = None
        host = Host.objects.filter(ip=self.executor.execution.task.target.target).first()
        if host:
            port = Port.objects.filter(host=host, service__icontains="http").first()
            if port and dbms:
                technology = self.create_finding(
                    Technology, port=port, name=dbms, linked_finding=True
                )
        fields = {
            "name": "SQL Injection Vulnerability",
            "description": "Ghauri completed a data dump. See the execution's raw output for the extracted rows.",
            "severity": Severity.HIGH,
            # SQL injection with data exfiltration is consistently rated in the critical
            # band regardless of the specific target; this is a representative baseline
            # score (CVSS 3.1) rather than one calculated against this exact instance
            "cvss_version": "3.1",
            "cvss_base_score": 9.8,
            "reference": "https://owasp.org/www-community/attacks/SQL_Injection",
        }
        if technology:
            fields["technology"] = technology
        self.create_finding(Vulnerability, linked_finding=True, **fields)
        if self.executor.execution.configuration_id == _DUMP_SELECTED_PK and technology:
            self._parse_dump_credentials(technology)

    # Column-name keywords that classify a dumped column as sensitive data. Checked in
    # this order so a column matching more than one group (e.g. "user_email") lands in
    # the first, most specific one; the plain "user" case falls into the username group.
    _SECRET_KEYWORDS = ("password", "passwd", "pwd", "secret", "hash", "token")
    _EMAIL_KEYWORDS = ("email", "mail")
    _USERNAME_KEYWORDS = ("username", "user", "login", "account", "uname")

    def _parse_dump_credentials(self, technology: Technology) -> None:
        """Create a Credential finding per dumped value in a sensitive column.

        Ghauri's dump output for a single column is a box-drawing table whose
        first row is the column name and the rest are the dumped values, one
        row per database record. Each value becomes its own Credential, filed
        under whichever field its column name suggests; the values aren't
        paired across columns (dumping "user" and "password" separately gives
        two lists of standalone Credential findings, not username+secret
        pairs), since Ghauri gives no way to align rows across two separate
        dump executions.

        Args:
            technology: DBMS Technology finding that the credentials are found on.
        """
        column = self.executor.findings_used_in_execution.get(Column)
        rows = self._box_items_after("Table:")
        if not column or len(rows) < 2:
            return
        column_name = column.name.lower()
        values = [v for v in rows[1:] if v]
        if any(k in column_name for k in self._SECRET_KEYWORDS):
            field = "secret"
        elif any(k in column_name for k in self._EMAIL_KEYWORDS):
            field = "email"
        elif any(k in column_name for k in self._USERNAME_KEYWORDS):
            field = "username"
        else:
            return
        context = (
            f"Extracted via SQL injection from table '{column.table.name}', "
            f"column '{column.name}'"
        )
        for value in values:
            self.create_finding(
                Credential, technology=technology, linked_finding=True, context=context, **{field: value}
            )
