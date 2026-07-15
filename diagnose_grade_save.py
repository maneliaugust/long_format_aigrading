"""
diagnose_grade_save.py - One-off diagnostic.

Calls mod_assign_save_grade for ONE learner and prints the FULL raw response
(not just checking for "exception"), then re-fetches that learner's
submission status so we can see exactly what Moodle actually stored.

Usage:
    python diagnose_grade_save.py --assignment-id 1 --userid 4 --grade 28.5
"""

import argparse
import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

MOODLE_BASE_URL = os.getenv("MOODLE_BASE_URL", "http://localhost:8080")
MOODLE_TOKEN = os.getenv("MOODLE_TOKEN")
REST_ENDPOINT = f"{MOODLE_BASE_URL}/webservice/rest/server.php"


def raw_call(wsfunction, params, method="GET"):
    payload = {
        "wstoken": MOODLE_TOKEN,
        "wsfunction": wsfunction,
        "moodlewsrestformat": "json",
        **params,
    }
    if method == "POST":
        resp = requests.post(REST_ENDPOINT, data=payload)
    else:
        resp = requests.get(REST_ENDPOINT, params=payload)
    resp.raise_for_status()
    return resp.json()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--assignment-id", type=int, required=True)
    parser.add_argument("--userid", type=int, required=True)
    parser.add_argument("--grade", type=float, required=True)
    args = parser.parse_args()

    print("=" * 70)
    print("STEP 1: Calling mod_assign_save_grade directly")
    print("=" * 70)
    save_params = {
        "assignmentid": args.assignment_id,
        "userid": args.userid,
        "grade": args.grade,
        "attemptnumber": -1,
        "addattempt": 0,
        "workflowstate": "",
        "applytoall": 0,
        "plugindata[assignfeedbackcomments_editor][text]": "diagnostic test",
        "plugindata[assignfeedbackcomments_editor][format]": 1,
    }
    save_response = raw_call("mod_assign_save_grade", save_params, method="POST")
    print(json.dumps(save_response, indent=2))

    print()
    print("=" * 70)
    print("STEP 2: Fetching current submission status for this user")
    print("=" * 70)
    status_response = raw_call(
        "mod_assign_get_submission_status",
        {"assignid": args.assignment_id, "userid": args.userid},
    )
    print(json.dumps(status_response, indent=2))

    print()
    print("=" * 70)
    print("STEP 3: Fetching gradebook grade via mod_assign_get_grades")
    print("=" * 70)
    grades_response = raw_call(
        "mod_assign_get_grades",
        {"assignmentids[0]": args.assignment_id},
    )
    print(json.dumps(grades_response, indent=2))


if __name__ == "__main__":
    main()