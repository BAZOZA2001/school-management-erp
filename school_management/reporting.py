import frappe
from frappe import _
from frappe.utils import flt, getdate


def _validate_date_filters(filters):
	if filters.get("from_date") and filters.get("to_date"):
		if getdate(filters.from_date) > getdate(filters.to_date):
			frappe.throw(_("From Date cannot be after To Date."))


def student_roster(filters=None):
	filters = frappe._dict(filters or {})
	student_filters = {}
	for filter_name, fieldname in (
		("academic_year", "academic_year"),
		("school_class", "school_class"),
		("status", "studentstatus"),
	):
		if filters.get(filter_name):
			student_filters[fieldname] = filters[filter_name]

	return frappe.get_list(
		"student",
		filters=student_filters,
		fields=[
			"name",
			"first_name",
			"last_name",
			"student_id",
			"academic_year",
			"school_class",
			"studentstatus",
			"admission_date",
		],
		order_by="last_name asc, first_name asc",
		limit_page_length=0,
	)


def attendance_summary(filters=None):
	filters = frappe._dict(filters or {})
	_validate_date_filters(filters)
	attendance_filters = {}
	for filter_name, fieldname in (("academic_year", "academic_year"), ("school_class", "school_class")):
		if filters.get(filter_name):
			attendance_filters[fieldname] = filters[filter_name]
	if filters.get("from_date") and filters.get("to_date"):
		attendance_filters["attendance_date"] = [
			"between",
			[filters.from_date, filters.to_date],
		]
	elif filters.get("from_date"):
		attendance_filters["attendance_date"] = [">=", filters.from_date]
	elif filters.get("to_date"):
		attendance_filters["attendance_date"] = ["<=", filters.to_date]

	records = frappe.get_list(
		"Student Attendance",
		filters=attendance_filters,
		fields=["student", "status"],
		limit_page_length=0,
	)
	totals = {}
	for record in records:
		row = totals.setdefault(
			record.student,
			{"student": record.student, "present": 0, "absent": 0, "late": 0, "excused": 0, "total": 0},
		)
		row[record.status.casefold()] += 1
		row["total"] += 1

	for row in totals.values():
		row["attendance_percentage"] = (
			flt((row["present"] + row["late"]) / row["total"] * 100, 2) if row["total"] else 0
		)
	return sorted(totals.values(), key=lambda row: row["student"])


def teacher_attendance_summary(filters=None):
	filters = frappe._dict(filters or {})
	_validate_date_filters(filters)
	attendance_filters = {}
	if filters.get("academic_year"):
		attendance_filters["academic_year"] = filters.academic_year
	if filters.get("from_date") and filters.get("to_date"):
		attendance_filters["attendance_date"] = [
			"between",
			[filters.from_date, filters.to_date],
		]
	elif filters.get("from_date"):
		attendance_filters["attendance_date"] = [">=", filters.from_date]
	elif filters.get("to_date"):
		attendance_filters["attendance_date"] = ["<=", filters.to_date]

	records = frappe.get_list(
		"Teacher Attendance",
		filters=attendance_filters,
		fields=["teacher", "status"],
		limit_page_length=0,
	)
	totals = {}
	for record in records:
		row = totals.setdefault(
			record.teacher,
			{
				"teacher": record.teacher,
				"present": 0,
				"absent": 0,
				"late": 0,
				"on_leave": 0,
				"excused": 0,
				"total": 0,
			},
		)
		row[record.status.casefold().replace(" ", "_")] += 1
		row["total"] += 1

	for row in totals.values():
		row["attendance_percentage"] = (
			flt((row["present"] + row["late"]) / row["total"] * 100, 2) if row["total"] else 0
		)
	return sorted(totals.values(), key=lambda row: row["teacher"])


def fee_outstanding(filters=None):
	filters = frappe._dict(filters or {})
	as_of_date = getdate(filters.get("as_of_date"))
	enrollment_filters = {"status": "Active"}
	if filters.get("academic_year"):
		enrollment_filters["academic_year"] = filters.academic_year
	if filters.get("student"):
		enrollment_filters["student"] = filters.student

	enrollments = frappe.get_list(
		"Student Enrollment",
		filters=enrollment_filters,
		fields=["student", "academic_year", "school_class"],
		limit_page_length=0,
	)
	if not enrollments:
		return []

	class_years = {(row.school_class, row.academic_year) for row in enrollments}
	structures = frappe.get_list(
		"Fee Structure",
		filters={
			"status": "Active",
			"effective_from": ["<=", as_of_date],
		},
		fields=[
			"name",
			"school_class",
			"academic_year",
			"currency",
			"total_fee",
			"effective_from",
			"effective_to",
		],
		limit_page_length=0,
	)
	structures_by_class_year = {}
	for structure in structures:
		if (structure.school_class, structure.academic_year) not in class_years:
			continue
		if structure.effective_to and getdate(structure.effective_to) < as_of_date:
			continue
		key = (structure.school_class, structure.academic_year)
		current = structures_by_class_year.get(key)
		if not current or getdate(structure.effective_from) > getdate(current.effective_from):
			structures_by_class_year[key] = structure
	if not structures_by_class_year:
		return []

	enrollments = [
		row for row in enrollments if (row.school_class, row.academic_year) in structures_by_class_year
	]
	if not enrollments:
		return []
	structure_names = [structure.name for structure in structures_by_class_year.values()]
	payments = frappe.get_list(
		"Fee Payment",
		filters={
			"payment_status": "Paid",
			"fee_structure": ["in", structure_names],
		},
		fields=["student", "fee_structure", "amount_paid"],
		limit_page_length=0,
	)
	paid_by_student_structure = {}
	for payment in payments:
		key = (payment.student, payment.fee_structure)
		paid_by_student_structure[key] = paid_by_student_structure.get(key, 0) + flt(payment.amount_paid)

	rows = []
	for enrollment in enrollments:
		student = enrollment.student
		structure = structures_by_class_year[(enrollment.school_class, enrollment.academic_year)]
		paid = flt(paid_by_student_structure.get((student, structure.name), 0))
		expected = flt(structure.total_fee)
		rows.append(
			{
				"student": student,
				"academic_year": enrollment.academic_year,
				"school_class": enrollment.school_class,
				"fee_structure": structure.name,
				"currency": structure.currency,
				"expected": expected,
				"paid": paid,
				"outstanding": max(expected - paid, 0),
			}
		)
	return sorted(rows, key=lambda row: (row["student"], row["academic_year"]))
