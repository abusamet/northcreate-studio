# SPDX-License-Identifier: MIT
import json, struct, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from northcreate.core import History, Project, MODULES, t
from northcreate.photo import Image, Layer, composite, gradient, batch_filter
from northcreate.vector import Canvas, Shape, pen_path, star, logo_canvas
from northcreate.video import Clip, Timeline, captions_to_srt, parse_srt, shift_captions
from northcreate.motion import Track, Composition, title_animation
from northcreate.audio import Audio
from northcreate.pdf import create_pdf, extract_text, page_count, metadata, merge_pdfs, split_pdf
from northcreate.layout import Document, TEMPLATES
from northcreate.catalog import Catalog, apply_preset, sniff_metadata, PRESETS
from northcreate.web import Page, landing_page
from northcreate.encoder import Queue, Job, parse_ffmpeg_progress, estimate_size_mb, PRESETS as ENC
from northcreate.webui import dashboard_html
from northcreate.cli import main as cli_main

class Core(unittest.TestCase):
    def test_modules_10(self): self.assertEqual(len(MODULES),10)
    def test_i18n_bn(self): self.assertNotEqual(t("photo","bn"),"photo")
    def test_i18n_fallback(self): self.assertEqual(t("photo","xx"),"Photo")
    def test_history_undo_redo(self):
        h=History({"a":1}); h.push({"a":2}); self.assertEqual(h.undo(),{"a":1}); self.assertEqual(h.redo(),{"a":2})
    def test_history_empty(self):
        h=History(); self.assertFalse(h.can_undo)
    def test_project_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Project("Test","video",{"x":1}); path=p.save(Path(d)/"a.ncproj.json")
            q=Project.load(path); self.assertEqual(q.name,"Test"); self.assertEqual(q.data,{"x":1})
    def test_project_rejects_foreign(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"x.json"; f.write_text("{}")
            with self.assertRaises(ValueError): Project.load(f)
    def test_project_undo(self):
        p=Project(data={"v":1}); p.set_data({"v":2}); self.assertEqual(p.undo(),{"v":1})

class Photo(unittest.TestCase):
    def setUp(self): self.img=gradient(8,6)
    def test_gradient_size(self): self.assertEqual((self.img.width,self.img.height),(8,6))
    def test_grayscale(self):
        g=self.img.grayscale(); self.assertTrue(all(r==g_==b for r,g_,b in g.pixels))
    def test_invert_twice(self): self.assertEqual(self.img.invert().invert().pixels,self.img.pixels)
    def test_sepia_range(self): self.assertTrue(all(0<=v<=255 for p in self.img.sepia().pixels for v in p))
    def test_brightness_clamp(self): self.assertTrue(all(v==255 for p in self.img.brightness(999).pixels for v in p))
    def test_contrast(self): self.assertEqual(self.img.contrast(1).pixels,self.img.pixels)
    def test_saturation_zero_gray(self):
        s=self.img.saturation(0); self.assertTrue(all(abs(r-g)<=1 for r,g,b in s.pixels))
    def test_threshold(self): self.assertTrue(set(p[0] for p in self.img.threshold().pixels)<={0,255})
    def test_blur(self): self.assertEqual(self.img.blur().width,8)
    def test_sharpen(self): self.assertEqual(len(self.img.sharpen().pixels),48)
    def test_edge(self): self.assertEqual(self.img.edge_detect().height,6)
    def test_crop(self): self.assertEqual((self.img.crop(1,1,3,2).width),3)
    def test_crop_invalid(self):
        with self.assertRaises(ValueError): self.img.crop(0,0,99,99)
    def test_resize(self): self.assertEqual(self.img.resize(4,4).width,4)
    def test_rotate(self): self.assertEqual((self.img.rotate90().width,self.img.rotate90().height),(6,8))
    def test_rotate4(self): self.assertEqual(self.img.rotate90(4).pixels,self.img.pixels)
    def test_flip(self): self.assertEqual(self.img.flip_horizontal().flip_horizontal().pixels,self.img.pixels)
    def test_histogram(self):
        h=self.img.histogram(); self.assertEqual(sum(h["r"]),48); self.assertEqual(h["pixels"],48)
    def test_ppm_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.ppm"; self.img.save_ppm(p)
            self.assertEqual(Image.load_ppm(p).pixels,self.img.pixels)
    def test_layers_composite(self):
        red=Image(2,2,[(255,0,0)]*4); out=composite([Layer("r",red,.5)],2,2,(255,255,255))
        self.assertEqual(out.get(0,0),(255,128,128))
    def test_layer_dict(self):
        l=Layer("x",gradient(2,2)); self.assertEqual(Layer.from_dict(l.to_dict()).name,"x")
    def test_batch(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"a.ppm"; self.img.save_ppm(src)
            done=batch_filter([src],"invert",Path(d)/"out"); self.assertEqual(len(done),1); self.assertTrue(Path(done[0]).exists())
    def test_svg(self): self.assertIn("<svg",self.img.to_svg())
    def test_unknown_filter(self):
        with self.assertRaises(ValueError): self.img.apply_filter("nope")

class Vector(unittest.TestCase):
    def test_canvas_svg(self):
        c=Canvas(); c.rect(0,0,10,10); c.circle(5,5,3); self.assertIn("<circle",c.to_svg())
    def test_pen_path(self): self.assertTrue(pen_path([(0,0),(10,10),(20,0)]).startswith("M"))
    def test_star(self): self.assertIn("polygon",star(50,50,40,18).to_svg())
    def test_text_escape(self):
        c=Canvas(); c.text(0,10,"<b>"); self.assertIn("&lt;b&gt;",c.to_svg())
    def test_roundtrip(self):
        c=logo_canvas(); self.assertEqual(len(Canvas.from_dict(c.to_dict()).shapes),len(c.shapes))
    def test_save(self):
        with tempfile.TemporaryDirectory() as d:
            p=logo_canvas().save(Path(d)/"l.svg"); self.assertTrue(Path(p).exists())

class Video(unittest.TestCase):
    def test_clip_trim(self): self.assertEqual(Clip("a.mp4",0,10).trim(2,3).duration,5)
    def test_clip_split(self):
        a,b=Clip("a.mp4",0,10).split(4); self.assertEqual((a.duration,b.duration),(4,6))
    def test_timeline_duration(self):
        tl=Timeline(); tl.append("a.mp4",5); tl.append("b.mp4",4); self.assertEqual(tl.duration,9)
    def test_overlap(self):
        tl=Timeline(); tl.add(Clip("a.mp4",0,10)); tl.add(Clip("b.mp4",5,10)); self.assertEqual(len(tl.overlaps()),1)
    def test_ffmpeg(self):
        tl=Timeline(); tl.append("a b.mp4",5); self.assertIn("ffmpeg",tl.ffmpeg_command())
    def test_srt_roundtrip(self):
        caps=[{"start":0,"end":1.5,"text":"Hello"}]
        self.assertEqual(parse_srt(captions_to_srt(caps))[0]["text"],"Hello")
    def test_shift(self): self.assertEqual(shift_captions([{"start":1,"end":2,"text":"x"}],2)[0]["start"],3)

class Motion(unittest.TestCase):
    def test_track_interp(self):
        tr=Track("opacity"); tr.key(0,0); tr.key(10,100); self.assertEqual(tr.value_at(5),50)
    def test_easing(self):
        tr=Track("x"); tr.key(0,0); tr.key(10,100,"ease_in"); self.assertLess(tr.value_at(5),50)
    def test_clamp(self):
        tr=Track("x"); tr.key(0,5); tr.key(10,15); self.assertEqual(tr.value_at(99),15)
    def test_export_html(self): self.assertIn("@keyframes",title_animation().export_html())
    def test_frame_at(self): self.assertIn("title",title_animation().frame_at(2))

class AudioT(unittest.TestCase):
    def setUp(self): self.a=Audio.tone(440,1.0)
    def test_duration(self): self.assertAlmostEqual(self.a.duration,1.0,places=2)
    def test_wav_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.a.save_wav(Path(d)/"a.wav"); self.assertEqual(Audio.load_wav(p).rate,44100)
    def test_trim(self): self.assertAlmostEqual(self.a.trim(.2,.6).duration,.4,places=2)
    def test_normalize_peak(self): self.assertGreater(self.a.normalize().stats()["peak"],30000)
    def test_gain(self): self.assertLess(self.a.gain(-6).stats()["peak"],self.a.stats()["peak"])
    def test_fade_starts_quiet(self): self.assertLess(abs(self.a.fade(.5,0).samples[10]),1000)
    def test_reverse(self): self.assertEqual(list(self.a.reverse().samples),list(self.a.samples)[::-1])
    def test_mix(self): self.assertEqual(len(self.a.mix(self.a).samples),len(self.a.samples))
    def test_stats(self): self.assertIn("rms",self.a.stats())
    def test_waveform(self): self.assertIn("<svg",self.a.waveform_svg())

class Pdf(unittest.TestCase):
    def test_create_valid_header(self): self.assertTrue(create_pdf([["Hi"]]).startswith(b"%PDF"))
    def test_extract(self): self.assertEqual(extract_text(create_pdf([["Hello World"]])),["Hello World"])
    def test_page_count(self): self.assertEqual(page_count(create_pdf([["a"],["b"]])),2)
    def test_metadata(self):
        m=metadata(create_pdf([["a"]],title="My Doc")); self.assertEqual(m["Title"],"My Doc")
    def test_merge_split(self):
        with tempfile.TemporaryDirectory() as d:
            from northcreate.pdf import save_pdf
            a=save_pdf(Path(d)/"a.pdf",[["Page A"]]); b=save_pdf(Path(d)/"b.pdf",[["Page B"]])
            merged=merge_pdfs([a,b],Path(d)/"m.pdf"); self.assertEqual(page_count(merged),2)
            parts=split_pdf(merged,Path(d)/"parts"); self.assertEqual(len(parts),2)

class LayoutCatalogWebEncoder(unittest.TestCase):
    def test_templates(self): self.assertIn("poster",TEMPLATES)
    def test_doc_html(self):
        h=Document("T").heading("Hi").paragraph("Body").bullet("one").export_html()
        self.assertIn("<h1>Hi</h1>",h); self.assertIn("<li>one</li>",h)
    def test_doc_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            p=Document("T").heading("Hi").export_pdf(Path(d)/"t.pdf"); self.assertTrue(Path(p).exists())
    def test_word_count(self): self.assertEqual(Document("T").paragraph("one two three").word_count(),3)
    def test_presets(self):
        for name in PRESETS: self.assertEqual(apply_preset(gradient(4,4),name).width,4)
    def test_catalog_search(self):
        c=Catalog(); c.add("a.ppm",tags=["wedding"],rating=5,title="Dhaka Wedding")
        self.assertEqual(len(c.search("wedding",min_rating=4)),1); self.assertEqual(len(c.search("x")),0)
    def test_sniff_png(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.png"; p.write_bytes(b"\x89PNG\r\n\x1a\n"+b"\x00"*8+struct.pack(">II",640,480))
            m=sniff_metadata(p); self.assertEqual((m["format"],m["width"]),("PNG",640))
    def test_web_landing(self):
        h=landing_page().export_html(); self.assertIn("hero",h); self.assertIn("@media",h)
    def test_web_escape(self): self.assertIn("&lt;",Page().section("<x>","y").export_html())
    def test_encoder_queue(self):
        q=Queue(); q.add("a.mp4","youtube_1080p"); q.add("a.mp4","reels_9x16")
        self.assertEqual(q.summary()["total"],2); self.assertIn("ffmpeg",q.shell_script())
    def test_encoder_bad_preset(self):
        with self.assertRaises(ValueError): Job("a.mp4","nope")
    def test_progress_parse(self):
        r=parse_ffmpeg_progress("frame= 100 time=00:01:30.00 bitrate=1",duration=180)
        self.assertEqual(r["percent"],50.0)
    def test_estimate(self): self.assertGreater(estimate_size_mb(60),0)
    def test_dashboard(self):
        h=dashboard_html("bn"); self.assertIn("North",h); self.assertIn("NorthPhoto",h)
    def test_cli_modules(self): self.assertEqual(cli_main(["modules"]),0)
    def test_cli_demo(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(cli_main(["demo","--out",d]),0)
            self.assertTrue((Path(d)/"logo.svg").exists()); self.assertTrue((Path(d)/"doc.pdf").exists())

if __name__=="__main__":
    unittest.main()
