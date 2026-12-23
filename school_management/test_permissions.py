from unittest.mock import patch

from frappe import _dict
from frappe.tests.utils import FrappeTestCase

from school_management.permissions import has_permission, school_exam_query, student_query


class TestSchoolPermissions(FrappeTestCase):
	def test_assigned_teacher_can_create_attendance(self):
		doc = _dict(doctype="Student Attendance", student="STU-1", school_class="CLS-1")
		with (
			patch("school_management.permissions.frappe.get_roles", return_value=["School Teacher"]),
			patch(
				"school_management.permissions._has_assigned_student_access",
				return_value=True,
			),
			patch("school_management.permissions._is_teacher_for_class", return_value=True),
		):
			self.assertTrue(has_permission(doc, "create", user="teacher@example.com"))

	def test_teacher_cannot_create_attendance_outside_assigned_class(self):
		doc = _dict(doctype="Student Attendance", student="STU-1", school_class="CLS-2")
		with (
			patch("school_management.permissions.frappe.get_roles", return_value=["School Teacher"]),
			patch(
				"school_management.permissions._has_assigned_student_access",
				return_value=True,
			),
			patch("school_management.permissions._is_teacher_for_class", return_value=False),
		):
			self.assertFalse(has_permission(doc, "create", user="teacher@example.com"))

	def test_guardian_and_teacher_roles_have_union_exam_visibility(self):
		with patch(
			"school_management.permissions.frappe.get_roles",
			return_value=["School Teacher", "School Guardian"],
		), patch("school_management.permissions._escape", return_value="'teacher@example.com'"):
			condition = school_exam_query(user="teacher@example.com")

		self.assertIn("access_teacher.user", condition)
		self.assertIn("access_guardian.user", condition)

	def test_guardian_role_does_not_inherit_teacher_record_access(self):
		with patch(
			"school_management.permissions.frappe.get_roles",
			return_value=["School Guardian"],
		), patch("school_management.permissions._escape", return_value="'guardian@example.com'"):
			condition = student_query(user="guardian@example.com")

		self.assertIn("tabGuardian", condition)
		self.assertNotIn("tabTeacher", condition)
