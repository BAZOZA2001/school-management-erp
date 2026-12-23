# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_time, getdate


class StudentAttendance(Document):
	def validate(self):
		enrollment = frappe.db.get_value(
			"Student Enrollment",
			{
				"student": self.student,
				"academic_year": self.academic_year,
				"school_class": self.school_class,
				"status": "Active",
			},
			["name", "enrollment_date"],
			as_dict=True,
		)
		if not enrollment:
			frappe.throw(_("Student must have an active enrollment in the selected Class and Academic Year."))
		roles = set(frappe.get_roles())
		if "School Teacher" in roles and not roles & {
			"System Manager",
			"School Administrator",
			"School Registrar",
		}:
			teacher = frappe.db.get_value(
				"Teacher",
				{"user": frappe.session.user, "status": "Active"},
				"name",
			)
			assigned_class = teacher and (
				frappe.db.exists("School Class", {"name": self.school_class, "class_teacher": teacher})
				or frappe.db.exists(
					"School Class", {"name": self.school_class, "assistant_teacher": teacher}
				)
			)
			if not assigned_class:
				frappe.throw(_("Teachers can only record attendance for their assigned classes."))
		if self.student_enrollment and self.student_enrollment != enrollment.name:
			frappe.throw(_("Student Enrollment does not match the selected Student, Class, and Academic Year."))
		self.student_enrollment = enrollment.name

		academic_year = frappe.db.get_value(
			"Academic Year", self.academic_year, ["start_date", "end_date"], as_dict=True
		)
		if not academic_year:
			frappe.throw(_("Select a valid Academic Year."))
		attendance_date = getdate(self.attendance_date)
		if not getdate(academic_year.start_date) <= attendance_date <= getdate(academic_year.end_date):
			frappe.throw(_("Attendance Date must fall within the Academic Year."))
		if attendance_date < getdate(enrollment.enrollment_date):
			frappe.throw(_("Attendance Date cannot be before the Student's enrollment."))
		if self.late_minutes and self.late_minutes < 0:
			frappe.throw(_("Late Minutes cannot be negative."))
		if self.status == "Late" and not self.late_minutes:
			frappe.throw(_("Late Minutes must be greater than zero for Late attendance."))
		if self.status in ("Absent", "Excused") and not self.absence_reason:
			frappe.throw(_("A reason is required when the Student is Absent or Excused."))
		if self.arrival_time and self.departure_time and get_time(self.departure_time) <= get_time(self.arrival_time):
			frappe.throw(_("Departure Time must be after Arrival Time."))

		duplicate = frappe.db.exists(
			"Student Attendance",
			{
				"student": self.student,
				"attendance_date": self.attendance_date,
				"name": ["!=", self.name],
			},
		)
		if duplicate:
			frappe.throw(_("Attendance has already been recorded for this Student on this date."))

		self.recorded_by = self.recorded_by or frappe.session.user
