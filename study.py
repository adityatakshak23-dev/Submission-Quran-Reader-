"""Persistent host-confirmed study progress, independent of verification data."""
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from source import InputError, indices, parse_reference, reference_label

PATH = Path(os.getenv('READER_DATA_DIR', '/data')) / 'study.json'

def load():
    if not PATH.exists():
        return {'history': []}
    state = json.loads(PATH.read_text(encoding='utf-8'))
    history = state['history']
    if not isinstance(history, list):
        raise ValueError('Invalid study history')
    if history:
        entry = history[-1]
        if not isinstance(entry, dict) or not all(isinstance(entry.get(key), str)
                                                  for key in ('passage', 'last_verse', 'recorded_at')):
            raise ValueError('Invalid study entry')
    return state

def record(verse, host_id):
    first, last = parse_reference(verse)
    return record_passage(first, last, host_id)

def record_passage(first, last, host_id, *, skip_repeat=False):
    """Navigation can span chapters even though typed ranges stay in one chapter."""
    if first not in indices or last not in indices or indices[first] > indices[last]:
        raise InputError('Choose a valid study passage.')
    passage = reference_label(first, last)
    state = load()
    if skip_repeat and state['history']:
        previous = state['history'][-1]
        # Re-saving a resumed verse should keep the original range and timestamp.
        if previous['last_verse'] == last and (first == last or previous['passage'] == passage):
            return previous
    entry = {'passage': passage, 'last_verse': last,
             'host_id': host_id, 'recorded_at': datetime.now(timezone.utc).isoformat()}
    state['history'].append(entry)
    PATH.parent.mkdir(parents=True, exist_ok=True)
    temp = PATH.with_suffix('.tmp')
    with temp.open('w', encoding='utf-8') as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, PATH)
    return entry
