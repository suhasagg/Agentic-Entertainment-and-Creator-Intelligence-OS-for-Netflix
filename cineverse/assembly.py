"""FFmpeg normalization, scene timeline, voice/music mixing and VFX precedence."""
import subprocess
from pathlib import Path
from .artifacts import materialize

def ff(args,cwd):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-threads","2",*args],cwd=cwd,check=True,timeout=180)
def normalize(kind,src,dst,cwd):
    if kind=="image": opts=["-frames:v","1","-vf","scale=1280:1280:force_original_aspect_ratio=decrease","-c:v","png"]
    elif kind in ("voice","music"): opts=["-vn","-t","120","-c:a","libmp3lame"]
    else: opts=["-an","-t","60","-vf","scale=1280:1280:force_original_aspect_ratio=decrease:force_divisible_by=2","-c:v","libx264","-pix_fmt","yuv420p"]
    ff(["-i",str(src),*opts,str(dst)],cwd)
def assemble(plan,assets,portrait,work,target):
    w,h=(720,1280) if portrait else (1280,720)
    index={(a["scene"],a["kind"]):a for a in assets if a["state"]=="done"}
    clips=[]
    for i,scene in enumerate(plan["scenes"]):
        seconds=str(scene["seconds"]); visual=next(index[(i,k)] for k in ("vfx","i2v","video","image") if (i,k) in index)
        source=work/visual["artifact"];materialize(visual["artifact"],source)
        args=(["-loop","1"] if visual["kind"]=="image" else ["-stream_loop","-1"])+["-i",source.name]
        voice=index.get((i,"voice"));music=index.get((i,"music"))
        for a in (voice,music):
            if a:
                path=work/a["artifact"];materialize(a["artifact"],path)
                args+=["-stream_loop","-1","-i",path.name] if a is music else ["-i",path.name]
        vf=f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24"
        args+=["-vf",vf]
        if voice and music:
            args+=["-filter_complex","[1:a]apad[v];[2:a]volume=0.18[m];[v][m]amix=inputs=2:duration=longest[a]","-map","0:v","-map","[a]"]
        elif voice or music: args+=["-map","0:v","-map","1:a","-af","apad"]
        else:
            # Add uniform silent audio in scenes without generated sound.
            args+=[]; args[0:0]=[]
            # input options must precede output options
            args=args[:-2]+["-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]+args[-2:]+["-map","0:v","-map","1:a"]
        clip=f"scene-{i}.mp4"
        ff([*args,"-t",seconds,"-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-ac","2",clip],work);clips.append(clip)
    manifest=work/"concat.txt";manifest.write_text("".join("file '"+c+"'\n" for c in clips))
    ff(["-f","concat","-safe","1","-i",manifest.name,"-c","copy","-movflags","+faststart",str(target)],work)
