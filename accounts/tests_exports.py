import csv
import io
import zipfile

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from students.models import Student

User = get_user_model()


class AdminDataExportTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="export_admin", password="TestPass123!", role="ADMIN"
        )
        self.counsellor = User.objects.create_user(
            username="export_counsellor", password="TestPass123!",
            role="COUNSELLOR", first_name="Export", last_name="Counsellor",
            email="counsellor@example.com",
        )
        student_user = User.objects.create_user(
            username="export_student", password="StudentPass123!", role="STUDENT"
        )
        Student.objects.create(
            user=student_user,
            full_name="Export Student",
            email="student@example.com",
            phone="9876543210",
            assigned_counsellor=self.counsellor,
        )

    def test_only_admin_can_open_export_centre(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("data_export_center"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Complete Data Workbook")

        self.client.force_login(self.counsellor)
        self.assertEqual(self.client.get(reverse("data_export_center")).status_code, 403)

    def test_student_csv_contains_student_records(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("export_students_csv"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])
        content = response.content.decode("utf-8-sig")
        self.assertIn("Student ID", content)
        self.assertIn("Export Student", content)
        self.assertIn("9876543210", content)

    def test_counsellor_csv_contains_counsellor_records(self):
        self.client.force_login(self.admin)

        response = self.client.get(
        reverse("export_counsellors_csv")
    )

        self.assertEqual(response.status_code, 200)

        content = response.content.decode('utf-8-sig')
        rows = list(csv.DictReader(io.StringIO(content)))

        self.assertEqual(len(rows), 1)

        self.assertEqual(
            rows[0]['First Name'],
            'Export'
        )

        self.assertEqual(
            rows[0]['Last Name'],
            'Counsellor'
        )

        self.assertEqual(
            rows[0]['Username'],
            'export_counsellor'
        )

    def test_combined_excel_contains_two_sheets_and_is_valid_zip(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("export_all_xlsx"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("spreadsheetml.sheet", response["Content-Type"])
        workbook = zipfile.ZipFile(io.BytesIO(response.content))
        self.assertIn("xl/worksheets/sheet1.xml", workbook.namelist())
        self.assertIn("xl/worksheets/sheet2.xml", workbook.namelist())
        workbook_xml = workbook.read("xl/workbook.xml").decode("utf-8")
        self.assertIn('name="Students"', workbook_xml)
        self.assertIn('name="Counsellors"', workbook_xml)

    def test_export_urls_reject_non_admin_users(self):
        self.client.force_login(self.counsellor)
        for route_name in (
            "export_students_csv", "export_counsellors_csv",
            "export_students_xlsx", "export_counsellors_xlsx", "export_all_xlsx",
        ):
            with self.subTest(route=route_name):
                self.assertEqual(self.client.get(reverse(route_name)).status_code, 403)

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(reverse("export_students_csv"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_student_export_does_not_contain_password_or_hash_fields(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("export_students_csv"))
        content = response.content.decode("utf-8-sig").lower()
        self.assertNotIn("password", content)
        self.assertNotIn("password_hash", content)
