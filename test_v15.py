from audit_v15 import gerar_audit, audit_files
import json, pathlib
gerar_audit()
a1=json.loads(pathlib.Path('AUDIT_V15.json').read_text())
gerar_audit()
a2=json.loads(pathlib.Path('AUDIT_V15.json').read_text())
print('T1 files hash igual?',a1['files']==a2['files'])
print('T2 status 1',a1['status'])
print('T3 status 2',a2['status'])
print('T4 testes ok?',a1['tests']['test_v14_ok'] and a2['tests']['test_v14_ok'])
print('T5 REPRODUCIBLE' if a1['files']==a2['files'] else 'T5 NOT REPRODUCIBLE')
