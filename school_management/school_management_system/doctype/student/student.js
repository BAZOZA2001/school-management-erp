frappe.ui.form.on("student", {
	refresh(frm) {
		if (
			frm.is_new() ||
			!["System Manager", "School Administrator", "School Registrar"].some((role) =>
				frappe.user.has_role(role)
			)
		) {
			return;
		}

		frm.add_custom_button(__("Generate Report Card"), () => {
			frappe.prompt(
				[
					{
						fieldname: "academic_year",
						label: __("Academic Year"),
						fieldtype: "Link",
						options: "Academic Year",
						reqd: 1,
					},
					{
						fieldname: "term",
						label: __("Term"),
						fieldtype: "Select",
						options: "Term 1\nTerm 2\nTerm 3",
						reqd: 1,
					},
				],
				(values) => {
					frappe.call({
						method: "school_management.school_management_system.doctype.student_report_card.student_report_card.generate_report_card",
						args: {
							student: frm.doc.name,
							academic_year: values.academic_year,
							term: values.term,
						},
						freeze: true,
						freeze_message: __("Generating report card..."),
					}).then((response) => {
						if (response.message) {
							frappe.set_route("Form", "Student Report Card", response.message);
						}
					});
				},
				__("Generate Report Card"),
				__("Generate")
			);
		});
	},
});
