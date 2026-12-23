frappe.query_reports["Student Roster"] = {
	filters: [
		{
			fieldname: "academic_year",
			label: __("Academic Year"),
			fieldtype: "Link",
			options: "Academic Year",
		},
		{
			fieldname: "school_class",
			label: __("Class"),
			fieldtype: "Link",
			options: "School Class",
		},
		{
			fieldname: "status",
			label: __("Student Status"),
			fieldtype: "Select",
			options: "\nActive\nInactive\nGraduated\nTransferred\nSuspended",
		},
	],
};
