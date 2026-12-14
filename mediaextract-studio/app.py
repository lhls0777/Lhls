import argparse,subprocess
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);a=p.parse_args();out=a.folder/'Audio_MP3';out.mkdir(exist_ok=True)
    failures=0
    for f in sorted(a.folder.iterdir()):
        if f.is_file() and f.suffix.lower() in {'.mp4','.mkv','.mov','.avi','.webm'}:
            dest=out/(f.name+'.mp3')
            if dest.exists():continue
            r=subprocess.run(['ffmpeg','-nostdin','-n','-i',str(f),'-vn','-c:a','libmp3lame','-q:a','0',str(dest)])
            if r.returncode:failures+=1;dest.unlink(missing_ok=True)
    if failures:raise SystemExit(1)

if __name__ == "__main__":
    main()
