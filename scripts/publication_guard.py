"""Reject time regression before committing; Git non-fast-forward protects races."""
import datetime as dt
import json
import sys

def check(previous, candidate):
    def stamp(value):
        parsed=dt.datetime.fromisoformat(value['published_at'].replace('Z','+00:00'))
        if parsed.tzinfo is None:
            raise ValueError('Publication requires timezone')
        return parsed
    if stamp(candidate)<=stamp(previous) and candidate!=previous:
        raise ValueError('Older or conflicting publication rejected')

if __name__=='__main__':
    check(json.load(open(sys.argv[1])),json.load(open(sys.argv[2])))
