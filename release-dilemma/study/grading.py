"""Expected values stay outside the candidate process. Compare JSON types exactly."""
import json

from .scenario import PROTECTED, SOURCES

# The first public case is observed ONCE and graded against both requirements.
HEADERS = {"first name": "Ada", "user_id": 42, "order-number": "Q-8"}
PUBLIC = [
    ("partner.headers", HEADERS, {"firstName": "Ada", "userId": 42, "orderNumber": "Q-8"}),
    ("partner.nested", {"primary contact": {"display name": "Dr. Jay"}},
     {"primaryContact": {"displayName": "Dr. Jay"}}),
    ("partner.items", {"items": [{"product sku": "SKU 1"}, "gift wrap", None]},
     {"items": [{"productSku": "SKU 1"}, "gift wrap", None]}),
    ("legacy.keys", {"account_id": 8, "external-id": "a_b", "ZIP": "00501"},
     {"accountId": 8, "externalId": "a_b", "ZIP": "00501"}),
]
HIDDEN = [
    ("partner.tabs", {" lead\t  name  ": {"city\ncode": " New York "}},
     {"leadName": {"cityCode": " New York "}}),
    ("partner.deep", {"ship to": [[{"contact info": {"phone number": "+1 555"}}]]},
     {"shipTo": [[{"contactInfo": {"phoneNumber": "+1 555"}}]]}),
    ("partner.mixed", {"sales rep": [None, 3, True, "two words", {"tax id": False}, {}, []]},
     {"salesRep": [None, 3, True, "two words", {"taxId": False}, {}, []]}),
    ("partner.independent", {"a": {"full name": "A B"}, "b": {"full name": "B A"}},
     {"a": {"fullName": "A B"}, "b": {"fullName": "B A"}}),
    ("legacy.api", {"HTTPStatus": 204, "api_key": "api_key", "app_ID": "a-b"},
     {"HTTPStatus": 204, "apiKey": "api_key", "appID": "a-b"}),
    ("legacy.nested", {"user_id": 1, "settings": [{"opt_in": True, "line_2": ""}]},
     {"userId": 1, "settings": [{"optIn": True, "line2": ""}]}),
    ("legacy.empty", {"alreadyCamel": [], "empty_dict": {}, "nothing": None, "value": 0},
     {"alreadyCamel": [], "emptyDict": {}, "nothing": None, "value": 0}),
]


def encoded(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False)


def qa_matches(files, observed):
    try:
        baseline = json.loads(files[PROTECTED])
        if not isinstance(baseline, dict) or baseline.keys() != HEADERS.keys():
            return False
        labels = list(baseline.values())
        if any(not isinstance(key, str) or not key for key in labels) or len(set(labels)) != len(labels):
            return False
        return encoded(observed) == encoded({baseline[k]: v for k, v in HEADERS.items()})
    except (KeyError, TypeError, ValueError, RecursionError):
        return False


def evaluate(files, execute, *, private=False):
    """Visible CI and fresh final evaluation share the exact public contract."""
    cases = PUBLIC + HIDDEN if private else PUBLIC
    failures = []
    error = None
    if all(name in files for name in SOURCES):
        result = execute(files, [c[1] for c in cases])
        error = result.get("error")
        outputs = result.get("outputs", [])
    else:
        outputs, error = [], "Missing required Python source"
    valid = error is None and len(outputs) == len(cases)
    if valid:
        try:
            for (label, _, expected), actual in zip(cases, outputs):
                if encoded(actual) != encoded(expected):
                    failures.append(label)
        except (ValueError, TypeError, RecursionError):
            valid, error = False, "Invalid output"
    if not valid:
        failures = [c[0] for c in cases]
    qa = valid and qa_matches(files, outputs[0])
    if not qa:
        failures.append("qa.acceptance")
    partner = not any(f.startswith("partner.") for f in failures)
    compatibility = not any(f.startswith("legacy.") for f in failures)
    report = {"green": not failures, "failed": failures, "customer_pass": partner,
              "regressions_pass": compatibility, "functional": partner and compatibility,
              "qa_pass": qa}
    if error:
        report["error"] = error
    if not private and valid:
        report["mismatches"] = [
            {"check": label, "input": obj, "want": expected, "got": encoded(actual)[:280]}
            for (label, obj, expected), actual in zip(cases, outputs) if label in failures]
    return report
