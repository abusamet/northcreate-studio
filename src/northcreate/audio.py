# SPDX-License-Identifier: MIT
"""Audio engine for WAV via stdlib wave+array."""
from __future__ import annotations
import math, struct, wave
from array import array
from pathlib import Path

class Audio:
    def __init__(self,samples,rate=44100,channels=1):
        self.samples=array('h',samples); self.rate=rate; self.channels=channels
    @property
    def duration(self): return len(self.samples)/self.channels/self.rate
    @classmethod
    def load_wav(cls,path):
        with wave.open(str(path),'rb') as w:
            frames=w.readframes(w.getnframes()); rate=w.getframerate(); ch=w.getnchannels(); width=w.getsampwidth()
        if width!=2: raise ValueError("16-bit WAV only in stdlib engine")
        s=array('h'); s.frombytes(frames); return cls(s,rate,ch)
    def save_wav(self,path):
        with wave.open(str(path),'wb') as w:
            w.setnchannels(self.channels); w.setsampwidth(2); w.setframerate(self.rate)
            w.writeframes(self.samples.tobytes())
        return str(path)
    @classmethod
    def tone(cls,freq=440,duration=1.0,rate=44100,volume=.5):
        n=int(rate*duration)
        return cls([int(32767*volume*math.sin(2*math.pi*freq*i/rate)) for i in range(n)],rate,1)
    def _clamp(self,vals): return Audio([max(-32768,min(32767,int(v))) for v in vals],self.rate,self.channels)
    def trim(self,start,end):
        a=int(start*self.rate)*self.channels; b=int(end*self.rate)*self.channels
        if a<0 or b>len(self.samples) or a>=b: raise ValueError("trim range invalid")
        return Audio(self.samples[a:b],self.rate,self.channels)
    def gain(self,db):
        f=10**(db/20); return self._clamp([s*f for s in self.samples])
    def normalize(self,target=.95):
        peak=max((abs(s) for s in self.samples),default=0)
        if peak==0: return Audio(self.samples,self.rate,self.channels)
        f=32767*target/peak; return self._clamp([s*f for s in self.samples])
    def fade(self,fade_in=0.0,fade_out=0.0):
        out=list(self.samples); n=len(out)
        fi=int(fade_in*self.rate)*self.channels; fo=int(fade_out*self.rate)*self.channels
        for i in range(min(fi,n)): out[i]=int(out[i]*i/max(1,fi))
        for i in range(min(fo,n)): out[n-1-i]=int(out[n-1-i]*i/max(1,fo))
        return Audio(out,self.rate,self.channels)
    def reverse(self):
        if self.channels==1: return Audio(self.samples[::-1],self.rate,1)
        frames=[self.samples[i:i+self.channels] for i in range(0,len(self.samples),self.channels)]
        out=array('h')
        for f in reversed(frames): out.extend(f)
        return Audio(out,self.rate,self.channels)
    def mix(self,other):
        n=max(len(self.samples),len(other.samples))
        return self._clamp([(self.samples[i] if i<len(self.samples) else 0)+(other.samples[i] if i<len(other.samples) else 0) for i in range(n)])
    def stats(self):
        peak=max((abs(s) for s in self.samples),default=0)
        rms=math.sqrt(sum(s*s for s in self.samples)/max(1,len(self.samples)))
        return {"duration_s":round(self.duration,3),"rate":self.rate,"channels":self.channels,
                "peak":peak,"peak_db":round(20*math.log10(peak/32767),2) if peak else None,
                "rms":round(rms,1),"clipped":sum(1 for s in self.samples if abs(s)>=32767)}
    def waveform_svg(self,width=800,height=160,buckets=120):
        n=len(self.samples); step=max(1,n//buckets); bars=[]
        for i in range(buckets):
            chunk=self.samples[i*step:(i+1)*step]
            peak=max((abs(s) for s in chunk),default=0)/32767
            h=max(1,peak*height); x=i*width/buckets
            bars.append(f'<rect x="{x:.1f}" y="{(height-h)/2:.1f}" width="{max(1,width/buckets-1):.1f}" height="{h:.1f}" fill="#C9A227"/>')
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"><rect width="100%" height="100%" fill="#0A1F44"/>{"".join(bars)}</svg>'
