# SPDX-License-Identifier: MIT
"""Video timeline model, captions, ffmpeg export (no rendering in stdlib)."""
from __future__ import annotations
import re, shlex

class Clip:
    def __init__(self,source,start=0.0,duration=5.0,track="V1",name=None,volume=1.0):
        if duration<=0: raise ValueError("duration must be positive")
        self.source=source; self.start=start; self.duration=duration; self.track=track
        self.name=name or source; self.volume=volume
    @property
    def end(self): return self.start+self.duration
    def trim(self,head=0.0,tail=0.0):
        if head+tail>=self.duration: raise ValueError("trim removes whole clip")
        return Clip(self.source,self.start+head,self.duration-head-tail,self.track,self.name,self.volume)
    def split(self,at):
        if not (0<at<self.duration): raise ValueError("split point inside clip only")
        return (Clip(self.source,self.start,at,self.track,self.name+" A",self.volume),
                Clip(self.source,self.start+at,self.duration-at,self.track,self.name+" B",self.volume))
    def to_dict(self): return vars(self).copy()

class Timeline:
    def __init__(self,fps=30,width=1920,height=1080):
        self.fps=fps; self.width=width; self.height=height; self.clips=[]; self.captions=[]
    def add(self,clip): self.clips.append(clip); return clip
    def append(self,source,duration,track="V1",**kw):
        start=max([c.end for c in self.clips if c.track==track],default=0.0)
        return self.add(Clip(source,start,duration,track,**kw))
    @property
    def duration(self): return max([c.end for c in self.clips],default=0.0)
    def tracks(self): return sorted({c.track for c in self.clips})
    def overlaps(self):
        out=[]
        for tr in self.tracks():
            cs=sorted([c for c in self.clips if c.track==tr],key=lambda c:c.start)
            for a,b in zip(cs,cs[1:]):
                if b.start<a.end: out.append((a.name,b.name,tr))
        return out
    def to_dict(self): return {"fps":self.fps,"width":self.width,"height":self.height,
                                "clips":[c.to_dict() for c in self.clips],"captions":self.captions}
    def ffmpeg_command(self,output="output.mp4"):
        vids=sorted([c for c in self.clips if c.track.startswith("V")],key=lambda c:c.start)
        if not vids: raise ValueError("no video clips")
        inputs=" ".join(f"-i {shlex.quote(c.source)}" for c in vids)
        parts="".join(f"[{i}:v]trim=duration={c.duration},setpts=PTS-STARTPTS[v{i}];" for i,c in enumerate(vids))
        concat="".join(f"[v{i}]" for i in range(len(vids)))+f"concat=n={len(vids)}:v=1:a=0[outv]"
        return (f"ffmpeg {inputs} -filter_complex \"{parts}{concat}\" -map \"[outv]\" "
                f"-r {self.fps} -s {self.width}x{self.height} {shlex.quote(output)}")

def _ts(seconds):
    ms=int(round(seconds*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
def _parse_ts(text):
    h,m,rest=text.split(":"); s,ms=rest.split(",")
    return int(h)*3600+int(m)*60+int(s)+int(ms)/1000

def captions_to_srt(captions):
    out=[]
    for i,c in enumerate(captions,1):
        out.append(f"{i}\n{_ts(c['start'])} --> {_ts(c['end'])}\n{c['text']}\n")
    return "\n".join(out)
def parse_srt(text):
    caps=[]
    for block in re.split(r"\n\s*\n",text.strip()):
        lines=[l for l in block.splitlines() if l.strip()]
        if len(lines)<2: continue
        m=re.search(r"([\d:,]+)\s*-->\s*([\d:,]+)",block)
        if not m: continue
        caps.append({"start":_parse_ts(m.group(1)),"end":_parse_ts(m.group(2)),
                     "text":" ".join(lines[2:] if lines[0].isdigit() else lines[1:])})
    return caps
def shift_captions(captions,delta):
    return [{**c,"start":max(0,c["start"]+delta),"end":max(0,c["end"]+delta)} for c in captions]
