import frappe
from frappe import _

from school_management.reporting import teacher_attendance_summary


def execute(filters=None):
	columns = [
		{"label": _("Teacher"), "fieldname": "teacher", "fieldtype": "Link", "options": "Teacher", "width": 140},
		{"label": _("Present"), "fieldname": "present", "fieldtype": "Int", "width": 80},
		{"label": _("Absent"), "fieldname": "absent", "fieldtype": "Int", "width": 80},
		{"label": _("Late"), "fieldname": "late", "fieldtype": "Int", "width": 80},
		{"label": _("On Leave"), "fieldname": "on_leave", "fieldtype": "Int", "width": 90},
		{"label": _("Excused"), "fieldname": "excused", "fieldtype": "Int", "width": 80},
		{"label": _("Total Days"), "fieldname": "total", "fieldtype": "Int", "width": 90},
		{
			"label": _("Attendance %"),
			"fieldname": "attendance_percentage",
			"fieldtype": "Percent",
			"width": 110,
		},
	]
	return columns, teacher_attendance_summary(filters)
