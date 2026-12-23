# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate


class StudentEnrollment(Document):
	def validate(self):
		self.enrollment_number = self.enrollment_number or self.name
		student = frappe.db.get_value(
			"student",
			self.student,
			["student_id", "guardian_name", "guardian_phone", "guardian_email"],
			as_dict=True,
		)
		if not student:
			frappe.throw(_("Select a valid Student."))

		if self.student_id and self.student_id != student.student_id:
			frappe.throw(_("Student ID must match the selected Student."))
		self.student_id = student.student_id
		self.guardianname = self.guardianname or student.guardian_name
		self.guardian_phone = self.guardian_phone or student.guardian_phone
		self.guardian_email = self.guardian_email or student.guardian_email

		academic_year = frappe.db.get_value(
			"Academic Year", self.academic_year, ["start_date", "end_date"], as_dict=True
		)
		if not academic_year:
			frappe.throw(_("Select a valid Academic Year."))
		enrollment_date = getdate(self.enrollment_date)
		if not getdate(academic_year.start_date) <= enrollment_date <= getdate(academic_year.end_date):
			frappe.throw(_("Enrollment Date must fall within the Academic Year."))

		class_year = frappe.db.get_value("School Class", self.school_class, "academic_year")
		if class_year != self.academic_year:
			frappe.throw(_("The selected Class must belong to the selected Academic Year."))
		class_status, maximum_students = frappe.db.get_value(
			"School Class", self.school_class, ["class_status", "maximum_students"]
		)
		if class_status != "Active":
			frappe.throw(_("Only Active Classes can accept enrollments."))

		duplicate = frappe.db.exists(
			"Student Enrollment",
			{
				"student": self.student,
				"academic_year": self.academic_year,
				"status": ["not in", ["Withdrawn", "Cancelled", "Transferred"]],
				"name": ["!=", self.name],
			},
		)
		if duplicate:
			frappe.throw(_("This Student already has an enrollment for the Academic Year."))
		if self.status == "Active" and maximum_students:
			active_enrollments = frappe.db.count(
				"Student Enrollment",
				{
					"school_class": self.school_class,
					"status": "Active",
					"name": ["!=", self.name],
				},
			)
			if active_enrollments >= maximum_students:
				frappe.throw(_("The selected Class has reached its enrollment capacity."))

		if self.status == "Transferred":
			if not self.transfer_date:
				frappe.throw(_("Transfer Date is required for a transferred enrollment."))
			if getdate(self.transfer_date) < enrollment_date:
				frappe.throw(_("Transfer Date cannot be before the Enrollment Date."))

	def on_update(self):
		if self.status != "Active":
			return
		student = frappe.get_doc("student", self.student)
		if (
			student.academic_year != self.academic_year
			or student.school_class != self.school_class
			or student.studentstatus != "Active"
		):
			student.academic_year = self.academic_year
			student.school_class = self.school_class
			student.studentstatus = "Active"
			student.save(ignore_permissions=True)
