"""Decide Hugging Face dataset access requests from self-reported form answers."""
import json
import os
import sys
import urllib.error
import urllib.request

BASE = 'https://huggingface.co/api/datasets/multispeak/hiring-accent-speech-human-voices/user-access-request'
AGREEMENT = 'I agree to use this dataset only for non-commercial academic research, not attempt to re-identify speakers, and not redistribute the audio'

def decision(fields):
    fields = fields or {}
    purpose = fields.get('Type of use')
    if purpose == 'Commercial':
        return 'rejected', {'rejectionReason': 'This dataset is available only for non-commercial academic research.'}
    if purpose == 'Academic research' and fields.get(AGREEMENT) in (True, 'true', 'on', 'yes') and all(isinstance(fields.get(k), str) and fields[k].strip() for k in ('Name', 'Affiliation', 'Intended use')):
        return 'accepted', {}
    return 'pending', {}

def request(path, token, body=None):
    req = urllib.request.Request(BASE + path, data=None if body is None else json.dumps(body).encode(), headers={'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read()
        return json.loads(data) if data else None

def main():
    token = os.environ['HF_TOKEN']
    pending = request('/pending', token)
    if not isinstance(pending, list):
        raise ValueError('Unexpected pending request response')
    counts = {'accepted': 0, 'rejected': 0, 'pending': 0}
    failures = 0
    for item in pending:
        identifier = item.get('requestId')
        if not identifier:
            failures += 1
            continue
        status, extra = decision(item.get('fields'))
        if status == 'pending':
            counts[status] += 1
            continue
        try:
            request('/handle', token, {'requestId': identifier, 'status': status, **extra})
            counts[status] += 1
        except (urllib.error.URLError, ValueError):
            failures += 1
    print('Processed:', counts, 'failures:', failures)
    if failures:
        sys.exit(1)

if __name__ == '__main__':
    main()
