# Copyright (c) 2026, ISHIMWE Joel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_time, getdate


class TeacherAttendance(Document):
	def validate(self):
		teacher_status = frappe.db.get_value("Teacher", self.teacher, "status")
		if teacher_status != "Active":
			frappe.throw(_("Only Active Teachers can have attendance recorded."))

		academic_year = frappe.db.get_value(
			"Academic Year", self.academic_year, ["start_date", "end_date"], as_dict=True
		)
		if not academic_year:
			frappe.throw(_("Select a valid Academic Year."))
		attendance_date = getdate(self.attendance_date)
		if not getdate(academic_year.start_date) <= attendance_date <= getdate(academic_year.end_date):
			frappe.throw(_("Attendance Date must fall within the Academic Year."))
		if self.late_minutes and self.late_minutes < 0:
			frappe.throw(_("Late Minutes cannot be negative."))
		if self.status == "Late" and not self.late_minutes:
			frappe.throw(_("Late Minutes must be greater than zero for Late attendance."))
		if self.status in ("Absent", "Excused", "On Leave") and not self.absence_reason:
			frappe.throw(_("A reason is required for this attendance status."))
		if self.arrival_time and self.departure_time and get_time(self.departure_time) <= get_time(self.arrival_time):
			frappe.throw(_("Departure Time must be after Arrival Time."))

		duplicate = frappe.db.exists(
			"Teacher Attendance",
			{
				"teacher": self.teacher,
				"attendance_date": self.attendance_date,
				"name": ["!=", self.name],
			},
		)
		if duplicate:
			frappe.throw(_("Attendance has already been recorded for this Teacher on this date."))

		self.recorded_by = self.recorded_by or frappe.session.user
