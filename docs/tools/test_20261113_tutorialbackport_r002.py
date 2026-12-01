"""Tutorial Backport R002 source/translation checks; no claims of in-game success."""
import argparse
import json
from pathlib import Path
import re
import zipfile
import hashlib

ROOT=Path(__file__).resolve().parents[2]
PREFIX='Tutorial-Backport-1.1.0/'
KEYS={'TapesText/sound_info_recorder_tape_startmission_day35', 'TapesText/sound_info_recorder_tape_startmission_forbears','TapesText/sound_info_recorder_tape_startmission_forusec'}


def check(original, baseline):
    with zipfile.ZipFile(original) as z:
        def get(path): return json.loads(z.read(PREFIX+path))
        en=get('Server/db/locales/en.json');kr=get('Server/db/locales/kr.json')
        tapes=get('Client/data/tapes.json')
        video=get('Server/db/templates/subtitleTracks.json')
        dto=z.read(PREFIX+'Client/Tapes/TapeInfo.cs').decode()
        tape_code=z.read(PREFIX+'Client/Tapes/TapeRecorder.cs').decode()
        note_code=z.read(PREFIX+'Client/Notes/NoteWindow.cs').decode()
        intro_code=z.read(PREFIX+'Client/Intro/IntroPlayer.cs').decode()
    with zipfile.ZipFile(baseline) as z:
        names=[n for n in z.namelist() if n.endswith('translations/Tutorial Backport.json')]
        assert len(names)==1,names
        old=json.loads(z.read(names[0]))['channels']['locale']
    current=json.loads((ROOT/'translations/Tutorial Backport.json').read_text(encoding='utf8'))
    new=current['channels']['locale']; assert len(old)==122 and len(new)==125
    by_key={r['key']:r for r in new}
    assert len(by_key)==len(new)
    assert new[:122]==old, 'R001 translations/order changed'
    assert set(by_key)-{r['key'] for r in old}==KEYS
    assert current['mod_version']=='1.1.0' and current['mod_id']=='com.sage.tutorialbackport'
    tape_keys={t['transcript'] for t in tapes['tapes']}; assert tape_keys==KEYS
    for key in KEYS:
        row=by_key[key]
        assert row['source']==en[key]==kr[key],('source mismatch',key)
        assert row['translation']!=row['source'] and row['translation']
        assert row['match_mode']=='exact' and row['display_type']=='default'
        assert row['source'].count('\n')==row['translation'].count('\n'),key
        assert row['source'].count('\n\n')==row['translation'].count('\n\n'),key
        assert sorted(re.findall(r'<[^>]+>',row['source']))==sorted(re.findall(r'<[^>]+>',row['translation'])),key
        assert row['source'].count('<color=')==row['translation'].count('<color='),key
    assert 'Transcript' not in dto and 'transcript' not in dto, 'Investigate updated transcript consumption'
    assert 'FirstOrDefault(s => t >= s.Start && t < s.End)' in tape_code
    assert 'key.Localized()' in note_code
    assert 'LoadSubtitles' in intro_code and 'UpdateSubtitles' in intro_code
    native_sub_ids=set()
    for tape in tapes['tapes']:
        for x in tape['subtitles']: native_sub_ids.add(x['id'])
    for track in video:
        for x in track['subtitles']: native_sub_ids.add(x['id'])
    notes=[k for k in en if '_Note_Page' in k]
    assert len(native_sub_ids)==66 and len(notes)==4
    assert all(en[k]!=kr[k] for k in native_sub_ids|set(notes))
    assert all(k not in by_key for k in native_sub_ids|set(notes))
    print('R001 rows preserved:',len(old))
    print('R002 transcripts exact source/markup/linebreak verified:',len(KEYS))
    print('Existing native KR subtitles/documents preserved:',len(native_sub_ids),len(notes))
    print('Transcript DTO lacks consumer; runtime display not asserted.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--original',type=Path,required=True)
    p.add_argument('--baseline-zip',type=Path,required=True)
    a=p.parse_args();check(a.original,a.baseline_zip)
