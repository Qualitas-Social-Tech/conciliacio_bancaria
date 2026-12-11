import frappe
from frappe import _


@frappe.whitelist(methods=["GET"])
def get_user_name():
    try:
        # Get the current user
        user = frappe.session.user

        # Fetch the user's first name
        first_name = frappe.db.get_value("User", user, "first_name")

        if first_name:
            return {"first_name": first_name}
        else:
            return {"message": _("First name not found for the current user"), "error": "First name not found"}
    except Exception as e:
        frappe.log_error(f"Error in get_user_name: {str(e)}")
        return {"message": _("An error occurred while fetching the user name"), "error": str(e)}


@frappe.whitelist(allow_guest=False)
def get_csrf_token():
    try:
        frappe.response.headers = {}
        frappe.response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        frappe.response.headers["Pragma"] = "no-cache"
        frappe.response.headers["Expires"] = "0"
    except Exception as e:
        frappe.log_error(f"Error setting response headers: {str(e)}")
    return {"csrf_token": frappe.session.data.csrf_token}
