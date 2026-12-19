import unittest
from access_requests import AGREEMENT, decision

class Decisions(unittest.TestCase):
    def test_academic_with_complete_attestation(self):
        fields = {'Name': 'A', 'Affiliation': 'University', 'Intended use': 'Research', 'Type of use': 'Academic research', AGREEMENT: True}
        self.assertEqual(decision(fields)[0], 'accepted')
        fields[AGREEMENT] = False
        self.assertEqual(decision(fields)[0], 'pending')
    def test_commercial_is_rejected(self):
        self.assertEqual(decision({'Type of use': 'Commercial'})[0], 'rejected')
    def test_legacy_or_other_stays_pending(self):
        for fields in ({'Name': 'A'}, {'Type of use': 'Other'}, None):
            self.assertEqual(decision(fields)[0], 'pending')

if __name__ == '__main__':
    unittest.main()
