const SCHOOL_WORKSPACE = "School Management";
const SCHOOL_LOGO = "/assets/school_management/images/school-management.svg";

function applySchoolBranding() {
	document.body.classList.add("school-management-desk");

	const logo = document.querySelector(".navbar-home .app-logo");
	if (logo && logo.getAttribute("src") !== SCHOOL_LOGO) {
		logo.setAttribute("src", SCHOOL_LOGO);
		logo.setAttribute("alt", "School Management System");
	}

	document.querySelector(".navbar-home")?.setAttribute("aria-label", "School Management System");
}

function showSchoolWorkspace() {
	const route = frappe.router.current_route || [];
	const isSchoolWorkspace = route[0] === "Workspaces" && route[1] === SCHOOL_WORKSPACE;
	document.body.classList.toggle("school-management-home", isSchoolWorkspace);

	if (route[0] === "Workspaces" && route[1] === "Home") {
		frappe.set_route(frappe.router.slug(SCHOOL_WORKSPACE));
	}
}

$(document).on("app_ready", function () {
	applySchoolBranding();
	showSchoolWorkspace();
	frappe.router.on("change", () => {
		applySchoolBranding();
		showSchoolWorkspace();
	});
});
