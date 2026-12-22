"""Offline teaching example, not a production API client. Python standard library only."""
import json, sqlite3
from pathlib import Path

def apply_batch(db, rows, fail_after=None):
    # One transaction commits both jobs and checkpoints, or neither.
    with db:
        for i, row in enumerate(rows):
            country,seq=row['country'],row['seq']
            saved=db.execute('SELECT seq FROM checkpoints WHERE country=?',(country,)).fetchone()
            if saved and seq<=saved[0]:
                continue
            if row['kind'] in ('expired','excluded'):
                db.execute('DELETE FROM jobs WHERE country=? AND id=?',(country,row['job_id']))
            elif row['kind'] in ('created','updated'):
                db.execute('INSERT INTO jobs VALUES (?,?,?) ON CONFLICT(country,id) DO UPDATE SET payload=excluded.payload',
                    (country,row['job_id'],json.dumps(row,sort_keys=True)))
            else:
                raise ValueError('Unknown event kind')
            db.execute('INSERT INTO checkpoints VALUES (?,?) ON CONFLICT(country) DO UPDATE SET seq=excluded.seq',(country,seq))
            if fail_after is not None and i+1==fail_after:
                raise RuntimeError('Simulated crash')

def demo():
    rows=[json.loads(x) for x in Path(__file__).with_name('events.jsonl').read_text().splitlines()]
    db=sqlite3.connect(':memory:')
    db.executescript('CREATE TABLE jobs(country TEXT,id INTEGER,payload TEXT,PRIMARY KEY(country,id)); CREATE TABLE checkpoints(country TEXT PRIMARY KEY,seq INTEGER);')
    try:
        apply_batch(db,rows[:3],fail_after=2)
    except RuntimeError:
        pass
    assert db.execute('SELECT count(*) FROM jobs').fetchone()[0]==0
    assert db.execute('SELECT count(*) FROM checkpoints').fetchone()[0]==0
    for start in range(0,len(rows),2): apply_batch(db,rows[start:start+2])
    before=db.execute('SELECT * FROM jobs ORDER BY country,id').fetchall()
    apply_batch(db,rows)  # Exact replay should not duplicate or resurrect jobs.
    assert before==db.execute('SELECT * FROM jobs ORDER BY country,id').fetchall()
    expected=json.loads(Path(__file__).with_name('expected-active.json').read_text())
    actual=[json.loads(x[2]) for x in before]
    assert sorted(actual,key=lambda x:(x['country'],x['job_id']))==sorted(expected,key=lambda x:(x['country'],x['job_id']))
    assert db.execute('SELECT country,seq FROM checkpoints ORDER BY country').fetchall()==[('CA',6),('US',6)]
    print('PASS: crash rollback, replay, updates, expiry, exclusion, separate country checkpoints and shared job IDs. 3 active synthetic records remain.')
    return actual

if __name__=='__main__': demo()
