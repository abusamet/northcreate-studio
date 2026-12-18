# SPDX-License-Identifier: MIT
"""Motion graphics: keyframes, easing, HTML/CSS animation export."""
from __future__ import annotations
import html

EASINGS={
 "linear":lambda t:t,
 "ease_in":lambda t:t*t,
 "ease_out":lambda t:1-(1-t)**2,
 "ease_in_out":lambda t:2*t*t if t<.5 else 1-((-2*t+2)**2)/2,
 "bounce":lambda t:1-abs(1-2*t)**2 if False else (lambda u: u)(min(1,abs(t*2-1)*0+ (1-(1-t)**3))),
}
class Keyframe:
    def __init__(self,time,value,easing="linear"): self.time=time; self.value=value; self.easing=easing
class Track:
    def __init__(self,property_name): self.property=property_name; self.keyframes=[]
    def key(self,time,value,easing="linear"):
        self.keyframes.append(Keyframe(time,value,easing)); self.keyframes.sort(key=lambda k:k.time); return self
    def value_at(self,time):
        ks=self.keyframes
        if not ks: raise ValueError("empty track")
        if time<=ks[0].time: return ks[0].value
        if time>=ks[-1].time: return ks[-1].value
        for a,b in zip(ks,ks[1:]):
            if a.time<=time<=b.time:
                f=(time-a.time)/(b.time-a.time); e=EASINGS.get(b.easing,EASINGS["linear"])(f)
                if isinstance(a.value,(int,float)) and isinstance(b.value,(int,float)):
                    return a.value+(b.value-a.value)*e
                return a.value if f<.5 else b.value
    def css_keyframes(self,name,duration):
        frames=[]
        for k in self.keyframes:
            pct=round(k.time/duration*100,1) if duration else 0
            val=f"{k.value}px" if self.property in ("left","top","width","height","font-size") and isinstance(k.value,(int,float)) else k.value
            frames.append(f"  {pct}% {{ {self.property}: {val}; }}")
        return f"@keyframes {name} {{\n"+"\n".join(frames)+"\n}"

class Composition:
    def __init__(self,name="Composition",duration=5.0,width=1280,height=720,background="#0A1F44"):
        self.name=name; self.duration=duration; self.width=width; self.height=height; self.background=background
        self.layers=[]  # {name,text,tracks:{prop:Track}}
    def add_layer(self,name,text=""):
        layer={"name":name,"text":text,"tracks":{}}; self.layers.append(layer); return layer
    def animate(self,layer_name,property_name,keys):
        layer=next(l for l in self.layers if l["name"]==layer_name)
        tr=Track(property_name)
        for t,v,*e in keys: tr.key(t,v,e[0] if e else "linear")
        layer["tracks"][property_name]=tr; return tr
    def frame_at(self,time):
        return {l["name"]:{p:tr.value_at(time) for p,tr in l["tracks"].items()} for l in self.layers}
    def export_html(self):
        css=[]; divs=[]
        for i,l in enumerate(self.layers):
            anims=[]
            for prop,tr in l["tracks"].items():
                kname=f"anim{i}-{prop}"; css.append(tr.css_keyframes(kname,self.duration))
                anims.append(f"{kname} {self.duration}s linear infinite")
            divs.append(f'<div class="layer" style="animation:{",".join(anims)}">{html.escape(l["text"])}</div>')
        return (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(self.name)}</title>"
                f"<style>body{{margin:0;background:{self.background};font-family:sans-serif}}"
                f".stage{{position:relative;width:{self.width}px;height:{self.height}px;overflow:hidden}}"
                f".layer{{position:absolute;color:#fff;font-size:48px;font-weight:700}}"
                +"\n".join(css)+f"</style></head><body><div class='stage'>{''.join(divs)}</div></body></html>")

def title_animation(text="NorthCreate",duration=4.0):
    c=Composition("Title",duration); c.add_layer("title",text)
    c.animate("title","opacity",[(0,0),(1,1,"ease_out"),(duration-1,1),(duration,0)])
    c.animate("title","left",[(0,-400),(1,120,"ease_out")])
    c.animate("title","top",[(0,300),(duration,300)])
    return c
