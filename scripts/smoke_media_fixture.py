#!/usr/bin/env python3
"""Synthetic-only media pipeline smoke test; no external assets or network."""
import json, subprocess, shutil, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
from validate_media_contracts import validate, release_ready

def run(*args):
    return subprocess.run(args,check=True,capture_output=True,text=True).stdout

def main():
    for tool in ('ffmpeg','ffprobe'):
        if not shutil.which(tool): raise SystemExit(f'{tool} unavailable')
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); frames=[]
        for n in range(4):
            im=Image.new('RGBA',(64,64),(0,0,0,0));ImageDraw.Draw(im).rectangle((8+n*8,20,23+n*8,35),fill=(30,120,200,255));frames.append(im)
        sheet=Image.new('RGBA',(256,64));
        for n,im in enumerate(frames):sheet.paste(im,(n*64,0))
        sheet.save(root/'sheet.png'); split=[sheet.crop((i*64,0,(i+1)*64,64)) for i in range(4)]
        assert all(im.size==(64,64) and im.getpixel((0,0))[3]==0 for im in split)
        for i,im in enumerate(split):im.save(root/f'frame{i}.png')
        split[0].save(root/'motion.gif',save_all=True,append_images=split[1:],duration=200,loop=0,disposal=2)
        with Image.open(root/'motion.gif') as g: assert g.n_frames==4 and g.info['loop']==0
        run('ffmpeg','-v','error','-framerate','5','-i',str(root/'frame%d.png'),'-c:v','libx264','-pix_fmt','yuv420p',str(root/'source.mp4'))
        run('ffmpeg','-v','error','-ss','0.2','-i',str(root/'source.mp4'),'-t','0.4','-c:v','libx264','-pix_fmt','yuv420p',str(root/'clip.mp4'))
        run('ffmpeg','-v','error','-i',str(root/'clip.mp4'),'-f','null','-')
        meta=json.loads(run('ffprobe','-v','error','-show_streams','-show_format','-of','json',str(root/'clip.mp4')))
        stream=meta['streams'][0];ms=round(float(meta['format']['duration'])*1000)
        assert (stream['width'],stream['height'])==(64,64) and abs(ms-400)<=1
        qa={'checks':[{'file':'clip.mp4','check':'duration_ms','expected':400,'actual':ms,'status':'pass','evidence':'ffprobe synthetic fixture','required':True},{'file':'clip.mp4','check':'dimensions','expected':[64,64],'actual':[stream['width'],stream['height']],'status':'pass','evidence':'ffprobe synthetic fixture','required':True}]}
        validate('qa',qa);assert release_ready(qa['checks'])
        print(json.dumps({'fixture':'synthetic squares only; not a real project','sprite_frames':4,'gif_frames':4,'clip_duration_ms':ms,'decode':'pass','qa_contract':'pass','full_creative_review':'not performed','audio_asr':'not tested'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
