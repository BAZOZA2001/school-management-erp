import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate


class SchoolExam(Document):
	def validate(self):
		if not self.is_new() and frappe.db.get_value("School Exam", self.name, "status") == "Completed":
			frappe.throw(_("Completed Exams cannot be modified."))

		academic_year = frappe.db.get_value(
			"Academic Year", self.academic_year, ["start_date", "end_date"], as_dict=True
		)
		if not academic_year:
			frappe.throw(_("Select a valid Academic Year."))
		if frappe.db.get_value("School Class", self.school_class, "academic_year") != self.academic_year:
			frappe.throw(_("The selected Class must belong to the selected Academic Year."))
		if not getdate(academic_year.start_date) <= getdate(self.exam_date) <= getdate(academic_year.end_date):
			frappe.throw(_("Exam Date must fall within the Academic Year."))
		if flt(self.total_marks) <= 0:
			frappe.throw(_("Total Marks must be greater than zero."))
		if flt(self.passing_marks) < 0 or flt(self.passing_marks) > flt(self.total_marks):
			frappe.throw(_("Passing Marks must be between zero and Total Marks."))

		if self.subject:
			subject = frappe.db.get_value(
				"Subject", self.subject, ["status", "academic_year"], as_dict=True
			)
			if not subject or subject.status != "Active":
				frappe.throw(_("Select an Active Subject."))
			if subject.academic_year and subject.academic_year != self.academic_year:
				frappe.throw(_("Subject Academic Year must match the Exam Academic Year."))

		if self.teacher and frappe.db.get_value("Teacher", self.teacher, "status") != "Active":
			frappe.throw(_("Only an Active Teacher can be assigned to an Exam."))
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
				frappe.throw(_("Teachers can only manage Exams for their assigned classes."))
			if self.teacher and self.teacher != teacher:
				frappe.throw(_("Teachers can only assign themselves to an Exam."))
			self.teacher = teacher

		grades = set()
		minimums = set()
		for band in self.grade_bands:
			minimum = flt(band.minimum_percentage)
			if not (band.grade or "").strip():
				frappe.throw(_("Grade is required for every Grade Band."))
			if not 0 <= minimum <= 100:
				frappe.throw(_("Grade Band Minimum Percentage must be between 0 and 100."))
			if band.grade.casefold() in grades or minimum in minimums:
				frappe.throw(_("Grade names and minimum percentages must be unique within an Exam."))
			grades.add(band.grade.casefold())
			minimums.add(minimum)
		if not self.grade_bands:
			frappe.throw(_("Add at least one Grade Band."))
		if 0 not in minimums:
			frappe.throw(_("A Grade Band with a zero minimum is required to grade every result."))

		if self.status == "Completed":
			enrolled_students = set(
				frappe.get_all(
					"Student Enrollment",
					filters={
						"school_class": self.school_class,
						"academic_year": self.academic_year,
						"status": "Active",
					},
					pluck="student",
				)
			)
			result_students = set(
				frappe.get_all("Exam Result", filters={"exam": self.name}, pluck="student")
			)
			if not enrolled_students or enrolled_students - result_students:
				frappe.throw(
					_("Every actively enrolled Student must have an Exam Result before completion.")
				)

		duplicate = frappe.db.exists(
			"School Exam",
			{
				"school_class": self.school_class,
				"subject": self.subject,
				"term": self.term,
				"exam_type": self.exam_type,
				"exam_date": self.exam_date,
				"name": ["!=", self.name],
			},
		)
		if duplicate:
			frappe.throw(_("An Exam with this Class, Subject, Type, Term, and Date already exists."))
