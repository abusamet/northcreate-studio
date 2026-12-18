# SPDX-License-Identifier: MIT
"""Vector engine: shapes, pen paths, SVG export."""
from __future__ import annotations
import html, math
from pathlib import Path

class Shape:
    def __init__(self,kind,**attrs): self.kind=kind; self.attrs=attrs
    def to_svg(self):
        a=self.attrs; style=f'fill="{a.get("fill","#0A1F44")}" stroke="{a.get("stroke","#C9A227")}" stroke-width="{a.get("stroke_width",2)}" opacity="{a.get("opacity",1)}"'
        tr=f' transform="{a["transform"]}"' if a.get("transform") else ""
        if self.kind=="rect": return f'<rect x="{a["x"]}" y="{a["y"]}" width="{a["w"]}" height="{a["h"]}" rx="{a.get("rx",0)}" {style}{tr}/>'
        if self.kind=="circle": return f'<circle cx="{a["cx"]}" cy="{a["cy"]}" r="{a["r"]}" {style}{tr}/>'
        if self.kind=="ellipse": return f'<ellipse cx="{a["cx"]}" cy="{a["cy"]}" rx="{a["rx"]}" ry="{a["ry"]}" {style}{tr}/>'
        if self.kind=="line": return f'<line x1="{a["x1"]}" y1="{a["y1"]}" x2="{a["x2"]}" y2="{a["y2"]}" {style}{tr}/>'
        if self.kind=="polygon":
            pts=" ".join(f"{x},{y}" for x,y in a["points"]); return f'<polygon points="{pts}" {style}{tr}/>'
        if self.kind=="path": return f'<path d="{a["d"]}" {style}{tr}/>'
        if self.kind=="text": return f'<text x="{a["x"]}" y="{a["y"]}" font-size="{a.get("size",24)}" fill="{a.get("fill","#0A1F44")}" font-family="sans-serif"{tr}>{html.escape(a["text"])}</text>'
        raise ValueError(self.kind)
    def to_dict(self): return {"kind":self.kind,"attrs":self.attrs}

def pen_path(points,close=True):
    """Catmull-Rom -> cubic Bezier smooth path through points."""
    if len(points)<2: raise ValueError("need 2+ points")
    d=f'M {points[0][0]} {points[0][1]}'
    pts=[points[0]]+list(points)+[points[-1]]
    for i in range(1,len(pts)-2):
        p0,p1,p2,p3=pts[i-1],pts[i],pts[i+1],pts[i+2]
        c1=(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6)
        c2=(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6)
        d+=f' C {c1[0]:.1f} {c1[1]:.1f}, {c2[0]:.1f} {c2[1]:.1f}, {p2[0]} {p2[1]}'
    return d+(" Z" if close else "")

def star(cx,cy,r_outer,r_inner,points=5,**kw):
    pts=[]
    for i in range(points*2):
        r=r_outer if i%2==0 else r_inner; ang=math.pi*i/points-math.pi/2
        pts.append((round(cx+r*math.cos(ang),1),round(cy+r*math.sin(ang),1)))
    return Shape("polygon",points=pts,**kw)

class Canvas:
    def __init__(self,width=800,height=600,background="#FFFFFF"):
        self.width=width; self.height=height; self.background=background; self.shapes=[]; self.layers={"Layer 1":[]}
    def add(self,shape,layer="Layer 1"):
        self.shapes.append(shape); self.layers.setdefault(layer,[]).append(shape); return shape
    def rect(self,*a,**k): return self.add(Shape("rect",x=a[0],y=a[1],w=a[2],h=a[3],**k))
    def circle(self,cx,cy,r,**k): return self.add(Shape("circle",cx=cx,cy=cy,r=r,**k))
    def text(self,x,y,text,**k): return self.add(Shape("text",x=x,y=y,text=text,**k))
    def pen(self,points,**k): return self.add(Shape("path",d=pen_path(points,k.pop("close",True)),**k))
    def to_svg(self):
        body="".join(s.to_svg() for s in self.shapes)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
                f'viewBox="0 0 {self.width} {self.height}"><rect width="100%" height="100%" fill="{self.background}"/>{body}</svg>')
    def save(self,path): Path(path).write_text(self.to_svg(),encoding="utf-8"); return str(path)
    def to_dict(self): return {"width":self.width,"height":self.height,"background":self.background,
                                "shapes":[s.to_dict() for s in self.shapes]}
    @classmethod
    def from_dict(cls,d):
        c=cls(d["width"],d["height"],d.get("background","#FFFFFF"))
        for s in d["shapes"]: c.add(Shape(s["kind"],**s["attrs"]))
        return c

def logo_canvas(text="NorthCreate",size=600):
    c=Canvas(size,size,"#0A1F44"); c.add(star(size/2,size/2-60,120,50,fill="#C9A227",stroke="none"))
    c.text(size/2-140,size/2+130,text,size=44,fill="#FFFFFF"); return c
