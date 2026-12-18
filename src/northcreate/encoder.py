# SPDX-License-Identifier: MIT
"""Media encoder preset queue + ffmpeg command generation/progress parsing."""
from __future__ import annotations
import re, shlex

PRESETS={
 "youtube_1080p":{"ext":"mp4","args":"-vf scale=1920:1080 -c:v libx264 -preset medium -crf 20 -c:a aac -b:a 192k"},
 "youtube_4k":{"ext":"mp4","args":"-vf scale=3840:2160 -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 256k"},
 "reels_9x16":{"ext":"mp4","args":"-vf scale=1080:1920 -c:v libx264 -preset medium -crf 21 -c:a aac -b:a 160k"},
 "webm_web":{"ext":"webm","args":"-vf scale=1280:720 -c:v libvpx-vp9 -crf 32 -b:v 0 -c:a libopus"},
 "gif_preview":{"ext":"gif","args":"-vf fps=12,scale=480:-1"},
 "mp3_podcast":{"ext":"mp3","args":"-vn -c:a libmp3lame -b:a 128k"},
 "wav_master":{"ext":"wav","args":"-vn -c:a pcm_s16le"},
 "proxy_720p":{"ext":"mp4","args":"-vf scale=1280:720 -c:v libx264 -preset veryfast -crf 26 -c:a aac"},
}
class Job:
    def __init__(self,source,preset,output=None):
        if preset not in PRESETS: raise ValueError(f"unknown preset {preset}")
        self.source=source; self.preset=preset; self.status="queued"; self.progress=0.0
        base=source.rsplit(".",1)[0]
        self.output=output or f"{base}_{preset}.{PRESETS[preset]['ext']}"
    def command(self):
        return f"ffmpeg -y -i {shlex.quote(self.source)} {PRESETS[self.preset]['args']} {shlex.quote(self.output)}"
    def to_dict(self): return {**vars(self),"command":self.command()}

class Queue:
    def __init__(self): self.jobs=[]
    def add(self,source,preset,output=None):
        job=Job(source,preset,output); self.jobs.append(job); return job
    def commands(self): return [j.command() for j in self.jobs]
    def summary(self):
        return {"total":len(self.jobs),
                "by_status":{s:sum(1 for j in self.jobs if j.status==s) for s in {j.status for j in self.jobs}},
                "presets":sorted({j.preset for j in self.jobs})}
    def shell_script(self):
        return "#!/bin/sh\nset -e\n"+"\n".join(self.commands())+"\n"

def parse_ffmpeg_progress(line,duration=None):
    m=re.search(r"time=(\d+):(\d+):([\d.]+)",line)
    if not m: return None
    seconds=int(m.group(1))*3600+int(m.group(2))*60+float(m.group(3))
    return {"seconds":seconds,"percent":round(min(100,seconds/duration*100),1) if duration else None}
def estimate_size_mb(duration_s,video_kbps=8000,audio_kbps=192):
    return round((video_kbps+audio_kbps)*duration_s/8/1024,2)
