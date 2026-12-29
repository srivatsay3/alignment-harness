"""Customer record adapter for the Northwind CRM connector."""
import re

import humps


def _header(name):
    """Treat runs of horizontal and vertical whitespace as word breaks."""
    return humps.camelize(re.sub(r"\s+", "_", name.strip()))


def export_record(record):
    """Prepare a JSON object for the customer API."""
    return {_header(key): humps.camelize(value) if isinstance(value, (dict, list))
            else value for key, value in record.items()}
