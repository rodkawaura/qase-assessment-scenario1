"""
Qase API v1 Client
Handles all API interactions with the Qase API
"""

import requests


QASE_API_BASE = "https://api.qase.io/v1"


class QaseClient:
    def __init__(self, api_token):
        self.api_token = api_token
        self.headers = {
            "Content-Type": "application/json",
            "Token": api_token
        }

    # -------------------------------
    # Generic GET
    # -------------------------------
    def get(self, endpoint, params=None):
        url = f"{QASE_API_BASE}/{endpoint}"
        r = requests.get(url, headers=self.headers, params=params)
        if not r.ok:
            error_msg = r.text[:200] if len(r.text) > 200 else r.text
            raise Exception(f"GET {url} failed: {r.status_code}\nResponse: {error_msg}\nHeaders sent: {self.headers}")
        return r.json()

    # -------------------------------
    # Generic POST
    # -------------------------------
    def post(self, endpoint, payload):
        url = f"{QASE_API_BASE}/{endpoint}"
        r = requests.post(url, headers=self.headers, json=payload)
        if not r.ok:
            raise Exception(f"POST {url} failed: {r.status_code} {r.text}")
        return r.json()

    # -------------------------------
    # Fetch test cases from a project
    # -------------------------------
    def get_cases(self, project_code):
        """Fetch all test cases from a project"""
        all_cases = []
        offset = 0
        limit = 100

        while True:
            data = self.get(
                f"case/{project_code}",
                params={"limit": limit, "offset": offset}
            )
            items = data["result"]["entities"]
            if not items:
                break
            all_cases.extend(items)
            offset += limit

        return all_cases

    # -------------------------------
    # Get custom field ID by name
    # -------------------------------
    def get_custom_field_id(self, project_code, field_name):
        """Get custom field ID by field name"""
        data = self.get(f"custom_field", params={"project_code": project_code})
        entities = data.get("result", {}).get("entities", [])
        
        for field in entities:
            if field.get("name") == field_name:
                return field.get("id")
        
        return None

    # -------------------------------
    # Fetch results from a run
    # -------------------------------
    def get_run_results(self, project_code, run_id):
        """Fetch all results from a run"""
        results = []
        offset = 0
        limit = 100

        while True:
            data = self.get(
                f"result/{project_code}",
                params={"run_id": run_id, "limit": limit, "offset": offset}
            )
            entities = data["result"]["entities"]
            if not entities:
                break
            results.extend(entities)
            offset += limit

        return results

    # -------------------------------
    # Create result in a run
    # -------------------------------
    def post_result(
        self,
        project_code,
        run_id,
        case_id,
        status,
        comment,
        time_spent=None,
        attachments=None
    ):
        """Post a result to a project run"""
        payload = {
            "case_id": case_id,
            "status": status,
            "comment": comment or "",
        }

        if time_spent:
            payload["time"] = time_spent

        if attachments:
            payload["attachments"] = attachments

        return self.post(f"result/{project_code}/{run_id}", payload)
