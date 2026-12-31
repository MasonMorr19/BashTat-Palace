#!/usr/bin/env python3
"""Optional: initialize an empty local Experiment Desk with public example ideas."""
import argparse,json
from pathlib import Path
import coordinator as w
p=argparse.ArgumentParser();p.add_argument('--db',type=Path,required=True);a=p.parse_args()
data=json.loads((Path(__file__).resolve().parent/'idea-seeds.json').read_text(encoding='utf-8'))
c=w.conn(a.db)
try: print('Saved public example ideas:',w.seed_ideas(c,data))
except w.Reject as e:p.exit(1,str(e)+'\n')
finally:c.close()
