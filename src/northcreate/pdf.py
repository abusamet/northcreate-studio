# SPDX-License-Identifier: MIT
"""PDF create/parse subset: text pages, metadata, merge/split of simple PDFs."""
from __future__ import annotations
import re
from pathlib import Path

def _esc(text): return text.replace("\\","\\\\").replace("(","\\(").replace(")","\\)")
def create_pdf(pages,title="NorthCreate Document",author="Abu Samet Ibna Haque"):
    """pages: list of list-of-lines (str). Returns bytes, valid PDF 1.4."""
    objects=[]  # (num, bytes)
    # 1 catalog, 2 pages, 3 font, then per page: page obj + content obj
    page_nums=[4+i*2 for i in range(len(pages))]
    objects.append((1,b"<< /Type /Catalog /Pages 2 0 R >>"))
    kids=" ".join(f"{n} 0 R" for n in page_nums)
    objects.append((2,f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode()))
    objects.append((3,b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"))
    for i,lines in enumerate(pages):
        content=["BT /F1 14 Tf 56 780 Td 18 TL"]
        for line in lines:
            safe=line.encode("latin-1","replace").decode("latin-1")
            content.append(f"({_esc(safe)}) Tj T*")
        content.append("ET")
        stream="\n".join(content).encode("latin-1")
        objects.append((page_nums[i],f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                                      f"/Contents {page_nums[i]+1} 0 R /Resources << /Font << /F1 3 0 R >> >> >>".encode()))
        objects.append((page_nums[i]+1,b"<< /Length "+str(len(stream)).encode()+b" >>\nstream\n"+stream+b"\nendstream"))
    info_num=4+len(pages)*2
    objects.append((info_num,f"<< /Title ({_esc(title)}) /Author ({_esc(author)}) /Creator (NorthCreate Studio) >>".encode()))
    out=bytearray(b"%PDF-1.4\n"); offsets={}
    for num,body in sorted(objects):
        offsets[num]=len(out); out+=f"{num} 0 obj\n".encode()+body+b"\nendobj\n"
    xref=len(out); maxnum=max(offsets)
    out+=f"xref\n0 {maxnum+1}\n0000000000 65535 f \n".encode()
    for n in range(1,maxnum+1): out+=f"{offsets.get(n,0):010d} 00000 n \n".encode()
    out+=f"trailer\n<< /Size {maxnum+1} /Root 1 0 R /Info {info_num} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)

def save_pdf(path,pages,**kw): Path(path).write_bytes(create_pdf(pages,**kw)); return str(path)

def _streams(data):
    return re.findall(rb"stream\r?\n(.*?)\r?\nendstream",data,re.S)
def extract_text(data):
    if isinstance(data,(str,Path)): data=Path(data).read_bytes()
    lines=[]
    for stream in _streams(data):
        for m in re.findall(rb"\((?:\\.|[^()\\])*\)\s*Tj",stream):
            inner=m[1:m.rindex(b")")]
            lines.append(inner.replace(b"\\(",b"(").replace(b"\\)",b")").replace(b"\\\\",b"\\").decode("latin-1"))
    return lines
def page_count(data):
    if isinstance(data,(str,Path)): data=Path(data).read_bytes()
    m=re.search(rb"/Type\s*/Pages.*?/Count\s+(\d+)",data,re.S)
    if m: return int(m.group(1))
    return len(re.findall(rb"/Type\s*/Page[^s]",data))
def metadata(data):
    if isinstance(data,(str,Path)): data=Path(data).read_bytes()
    out={}
    for key in (b"Title",b"Author",b"Creator"):
        m=re.search(rb"/"+key+rb"\s*\((?:\\.|[^()\\])*\)",data)
        if m:
            raw=m.group(0); out[key.decode()]=raw[raw.index(b"(")+1:-1].decode("latin-1")
    out["pages"]=page_count(data); out["bytes"]=len(data); return out
def merge_pdfs(paths,out_path,title="Merged"):
    pages=[]
    for p in paths:
        lines=extract_text(p); pages.append(lines or [f"(no extractable text in {Path(p).name})"])
    return save_pdf(out_path,pages,title=title)
def split_pdf(path,out_dir):
    """Split simple text PDFs page-by-page (one extracted page stream per file when possible)."""
    data=Path(path).read_bytes(); streams=_streams(data); out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    files=[]
    page_streams=[s for s in streams if b"Tj" in s] or streams
    for i,stream in enumerate(page_streams,1):
        lines=[]
        for m in re.findall(rb"\((?:\\.|[^()\\])*\)\s*Tj",stream):
            lines.append(m[1:m.rindex(b")")].decode("latin-1"))
        dest=out/f"{Path(path).stem}_p{i}.pdf"; save_pdf(dest,[lines],title=f"Page {i}"); files.append(str(dest))
    return files
