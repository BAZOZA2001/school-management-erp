import frappe
from frappe import _

from school_management.reporting import student_roster


def execute(filters=None):
	columns = [
		{"label": _("Student"), "fieldname": "name", "fieldtype": "Link", "options": "student", "width": 120},
		{"label": _("First Name"), "fieldname": "first_name", "fieldtype": "Data", "width": 130},
		{"label": _("Last Name"), "fieldname": "last_name", "fieldtype": "Data", "width": 130},
		{"label": _("Student ID"), "fieldname": "student_id", "fieldtype": "Data", "width": 120},
		{
			"label": _("Academic Year"),
			"fieldname": "academic_year",
			"fieldtype": "Link",
			"options": "Academic Year",
			"width": 130,
		},
		{
			"label": _("Class"),
			"fieldname": "school_class",
			"fieldtype": "Link",
			"options": "School Class",
			"width": 120,
		},
		{"label": _("Status"), "fieldname": "studentstatus", "fieldtype": "Data", "width": 100},
		{"label": _("Admission Date"), "fieldname": "admission_date", "fieldtype": "Date", "width": 110},
	]
	return columns, student_roster(filters)
