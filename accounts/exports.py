"""Admin-only CSV and Excel exports for student and counsellor records.

The XLSX writer intentionally uses Python's standard library so this feature
adds no third-party package dependency to MiDE AURA.
"""

import csv
import io
import logging
import zipfile
from datetime import datetime
from xml.sax.saxutils import escape

from django.contrib.auth import get_user_model
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from accounts.decorators import role_required
from students.models import Student

User = get_user_model()
logger = logging.getLogger(__name__)


STUDENT_HEADERS = [
    "Student ID", "Full Name", "Email", "Mobile", "Date of Birth",
    "Gender", "Address", "City", "State", "Pincode", "Guardian Name",
    "Guardian Mobile", "Qualification", "Stream", "Passing Year",
    "Percentage", "Preferred Course", "Course Preferences", "Status",
    "Assigned Counsellor", "Login Username", "Login Account Active",
    "Registered On", "Last Updated",
]

COUNSELLOR_HEADERS = [
    "User ID", "Username", "First Name", "Last Name", "Email",
    "Account Active", "Assigned Student Count", "Date Joined", "Last Login",
]


def _display(value):
    """Convert model values into stable, spreadsheet-friendly text."""
    if value is None:
        return ""
    if hasattr(value, "isoformat"):
        return value.isoformat(sep=" ") if isinstance(value, datetime) else value.isoformat()
    return str(value)


def _student_rows():
    students = (
        Student.objects.select_related("user", "assigned_counsellor")
        .prefetch_related("course_preferences__course")
        .order_by("created_at", "pk")
    )
    rows = []
    for student in students:
        preferences = ", ".join(
            preference.course.name
            for preference in student.course_preferences.all()
        )
        counsellor = student.assigned_counsellor
        account = student.user
        rows.append([
            student.student_id,
            student.full_name,
            student.email,
            student.phone,
            _display(student.date_of_birth),
            student.get_gender_display() if student.gender else "",
            student.address,
            student.city,
            student.state,
            student.pincode,
            student.guardian_name,
            student.guardian_phone,
            student.qualification,
            student.stream,
            _display(student.passing_year),
            _display(student.percentage),
            student.preferred_course,
            preferences,
            student.get_status_display(),
            counsellor.get_full_name() or counsellor.username if counsellor else "",
            account.username if account else "",
            ("Yes" if account.is_active else "No") if account else "No login account",
            _display(student.created_at),
            _display(student.updated_at),
        ])
    return rows


def _counsellor_rows():
    counsellors = (
        User.objects.filter(role="COUNSELLOR")
        .annotate(assigned_student_count=Count("assigned_students", distinct=True))
        .order_by("first_name", "last_name", "username")
    )
    return [[
        counsellor.pk,
        counsellor.username,
        counsellor.first_name,
        counsellor.last_name,
        counsellor.email,
        "Yes" if counsellor.is_active else "No",
        counsellor.assigned_student_count,
        _display(counsellor.date_joined),
        _display(counsellor.last_login),
    ] for counsellor in counsellors]


def _safe_csv_cell(value):
    """Reduce formula-injection risk when CSVs are opened in spreadsheet apps."""
    text = _display(value)
    if text.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def _csv_response(headers, rows, filename):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(headers)
    writer.writerows([_safe_csv_cell(value) for value in row] for row in rows)

    response = HttpResponse(
        "\ufeff" + buffer.getvalue(),
        content_type="text/csv; charset=utf-8",
    )
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response["Cache-Control"] = "private, no-store"
    return response


def _column_name(number):
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def _worksheet_xml(headers, rows):
    """Build a minimal valid XLSX worksheet using inline string cells."""
    xml_rows = []
    all_rows = [headers] + rows
    for row_number, row in enumerate(all_rows, start=1):
        cells = []
        for column_number, value in enumerate(row, start=1):
            cell_ref = f"{_column_name(column_number)}{row_number}"
            safe_value = escape(_display(value))
            cells.append(
                f'<c r="{cell_ref}" t="inlineStr"><is><t xml:space="preserve">'
                f"{safe_value}</t></is></c>"
            )
        xml_rows.append(f'<row r="{row_number}">{"".join(cells)}</row>')
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(xml_rows)}</sheetData></worksheet>'
    )


def _xlsx_bytes(sheets):
    """Return an XLSX workbook. Each sheet is (name, headers, rows)."""
    output = io.BytesIO()
    sheet_overrides = "".join(
        f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        for i in range(1, len(sheets) + 1)
    )
    workbook_sheets = "".join(
        f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>'
        for i, (name, _headers, _rows) in enumerate(sheets, start=1)
    )
    relationships = "".join(
        f'<Relationship Id="rId{i}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        f'Target="worksheets/sheet{i}.xml"/>'
        for i in range(1, len(sheets) + 1)
    )

    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as workbook:
        workbook.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            f"{sheet_overrides}</Types>",
        )
        workbook.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="xl/workbook.xml"/></Relationships>',
        )
        workbook.writestr(
            "xl/workbook.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f"<sheets>{workbook_sheets}</sheets></workbook>",
        )
        workbook.writestr(
            "xl/_rels/workbook.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f"{relationships}</Relationships>",
        )
        for index, (_name, headers, rows) in enumerate(sheets, start=1):
            workbook.writestr(
                f"xl/worksheets/sheet{index}.xml",
                _worksheet_xml(headers, rows),
            )
    return output.getvalue()


def _xlsx_response(sheets, filename):
    response = HttpResponse(
        _xlsx_bytes(sheets),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response["Cache-Control"] = "private, no-store"
    return response


def _filename(prefix, extension):
    timestamp = timezone.localtime().strftime("%Y%m%d_%H%M%S")
    return f"mide_aura_{prefix}_{timestamp}.{extension}"


@role_required("ADMIN")
def data_export_center(request):
    context = {
        "student_count": Student.objects.count(),
        "counsellor_count": User.objects.filter(role="COUNSELLOR").count(),
    }
    return render(request, "accounts/data_exports.html", context)


@role_required("ADMIN")
def export_students_csv(request):
    logger.info("MiDE AURA data export: students CSV requested by user_id=%s", request.user.pk)
    return _csv_response(STUDENT_HEADERS, _student_rows(), _filename("students", "csv"))


@role_required("ADMIN")
def export_counsellors_csv(request):
    logger.info("MiDE AURA data export: counsellors CSV requested by user_id=%s", request.user.pk)
    return _csv_response(COUNSELLOR_HEADERS, _counsellor_rows(), _filename("counsellors", "csv"))


@role_required("ADMIN")
def export_students_xlsx(request):
    logger.info("MiDE AURA data export: students XLSX requested by user_id=%s", request.user.pk)
    return _xlsx_response(
        [("Students", STUDENT_HEADERS, _student_rows())],
        _filename("students", "xlsx"),
    )


@role_required("ADMIN")
def export_counsellors_xlsx(request):
    logger.info("MiDE AURA data export: counsellors XLSX requested by user_id=%s", request.user.pk)
    return _xlsx_response(
        [("Counsellors", COUNSELLOR_HEADERS, _counsellor_rows())],
        _filename("counsellors", "xlsx"),
    )


@role_required("ADMIN")
def export_all_xlsx(request):
    logger.info("MiDE AURA data export: combined XLSX requested by user_id=%s", request.user.pk)
    return _xlsx_response(
        [
            ("Students", STUDENT_HEADERS, _student_rows()),
            ("Counsellors", COUNSELLOR_HEADERS, _counsellor_rows()),
        ],
        _filename("complete_data", "xlsx"),
    )
