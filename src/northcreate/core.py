# SPDX-License-Identifier: MIT
"""Project file, undo history, i18n."""
from __future__ import annotations
import copy, json, time
from pathlib import Path

STRINGS = {
 "en": {"app":"NorthCreate Studio","photo":"Photo","vector":"Vector","video":"Video","motion":"Motion","audio":"Audio","pdf":"PDF","layout":"Layout","catalog":"Catalog","web":"Web Design","encoder":"Media Encoder","open":"Open","save":"Save","export":"Export","undo":"Undo","redo":"Redo"},
 "bn": {"app":"নর্থক্রিয়েট স্টুডিও","photo":"ছবি","vector":"ভেক্টর","video":"ভিডিও","motion":"মোশন","audio":"অডিও","pdf":"পিডিএফ","layout":"লেআউট","catalog":"ক্যাটালগ","web":"ওয়েব ডিজাইন","encoder":"মিডিয়া এনকোডার","open":"খুলুন","save":"সংরক্ষণ","export":"রপ্তানি","undo":"পূর্বাবস্থা","redo":"আবার করুন"},
}
def t(key, lang="en"): return STRINGS.get(lang, STRINGS["en"]).get(key, key)

MODULES = [
 {"id":"photo","name":"NorthPhoto","category":"Raster editing","compares":"Photoshop-class workflow"},
 {"id":"vector","name":"NorthVector","category":"Vector illustration","compares":"Illustrator-class workflow"},
 {"id":"video","name":"NorthCut","category":"Video editing","compares":"Premiere-class workflow"},
 {"id":"motion","name":"NorthMotion","category":"Motion graphics","compares":"After Effects / Animate-class workflow"},
 {"id":"audio","name":"NorthWave","category":"Audio editing","compares":"Audition-class workflow"},
 {"id":"pdf","name":"NorthPDF","category":"PDF tools","compares":"Acrobat-class workflow"},
 {"id":"layout","name":"NorthPress","category":"Page layout","compares":"InDesign-class workflow"},
 {"id":"catalog","name":"NorthCatalog","category":"Photo catalog & presets","compares":"Lightroom-class workflow"},
 {"id":"web","name":"NorthWeb","category":"Web / UI design","compares":"Dreamweaver / XD-class workflow"},
 {"id":"encoder","name":"NorthEncode","category":"Media encoding queue","compares":"Media Encoder-class workflow"},
]

class History:
    """Undo/redo stack of JSON-serialisable states."""
    def __init__(self, initial=None, limit=100):
        self.limit=limit; self._undo=[]; self._redo=[]; self.current=copy.deepcopy(initial)
    def push(self, state):
        if self.current is not None: self._undo.append(copy.deepcopy(self.current))
        self._undo=self._undo[-self.limit:]; self.current=copy.deepcopy(state); self._redo.clear()
        return self.current
    def undo(self):
        if not self._undo: return self.current
        self._redo.append(copy.deepcopy(self.current)); self.current=self._undo.pop(); return copy.deepcopy(self.current)
    def redo(self):
        if not self._redo: return self.current
        self._undo.append(copy.deepcopy(self.current)); self.current=self._redo.pop(); return copy.deepcopy(self.current)
    @property
    def can_undo(self): return bool(self._undo)
    @property
    def can_redo(self): return bool(self._redo)

class Project:
    FORMAT="northcreate-project"; VERSION=1
    def __init__(self, name="Untitled", module="photo", data=None, lang="en"):
        self.name=name; self.module=module; self.data=data or {}; self.lang=lang
        self.created=time.time(); self.modified=self.created; self.history=History(self.data)
    def set_data(self, data):
        self.data=copy.deepcopy(data); self.history.push(self.data); self.modified=time.time()
    def undo(self): self.data=self.history.undo(); return self.data
    def redo(self): self.data=self.history.redo(); return self.data
    def to_dict(self):
        return {"format":self.FORMAT,"version":self.VERSION,"name":self.name,"module":self.module,
                "lang":self.lang,"created":self.created,"modified":self.modified,"data":self.data}
    def save(self, path):
        p=Path(path); p.write_text(json.dumps(self.to_dict(),ensure_ascii=False,indent=2),encoding="utf-8"); return str(p)
    @classmethod
    def load(cls, path):
        d=json.loads(Path(path).read_text(encoding="utf-8"))
        if d.get("format")!=cls.FORMAT: raise ValueError("not a NorthCreate project file")
        pr=cls(d.get("name","Untitled"),d.get("module","photo"),d.get("data",{}),d.get("lang","en"))
        pr.created=d.get("created",pr.created); pr.modified=d.get("modified",pr.modified); return pr
