
"""
Mathematical Expression Analyzer

Module: report_generator.py
Purpose: Generates and exports analysis reports.
"""

import csv
import json
from datetime import datetime
from html import escape
from pathlib import Path

from core.history_manager import HistoryManager


class ReportGenerator:
    """Generates reports from persistent analysis history."""

    def __init__(self, history_manager=None):

        self.history_manager = (
            history_manager or HistoryManager()
        )

    # =====================================================
    # DATA RETRIEVAL
    # =====================================================

    def get_report_data(self, status="ALL"):

        records = self.history_manager.get_all_records()

        status = str(status).upper()

        if status not in ("ALL", "SUCCESS", "FAILED"):
            raise ValueError(
                "Status must be ALL, SUCCESS, or FAILED."
            )

        if status != "ALL":
            records = [
                record
                for record in records
                if record.get("status", "").upper() == status
            ]

        total = len(records)

        successful = sum(
            1 for record in records
            if record.get("status", "").upper() == "SUCCESS"
        )

        failed = sum(
            1 for record in records
            if record.get("status", "").upper() == "FAILED"
        )

        success_rate = (
            (successful / total) * 100
            if total else 0.0
        )

        return {
            "generated_at": datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            "statistics": {
                "total": total,
                "successful": successful,
                "failed": failed,
                "success_rate": round(success_rate, 2)
            },
            "records": records
        }

    # =====================================================
    # RESULT FORMATTING
    # =====================================================

    @staticmethod
    def _format_result(record):

        result = record.get("result", {})

        if not isinstance(result, dict):
            return str(result)

        value = result.get(
            "formatted_value",
            result.get(
                "value",
                result.get(
                    "final_result",
                    result.get("result", "N/A")
                )
            )
        )

        return str(value)

    @staticmethod
    def _format_errors(record):

        errors = record.get("errors", [])

        if not errors:
            return ""

        if isinstance(errors, list):
            return " | ".join(str(error) for error in errors)

        return str(errors)

    # =====================================================
    # JSON EXPORT
    # =====================================================

    def export_json(self, output_path, status="ALL"):

        data = self.get_report_data(status)

        output_path = Path(output_path)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with output_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
                default=str
            )

        return output_path

    # =====================================================
    # CSV EXPORT
    # =====================================================

    def export_csv(self, output_path, status="ALL"):

        data = self.get_report_data(status)

        output_path = Path(output_path)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        fields = [
            "id",
            "timestamp",
            "expression",
            "status",
            "result",
            "errors",
            "metadata"
        ]

        with output_path.open(
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fields
            )

            writer.writeheader()

            for record in data["records"]:

                writer.writerow({
                    "id": record.get("id", ""),
                    "timestamp": record.get("timestamp", ""),
                    "expression": record.get("expression", ""),
                    "status": record.get("status", ""),
                    "result": self._format_result(record),
                    "errors": self._format_errors(record),
                    "metadata": json.dumps(
                        record.get("metadata", {}),
                        ensure_ascii=False,
                        default=str
                    )
                })

        return output_path

    # =====================================================
    # HTML EXPORT
    # =====================================================

    def export_html(self, output_path, status="ALL"):

        data = self.get_report_data(status)
        statistics = data["statistics"]

        output_path = Path(output_path)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        rows = []

        for record in data["records"]:

            expression = escape(
                str(record.get("expression", ""))
            )

            timestamp = escape(
                str(record.get("timestamp", ""))
            )

            record_status = escape(
                str(record.get("status", "UNKNOWN"))
            )

            result = escape(
                self._format_result(record)
            )

            errors = escape(
                self._format_errors(record)
            )

            status_class = (
                "success"
                if record_status == "SUCCESS"
                else "failed"
            )

            rows.append(
                f"""
                <tr>
                    <td>{timestamp}</td>
                    <td><code>{expression}</code></td>
                    <td class="{status_class}">
                        {record_status}
                    </td>
                    <td>{result}</td>
                    <td>{errors or "—"}</td>
                </tr>
                """
            )

        if not rows:
            rows.append(
                """
                <tr>
                    <td colspan="5">
                        No analysis records available.
                    </td>
                </tr>
                """
            )

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>MathFlow Analysis Report</title>

<style>
    body {{
        font-family: Arial, sans-serif;
        background: #f1f5f9;
        color: #1e293b;
        margin: 0;
        padding: 35px;
    }}

    .container {{
        max-width: 1150px;
        margin: auto;
        background: white;
        padding: 30px;
        border-radius: 12px;
    }}

    h1 {{
        color: #1d4ed8;
        margin-bottom: 5px;
    }}

    .subtitle {{
        color: #64748b;
        margin-bottom: 25px;
    }}

    .stats {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 15px;
        margin-bottom: 30px;
    }}

    .stat {{
        background: #f1f5f9;
        padding: 18px;
        border-radius: 9px;
    }}

    .stat h2 {{
        margin: 5px 0;
        font-size: 26px;
    }}

    .stat p {{
        margin: 0;
        color: #64748b;
        font-size: 12px;
    }}

    table {{
        width: 100%;
        border-collapse: collapse;
        margin-top: 15px;
    }}

    th, td {{
        padding: 12px;
        border-bottom: 1px solid #e2e8f0;
        text-align: left;
        font-size: 13px;
    }}

    th {{
        background: #eff6ff;
    }}

    code {{
        font-family: Consolas, monospace;
    }}

    .success {{
        color: #16a34a;
        font-weight: bold;
    }}

    .failed {{
        color: #dc2626;
        font-weight: bold;
    }}

    @media print {{
        body {{
            background: white;
            padding: 0;
        }}

        .container {{
            box-shadow: none;
        }}
    }}
</style>
</head>

<body>
<div class="container">

    <h1>MathFlow Analysis Report</h1>

    <p class="subtitle">
        Generated: {escape(data["generated_at"])}
    </p>

    <div class="stats">
        <div class="stat">
            <p>TOTAL ANALYSES</p>
            <h2>{statistics["total"]}</h2>
        </div>

        <div class="stat">
            <p>SUCCESSFUL</p>
            <h2>{statistics["successful"]}</h2>
        </div>

        <div class="stat">
            <p>FAILED</p>
            <h2>{statistics["failed"]}</h2>
        </div>

        <div class="stat">
            <p>SUCCESS RATE</p>
            <h2>{statistics["success_rate"]}%</h2>
        </div>
    </div>

    <h2>Analysis Records</h2>

    <table>
        <thead>
            <tr>
                <th>Date</th>
                <th>Expression</th>
                <th>Status</th>
                <th>Result</th>
                <th>Errors</th>
            </tr>
        </thead>

        <tbody>
            {"".join(rows)}
        </tbody>
    </table>

</div>
</body>
</html>
"""

        with output_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            file.write(html_content)

        return output_path
