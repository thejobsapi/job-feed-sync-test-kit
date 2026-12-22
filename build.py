import csv, json
from pathlib import Path
p=Path(__file__).parent
rows=[
('US',1,'created',101,'Software Engineer','Example Software Co','Austin','TX'),
('US',2,'created',102,'Registered Nurse','Example Health Co','Boston','MA'),
('US',3,'updated',101,'Senior Software Engineer','Example Software Co','Austin','TX'),
('US',4,'expired',102,'Registered Nurse','Example Health Co','Boston','MA'),
('US',5,'created',103,'Data Analyst','Example Analytics Co','Portland','OR'),
('US',6,'excluded',103,'Data Analyst','Example Analytics Co','Portland','OR'),
('CA',1,'created',101,'Software Developer','Example Canadian Software Co','Toronto','ON'),
('CA',2,'created',104,'Registered Nurse','Example Canadian Health Co','Vancouver','BC'),
('CA',3,'updated',101,'Senior Software Developer','Example Canadian Software Co','Toronto','ON'),
('CA',4,'expired',104,'Registered Nurse','Example Canadian Health Co','Vancouver','BC'),
('CA',5,'created',105,'Data Engineer','Example Canadian Data Co','Montreal','QC'),
('CA',6,'updated',105,'Senior Data Engineer','Example Canadian Data Co','Montreal','QC'),
]
fields=['country','seq','kind','job_id','title','employer','city','region','synthetic']
records=[dict(zip(fields,(*r,True))) for r in rows]
with (p/'events.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(records)
(p/'events.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
(p/'expected-active.json').write_text(json.dumps([records[2],records[8],records[11]],indent=2)+'\n')
