# SPDX-License-Identifier: MIT
"""Raster photo engine on PPM/PGM (stdlib, zero-install). Pixels: list of (r,g,b)."""
from __future__ import annotations
from pathlib import Path

class Image:
    def __init__(self, width, height, pixels=None):
        self.width=width; self.height=height
        self.pixels=pixels if pixels is not None else [(255,255,255)]*(width*height)
        if len(self.pixels)!=width*height: raise ValueError("pixel count mismatch")
    def get(self,x,y): return self.pixels[y*self.width+x]
    def set(self,x,y,c): self.pixels[y*self.width+x]=tuple(max(0,min(255,int(v))) for v in c)
    def copy(self): return Image(self.width,self.height,list(self.pixels))
    def map(self, fn): return Image(self.width,self.height,[fn(p) for p in self.pixels])
    # IO
    def save_ppm(self,path):
        data=bytearray(f"P6\n{self.width} {self.height}\n255\n","ascii")
        for r,g,b in self.pixels: data+=bytes((r,g,b))
        Path(path).write_bytes(bytes(data)); return str(path)
    @classmethod
    def load_ppm(cls,path):
        raw=Path(path).read_bytes(); parts=[]; i=0
        while len(parts)<4:
            while i<len(raw) and raw[i:i+1].isspace(): i+=1
            if raw[i:i+1]==b'#':
                while i<len(raw) and raw[i:i+1] not in b'\n\r': i+=1
                continue
            j=i
            while j<len(raw) and not raw[j:j+1].isspace(): j+=1
            parts.append(raw[i:j]); i=j
        magic,w,h,maxv=parts[0],int(parts[1]),int(parts[2]),int(parts[3]); i+=1
        if magic==b'P6':
            body=raw[i:i+w*h*3]; px=[(body[k],body[k+1],body[k+2]) for k in range(0,w*h*3,3)]
        elif magic==b'P3':
            nums=list(map(int,raw[i:].split()[:w*h*3])); px=[(nums[k],nums[k+1],nums[k+2]) for k in range(0,len(nums),3)]
        elif magic==b'P5':
            body=raw[i:i+w*h]; px=[(v,v,v) for v in body]
        else: raise ValueError(f"unsupported format {magic!r} (PPM/PGM only in stdlib engine)")
        if maxv!=255: px=[tuple(round(v*255/maxv) for v in p) for p in px]
        return cls(w,h,px)
    # filters
    def grayscale(self): return self.map(lambda p:(lambda v:(v,v,v))(round(.299*p[0]+.587*p[1]+.114*p[2])))
    def invert(self): return self.map(lambda p:(255-p[0],255-p[1],255-p[2]))
    def sepia(self): return self.map(lambda p:(min(255,round(.393*p[0]+.769*p[1]+.189*p[2])),min(255,round(.349*p[0]+.686*p[1]+.168*p[2])),min(255,round(.272*p[0]+.534*p[1]+.131*p[2]))))
    def brightness(self,delta): return self.map(lambda p:tuple(max(0,min(255,v+delta)) for v in p))
    def contrast(self,factor):
        return self.map(lambda p:tuple(max(0,min(255,round((v-128)*factor+128))) for v in p))
    def saturation(self,factor):
        def f(p):
            g=.299*p[0]+.587*p[1]+.114*p[2]
            return tuple(max(0,min(255,round(g+(v-g)*factor))) for v in p)
        return self.map(f)
    def threshold(self,level=128): return self.grayscale().map(lambda p:(255,255,255) if p[0]>=level else (0,0,0))
    def _conv(self,kernel):
        k=len(kernel); r=k//2; out=Image(self.width,self.height)
        for y in range(self.height):
            for x in range(self.width):
                acc=[0.0,0.0,0.0]
                for ky in range(k):
                    for kx in range(k):
                        sx=min(self.width-1,max(0,x+kx-r)); sy=min(self.height-1,max(0,y+ky-r))
                        p=self.get(sx,sy); w=kernel[ky][kx]
                        for c in range(3): acc[c]+=p[c]*w
                out.set(x,y,acc)
        return out
    def blur(self): return self._conv([[1/9]*3]*3)
    def sharpen(self): return self._conv([[0,-1,0],[-1,5,-1],[0,-1,0]])
    def edge_detect(self): return self.grayscale()._conv([[-1,-1,-1],[-1,8,-1],[-1,-1,-1]])
    def apply_filter(self,name,*args,**kw):
        fn=getattr(self,name,None)
        if fn is None or name.startswith('_'): raise ValueError(f"unknown filter {name}")
        return fn(*args,**kw)
    # geometry
    def crop(self,x,y,w,h):
        if x<0 or y<0 or x+w>self.width or y+h>self.height: raise ValueError("crop outside image")
        return Image(w,h,[self.get(x+dx,y+dy) for dy in range(h) for dx in range(w)])
    def resize(self,w,h):
        return Image(w,h,[self.get(min(self.width-1,dx*self.width//w),min(self.height-1,dy*self.height//h)) for dy in range(h) for dx in range(w)])
    def rotate90(self,times=1):
        img=self
        for _ in range(times%4):
            img=Image(img.height,img.width,[img.get(y,img.height-1-x) for x in range(img.width) for y in range(img.height)])
        return img
    def flip_horizontal(self): return Image(self.width,self.height,[self.get(self.width-1-x,y) for y in range(self.height) for x in range(self.width)])
    def flip_vertical(self): return Image(self.width,self.height,[self.get(x,self.height-1-y) for y in range(self.height) for x in range(self.width)])
    def histogram(self):
        hist=[[0]*256 for _ in range(3)]
        for p in self.pixels:
            for c in range(3): hist[c][p[c]]+=1
        return {"r":hist[0],"g":hist[1],"b":hist[2],"pixels":len(self.pixels),
                "mean":[round(sum(p[c] for p in self.pixels)/max(1,len(self.pixels)),2) for c in range(3)]}
    def to_svg(self,cell=8):
        rects="".join(f'<rect x="{x*cell}" y="{y*cell}" width="{cell}" height="{cell}" fill="rgb{self.get(x,y)}"/>'
                      for y in range(self.height) for x in range(self.width))
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width*cell}" height="{self.height*cell}">{rects}</svg>'

class Layer:
    def __init__(self,name,image,opacity=1.0,visible=True,x=0,y=0):
        self.name=name; self.image=image; self.opacity=max(0,min(1,opacity)); self.visible=visible; self.x=x; self.y=y
    def to_dict(self): return {"name":self.name,"opacity":self.opacity,"visible":self.visible,"x":self.x,"y":self.y,
                                "width":self.image.width,"height":self.image.height,"pixels":[list(p) for p in self.image.pixels]}
    @classmethod
    def from_dict(cls,d):
        return cls(d["name"],Image(d["width"],d["height"],[tuple(p) for p in d["pixels"]]),d.get("opacity",1),d.get("visible",True),d.get("x",0),d.get("y",0))

def composite(layers,width,height,background=(255,255,255)):
    canvas=Image(width,height,[background]*(width*height))
    for layer in layers:
        if not layer.visible: continue
        for y in range(layer.image.height):
            for x in range(layer.image.width):
                cx,cy=layer.x+x,layer.y+y
                if 0<=cx<width and 0<=cy<height:
                    src=layer.image.get(x,y); dst=canvas.get(cx,cy); a=layer.opacity
                    canvas.set(cx,cy,tuple(round(src[c]*a+dst[c]*(1-a)) for c in range(3)))
    return canvas

def batch_filter(paths,filter_name,out_dir,**kw):
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True); done=[]
    for p in paths:
        img=Image.load_ppm(p).apply_filter(filter_name,**kw)
        dest=out/(Path(p).stem+f"_{filter_name}.ppm"); img.save_ppm(dest); done.append(str(dest))
    return done

def gradient(width,height,start=(10,31,68),end=(201,162,39)):
    px=[]
    for y in range(height):
        for x in range(width):
            f=(x+y)/max(1,width+height-2)
            px.append(tuple(round(start[c]+(end[c]-start[c])*f) for c in range(3)))
    return Image(width,height,px)
