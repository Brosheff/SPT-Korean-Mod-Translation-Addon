#!/usr/bin/env python3
"""R008 negative static tests: mutations stay in temporary directories."""
import copy
import json
import shutil
import tempfile
from pathlib import Path
import test_russian_sf_pack_r008 as audit


def reject(label, mutate, expected):
    with tempfile.TemporaryDirectory(prefix='russian-sf-r008-') as d:
        root=Path(d)
        ref=root/'R008'
        shutil.copytree(audit.REF,ref)
        profile=root/'profile.json'
        shutil.copyfile(audit.PROFILE,profile)
        mutate(profile,ref)
        try:
            audit.analyze(profile,ref)
        except AssertionError as error:
            assert expected in str(error),f'{label}: rejected for another reason: {error}'
            print('OK: R008 negative',label,'detected')
        else:
            raise AssertionError(f'{label}: a deliberate defect passed')


def change_profile(action):
    def mutate(p,r):
        j=json.loads(p.read_text('utf-8'));action(j)
        p.write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
    return mutate


def missing_row(j):j['channels']['locale'].pop()
def changed_old(j):j['channels']['locale'][0]['translation']='BROKEN HISTORY'
def wrong_source(j):j['channels']['locale'][-1]['source']='BROKEN ENGLISH'
def duplicate_row(j):j['channels']['locale'][-1]['key']=j['channels']['locale'][-2]['key']
def broken_new_ko(j):j['channels']['locale'][369]['translation']='BROKEN KOREAN'


def source_collision(p,ref):
    path=ref/'db/CustomItems/ORSIS_127x99.json'
    obj=json.loads(path.read_text('utf-8'))
    old_id='6ac3ca10ed92b51f69b6b97b'
    obj['6aa1c6a6a10e3944e7f07fd8']=obj.pop(old_id)
    path.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf-8')


def corrupt_sale(p,ref):
    path=ref/'db/CustomAssortSchemes/prapor_assort.json'
    obj=json.loads(path.read_text('utf-8'))
    target=next(i for i in obj['PRAPOR']['items'] if i.get('_tpl')=='6ad913af9ee4fbeeff282af6')
    target['_tpl']='0'*24
    path.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf-8')


if __name__=='__main__':
    reject('missing locale field',change_profile(missing_row),'381 total locale rows')
    reject('historical translation changed',change_profile(changed_old),'historical translation rows changed')
    reject('new item source changed',change_profile(wrong_source),'English source mismatch')
    reject('duplicate locale key',change_profile(duplicate_row),'duplicate locale key')
    reject('new item Korean name changed',change_profile(broken_new_ko),'Korean anchor drift')
    reject('old ORSIS/SVCh collision restored',source_collision,'duplicate installed item ID')
    reject('AKM sale undefined',corrupt_sale,'undefined top-level sale item')
