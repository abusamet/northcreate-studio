# SPDX-License-Identifier: MIT
"""Photo catalog, develop presets, basic metadata sniffing."""
from __future__ import annotations
import json, struct
from pathlib import Path

PRESETS={
 "vivid":{"saturation":1.35,"contrast":1.12,"brightness":4},
 "mono":{"grayscale":True,"contrast":1.15},
 "warm":{"sepia":True,"brightness":6},
 "soft":{"contrast":.9,"brightness":10,"saturation":.85},
 "golden_hour":{"sepia":True,"saturation":1.2,"brightness":8},
 "crisp":{"sharpen":True,"contrast":1.08},
}
def apply_preset(image,name):
    if name not in PRESETS: raise ValueError(f"unknown preset {name}")
    img=image
    for key,val in PRESETS[name].items():
        img=img.apply_filter(key) if val is True else img.apply_filter(key,val)
    return img

class Catalog:
    def __init__(self): self.photos=[]
    def add(self,path,tags=None,rating=0,title=""):
        entry={"path":str(path),"tags":tags or [],"rating":max(0,min(5,rating)),"title":title or Path(path).stem}
        self.photos.append(entry); return entry
    def search(self,query="",min_rating=0,tag=None):
        q=query.lower()
        return [p for p in self.photos if p["rating"]>=min_rating
                and (not tag or tag in p["tags"])
                and (not q or q in p["title"].lower() or any(q in t.lower() for t in p["tags"]))]
    def rate(self,path,rating):
        for p in self.photos:
            if p["path"]==str(path): p["rating"]=max(0,min(5,rating)); return p
        raise KeyError(path)
    def save(self,path): Path(path).write_text(json.dumps(self.photos,indent=2),encoding="utf-8"); return str(path)
    @classmethod
    def load(cls,path):
        c=cls(); c.photos=json.loads(Path(path).read_text(encoding="utf-8")); return c

def sniff_metadata(path):
    data=Path(path).read_bytes(); out={"file":Path(path).name,"bytes":len(data)}
    if data[:2]==b"\xff\xd8":
        out["format"]="JPEG"; i=2
        while i+4<len(data):
            if data[i]!=0xFF: break
            marker=data[i+1]; length=struct.unpack(">H",data[i+2:i+4])[0]
            if marker in (0xC0,0xC2):
                h,w=struct.unpack(">HH",data[i+5:i+9]); out.update(width=w,height=h); break
            if marker==0xE1 and data[i+4:i+10]==b"Exif\x00\x00": out["exif"]=True
            i+=2+length
    elif data[:8]==b"\x89PNG\r\n\x1a\n":
        out["format"]="PNG"; w,h=struct.unpack(">II",data[16:24]); out.update(width=w,height=h)
    elif data[:2] in (b"P6",b"P3",b"P5"):
        out["format"]="PPM/PGM"
    else: out["format"]="unknown"
    return out
