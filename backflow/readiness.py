"""Pure readiness rules for recorded evidence, not issuer verification.

Dates are inclusive: a credential/calibration valid through the service date
passes on that date and fails the day after. A reviewer must confirm the current
version of the office checklist for the selected appointment and equipment.
"""
from datetime import date


def _same(left, right):
    return (isinstance(left, str) and isinstance(right, str)
            and bool(left.strip())
            and ' '.join(left.casefold().split()) == ' '.join(right.casefold().split()))


def _date(value):
    if not isinstance(value, str):
        return None
    try:
        result = date.fromisoformat(value)
        return result if result.isoformat() == value else None
    except ValueError:
        return None


def evaluate(job, evidence, checklist, service_date=None):
    """Return named blockers using only the supplied, recorded facts."""
    evidence = evidence if isinstance(evidence, dict) else {}
    reasons = []
    planned = _date(job.get('scheduled_date'))
    when = _date(service_date) if service_date is not None else planned
    if planned is None or when is None:
        reasons.append('Record a valid planned/service date.')
    if not job.get('technician'):
        reasons.append('Assign a tester.')
    if not job.get('gauge_id'):
        reasons.append('Select a gauge identifier.')

    def document(kind, identity_key, expected, label):
        record = evidence.get(kind)
        record = record if isinstance(record, dict) else {}
        if not _same(record.get(identity_key), expected):
            reasons.append(f'{label} must belong to the selected {"tester" if kind == "credential" else "gauge"}.')
        if not isinstance(record.get('reference'), str) or not record['reference'].strip():
            reasons.append(f'Record the {label.lower()} source/reference.')
        start, end = _date(record.get('valid_from')), _date(record.get('valid_to'))
        if start is None or end is None:
            reasons.append(f'Record valid start and expiry dates for the {label.lower()}.')
        elif start > end:
            reasons.append(f'{label} validity dates are reversed.')
        elif when is not None and not start <= when <= end:
            reasons.append(f'{label} is not valid on {when.isoformat()}.')

    document('credential', 'technician', job.get('technician'), 'Tester credential')
    document('calibration', 'gauge_id', job.get('gauge_id'), 'Gauge calibration')

    if checklist is None:
        reasons.append('Create an office checklist for this utility.')
    else:
        if (type(evidence.get('checklist_version')) is not int
                or evidence['checklist_version'] != checklist['version']):
            reasons.append(f'Review the current office checklist, version {checklist["version"]}.')
        required = {item['id']: item['label'] for item in checklist['items']}
        checked = evidence.get('checked_items', [])
        checked = set(checked) if isinstance(checked, list) and all(isinstance(x, str) for x in checked) else set()
        missing = [label for identifier, label in required.items() if identifier not in checked]
        if missing:
            reasons.append('Complete checklist items: ' + '; '.join(missing) + '.')
        if checked - required.keys():
            reasons.append('The checked items do not match the current checklist.')

    context = evidence.get('appointment', {})
    context = context if isinstance(context, dict) else {}
    if (context.get('scheduled_date') != job.get('scheduled_date')
            or not _same(context.get('technician'), job.get('technician'))
            or not _same(context.get('gauge_id'), job.get('gauge_id'))):
        reasons.append('Review readiness for the current appointment, tester and gauge.')
    if evidence.get('reviewed') is not True:
        reasons.append('Confirm comparison with the credential, calibration and checklist sources.')
    return {'ready': not reasons, 'reasons': reasons,
            'service_date': when.isoformat() if when else None,
            'checklist_version': checklist['version'] if checklist else None}
