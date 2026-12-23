import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, now_datetime


class StudentReportCard(Document):
	def validate(self):
		if self.name and frappe.db.exists("Student Report Card", self.name):
			frappe.throw(_("Generated Report Cards are snapshots and cannot be edited."))
		enrollment = frappe.db.get_value(
			"Student Enrollment",
			self.student_enrollment,
			["student", "academic_year", "school_class", "status"],
			as_dict=True,
		)
		if (
			not enrollment
			or enrollment.student != self.student
			or enrollment.academic_year != self.academic_year
			or enrollment.school_class != self.school_class
			or enrollment.status != "Active"
		):
			frappe.throw(_("Report Card must match an active Student Enrollment."))
		if not self.subjects:
			frappe.throw(_("A Report Card must include at least one Exam Result."))


@frappe.whitelist()
def generate_report_card(student, academic_year, term):
	frappe.has_permission("Student Report Card", "create", throw=True)
	student_doc = frappe.get_doc("student", student)
	frappe.has_permission("student", "read", doc=student_doc, throw=True)

	existing = frappe.get_list(
		"Student Report Card",
		filters={"student": student, "academic_year": academic_year, "term": term},
		fields=["name"],
		limit_page_length=1,
	)
	if existing:
		frappe.throw(_("A Report Card already exists for this Student, Academic Year, and Term."))

	enrollments = frappe.get_list(
		"Student Enrollment",
		filters={
			"student": student,
			"academic_year": academic_year,
			"status": "Active",
		},
		fields=["name", "school_class"],
		limit_page_length=1,
	)
	if not enrollments:
		frappe.throw(_("Student must have an active enrollment for the selected Academic Year."))

	exams = frappe.get_list(
		"School Exam",
		filters={
			"academic_year": academic_year,
			"school_class": enrollments[0].school_class,
			"term": term,
			"status": "Completed",
		},
		fields=["name"],
		limit_page_length=0,
	)
	if not exams:
		frappe.throw(_("No completed Exams were found for the selected term."))

	results = frappe.get_list(
		"Exam Result",
		filters={
			"student": student,
			"exam": ["in", [exam.name for exam in exams]],
		},
		fields=[
			"name",
			"exam",
			"subject",
			"marks_obtained",
			"total_marks",
			"percentage",
			"grade",
			"result_status",
		],
		limit_page_length=0,
	)
	if not results:
		frappe.throw(_("No Exam Results were found for this Student and term."))

	report_card = frappe.get_doc(
		{
			"doctype": "Student Report Card",
			"student": student,
			"student_enrollment": enrollments[0].name,
			"academic_year": academic_year,
			"school_class": enrollments[0].school_class,
			"term": term,
			"generated_by": frappe.session.user,
			"generated_on": now_datetime(),
			"subjects": [
				{
					"subject": result.subject,
					"exam": result.exam,
					"marks_obtained": result.marks_obtained,
					"total_marks": result.total_marks,
					"percentage": result.percentage,
					"grade": result.grade,
					"result_status": result.result_status,
				}
				for result in results
			],
		}
	)

	total_marks = sum(flt(result.marks_obtained) for result in results)
	maximum_marks = sum(flt(result.total_marks) for result in results)
	report_card.overall_percentage = flt(total_marks / maximum_marks * 100, 2)
	report_card.insert()
	return report_card.name
