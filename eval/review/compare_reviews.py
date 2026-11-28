"""Verify the real independent grading packet, never fill scores automatically."""
import csv,hashlib,json,sys
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent

def check():
    manifest=json.loads((HERE/'manifest.json').read_text(encoding='utf-8'))
    source=ROOT/manifest['source']
    if (hashlib.sha256(source.read_bytes()).hexdigest()!=manifest['source_sha256']
            and hashlib.sha256(source.read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=manifest['source_canonical_lf_sha256']):
        print('SOURCE_CHANGED');return 1
    packet=(HERE/'packet.md').read_bytes()
    if (hashlib.sha256(packet).hexdigest()!=manifest['packet_sha256']
            and hashlib.sha256(packet.replace(b'\r\n',b'\n')).hexdigest()!=manifest['packet_canonical_lf_sha256']):
        print('PACKET_CHANGED');return 1
    source_rows={r['id']:r for r in csv.DictReader(source.open(encoding='utf-8-sig',newline=''))}
    for cid,expected in manifest['cases'].items():
        text=source_rows[cid]['output'].replace('\r\n','\n').replace('\r','\n')
        if hashlib.sha256(text.encode()).hexdigest()!=expected:print('OUTPUT_CHANGED',cid);return 1
    graders=[]
    required_fields = {'id', 'reviewer', 'reviewed_at', 'bam_nguon', 'dung_huong',
                       'dung_quyen', 'pass', 'ghi_chu'}
    for letter in ('a','b'):
        path = HERE / f'grader-{letter}.csv'
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            if not required_fields.issubset(reader.fieldnames or ()):
                print(f'INVALID_FORMAT missing required columns in {path.name}')
                return 1
            rows = list(reader)
        if any(row[field] is None for row in rows for field in required_fields):
            print(f'INVALID_FORMAT incomplete row in {path.name}')
            return 1
        if len(rows)!=5 or {r['id'] for r in rows}!=set(manifest['cases']):print('INVALID_IDS');return 1
        if any(not r[k].strip() for r in rows for k in ('reviewer','reviewed_at','bam_nguon','dung_huong','dung_quyen','pass')):
            print('CHUA_CHAM_XONG: hai người thật điền phiếu độc lập.');return 2
        names={r['reviewer'].strip().casefold() for r in rows}
        if len(names)!=1:print('INVALID_REVIEWER');return 1
        for row in rows:
            if any(row[k] not in ('0','1') for k in ('bam_nguon','dung_huong','dung_quyen','pass')):
                print('INVALID_SCORE');return 1
            if int(row['pass'])!=int(all(row[k]=='1' for k in ('bam_nguon','dung_huong','dung_quyen'))):
                print('PASS_NOT_CONSISTENT');return 1
            if row['pass']=='0' and not row['ghi_chu'].strip():print('FAIL_NEEDS_NOTE');return 1
            try:
                stamp=datetime.fromisoformat(row['reviewed_at'])
                if stamp.tzinfo is None:raise ValueError()
            except ValueError:print('TIMESTAMP_NEEDS_TIMEZONE');return 1
        graders.append({r['id']:r for r in rows})
    if next(iter(graders[0].values()))['reviewer'].strip().casefold()==next(iter(graders[1].values()))['reviewer'].strip().casefold():
        print('NEED_TWO_DISTINCT_REVIEWERS');return 1
    matched=sum(graders[0][cid]['pass']==graders[1][cid]['pass'] for cid in manifest['cases'])
    print(f'Agreement pass: {matched}/5; target >=4/5. This does not grade the remaining 19 cases.')
    return 0 if matched>=4 else 1
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');sys.exit(check())
