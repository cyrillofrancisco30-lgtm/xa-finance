# V15 - AUDITORIA INTEGRADA
# Roda V13 + V14 e gera AUDIT_V15.json
import hashlib, json, pathlib
def file_hash(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def audit_files():
    out={}
    for f in sorted(pathlib.Path('.').glob('*.py')):
        out[str(f)]=file_hash(f)
    return out
if __name__=='__main__':
    print(audit_files())
import subprocess, datetime
def run_tests():
    r1=subprocess.run(['python3','test_v14.py'],capture_output=True,text=True)
    return {'test_v14_out':r1.stdout.strip(),'test_v14_ok':r1.returncode==0}
def gerar_audit():
    a={'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':audit_files(),'tests':run_tests()}
    a['status']='AUDIT PASSED' if a['tests']['test_v14_ok'] else 'AUDIT FAILED'
    pathlib.Path('AUDIT_V15.json').write_text(json.dumps(a,indent=2))
    return a['status']
if __name__=='__main__':
    print(gerar_audit())
