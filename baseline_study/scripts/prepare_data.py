"""Copy the provided train/validation/test split to an editable working directory."""
import argparse,shutil,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',default='data/processed');p.add_argument('--data-root',default='data');a=p.parse_args()
 dest=Path(a.data_root)/'processed';dest.mkdir(parents=True,exist_ok=True)
 for split in ('train','validation','test'):
  source=Path(a.source)/(split+'.jsonl');out=dest/source.name
  if source.resolve()!=out.resolve():shutil.copyfile(source,out)
  rr=[json.loads(l) for l in out.read_text().splitlines() if l.strip()];print(split,len(rr))
if __name__=='__main__':main()
