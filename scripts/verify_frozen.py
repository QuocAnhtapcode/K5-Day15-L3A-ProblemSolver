"""Read-only verification of framework, locked standard and historical evidence."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def verify(portable=False):
    name='artifact-lock-lf.json' if portable else 'artifact-lock.json'
    manifest=json.loads((ROOT/'docs/tech'/name).read_text(encoding='utf-8'))
    failed=[]
    for name,expected in manifest.items():
        if name=='spec.md#7':
            spec=(ROOT/'spec.md').read_text(encoding='utf-8-sig')
            data=spec.split('## §7.')[1].split('## §8.')[0].encode()
        else:data=(ROOT/name).read_bytes()
        if portable:data=data.replace(b'\r\n',b'\n')
        if hashlib.sha256(data).hexdigest()!=expected:failed.append(name)
    print('Frozen artifacts:',len(manifest),'changed:',len(failed),'mode:','LF' if portable else 'bytes')
    for name in failed:print(name)
    return 1 if failed else 0
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--portable',action='store_true')
    sys.exit(verify(parser.parse_args().portable))
