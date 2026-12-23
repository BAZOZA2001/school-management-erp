import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ExamResult(Document):
	def validate(self):
		exam = frappe.db.get_value(
			"School Exam",
			self.exam,
			[
				"academic_year",
				"school_class",
				"subject",
				"total_marks",
				"passing_marks",
				"status",
			],
			as_dict=True,
		)
		if not exam:
			frappe.throw(_("Select a valid Exam."))
		if exam.status != "Open":
			frappe.throw(_("Results can only be recorded for an Open Exam."))
		if flt(self.marks_obtained) < 0 or flt(self.marks_obtained) > flt(exam.total_marks):
			frappe.throw(_("Marks Obtained must be between zero and Total Marks."))

		enrollment = frappe.db.get_value(
			"Student Enrollment",
			{
				"student": self.student,
				"academic_year": exam.academic_year,
				"school_class": exam.school_class,
				"status": "Active",
			},
			"name",
		)
		if not enrollment:
			frappe.throw(_("Student must be actively enrolled in the Exam's Class and Academic Year."))
		self.student_enrollment = enrollment
		self.subject = exam.subject
		self.total_marks = flt(exam.total_marks)
		self.percentage = flt((flt(self.marks_obtained) / flt(exam.total_marks)) * 100, 2)

		grade_bands = frappe.get_all(
			"Exam Grade Band",
			filters={"parent": self.exam, "parenttype": "School Exam"},
			fields=["grade", "minimum_percentage"],
			order_by="minimum_percentage desc",
		)
		self.grade = next(
			(
				band.grade
				for band in grade_bands
				if self.percentage >= flt(band.minimum_percentage)
			),
			None,
		)
		if not self.grade:
			frappe.throw(_("Configure a Grade Band that covers this result's percentage."))

		self.result_status = "Pass" if flt(self.marks_obtained) >= flt(exam.passing_marks) else "Fail"
		duplicate = frappe.db.exists(
			"Exam Result",
			{"exam": self.exam, "student": self.student, "name": ["!=", self.name]},
		)
		if duplicate:
			frappe.throw(_("A result already exists for this Student and Exam."))
		self.entered_by = self.entered_by or frappe.session.user
