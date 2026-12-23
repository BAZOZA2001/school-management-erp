import frappe
from frappe import _

from school_management.reporting import fee_outstanding


def execute(filters=None):
	columns = [
		{"label": _("Student"), "fieldname": "student", "fieldtype": "Link", "options": "student", "width": 130},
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
		{
			"label": _("Fee Structure"),
			"fieldname": "fee_structure",
			"fieldtype": "Link",
			"options": "Fee Structure",
			"width": 140,
		},
		{"label": _("Currency"), "fieldname": "currency", "fieldtype": "Link", "options": "Currency", "width": 90},
		{
			"label": _("Expected"),
			"fieldname": "expected",
			"fieldtype": "Currency",
			"options": "currency",
			"width": 110,
		},
		{
			"label": _("Paid"),
			"fieldname": "paid",
			"fieldtype": "Currency",
			"options": "currency",
			"width": 110,
		},
		{
			"label": _("Outstanding"),
			"fieldname": "outstanding",
			"fieldtype": "Currency",
			"options": "currency",
			"width": 110,
		},
	]
	return columns, fee_outstanding(filters)
