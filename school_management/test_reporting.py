from unittest.mock import patch

from frappe import _dict
from frappe.tests.utils import FrappeTestCase

from school_management.reporting import attendance_summary, fee_outstanding


class TestSchoolReporting(FrappeTestCase):
	@patch("school_management.reporting.frappe.get_list")
	def test_attendance_summary_counts_present_and_late(self, get_list):
		get_list.return_value = [
			_dict(student="STU-1", status="Present"),
			_dict(student="STU-1", status="Late"),
			_dict(student="STU-1", status="Absent"),
		]

		rows = attendance_summary({"academic_year": "AY-1"})

		self.assertEqual(rows[0]["total"], 3)
		self.assertEqual(rows[0]["attendance_percentage"], 66.67)
		self.assertEqual(get_list.call_args.kwargs["filters"]["academic_year"], "AY-1")

	@patch("school_management.reporting.frappe.get_list")
	def test_fee_outstanding_subtracts_paid_amounts_for_active_enrollment(self, get_list):
		get_list.side_effect = [
			[
				_dict(student="STU-1", academic_year="AY-1", school_class="CLS-1")
			],
			[
				_dict(
					name="FEE-1",
					school_class="CLS-1",
					academic_year="AY-1",
					currency="USD",
					total_fee=100,
					effective_from="2025-01-01",
					effective_to="2025-12-31",
				)
			],
			[_dict(student="STU-1", fee_structure="FEE-1", amount_paid=35)],
		]

		rows = fee_outstanding({"as_of_date": "2025-06-01", "academic_year": "AY-1"})

		self.assertEqual(rows[0]["expected"], 100)
		self.assertEqual(rows[0]["paid"], 35)
		self.assertEqual(rows[0]["outstanding"], 65)
