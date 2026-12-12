"""将 900 张完成写入的画面按顺序送入编码器，两个成片共用同一条画面轨道。"""
from pathlib import Path
import time, subprocess, wave
import imageio_ffmpeg

root=Path('build/dawn')
music=root/'score.wav'
with wave.open(str(music),'rb') as w:
    assert (w.getframerate(),w.getnchannels(),w.getnframes())==(48000,2,1440000)
exe=imageio_ffmpeg.get_ffmpeg_exe()
video=root/'picture.mp4'
song=root/'music.mp4'
cmd=[exe,'-nostdin','-y','-hide_banner','-loglevel','error','-threads','2','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','pipe:0',
     '-filter_threads','2','-vf','scale=1920:1080:flags=lanczos+accurate_rnd:in_range=full:out_range=tv:out_color_matrix=bt709,setsar=1,format=yuv420p,fade=t=in:start_frame=0:nb_frames=10,fade=t=out:start_frame=880:nb_frames=19',
     '-frames:v','900','-an','-c:v','libx264','-profile:v','high','-level','4.2','-threads','3','-preset','fast','-crf','16','-maxrate','22M','-bufsize','36M','-g','60',
     '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-metadata','title=香港科技大学（广州）· 夜尽天明',str(video)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for n in range(900):
        f=root/'frames'/f'{n:04d}.jpg'
        deadline=time.monotonic()+185
        while not f.is_file():
            if time.monotonic()>deadline:raise RuntimeError('等待画面超时 '+str(n))
            time.sleep(.075)
        b=f.read_bytes()
        if not b.startswith(b'\xff\xd8') or not b.endswith(b'\xff\xd9'):raise ValueError('画面不完整 '+str(n))
        p.stdin.write(b)
        if n%90==0:print('已编码画面',n,flush=True)
finally:
    p.stdin.close()
    if p.wait():raise RuntimeError('视频编码未完成')
subprocess.run([exe,'-nostdin','-loglevel','error','-y','-i',str(video),'-i',str(music),'-map','0:v:0','-map','1:a:0',
                '-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-metadata','title=香港科技大学（广州）· 夜尽天明',
                '-metadata','comment=原创配乐《河涌晨光》','-movflags','+faststart',str(song)],check=True)
for f in [video,song]:
    log=root/(f.stem+'.log')
    with log.open('wb') as out:
        subprocess.run([exe,'-hide_banner','-nostdin','-xerror','-threads','2','-i',str(f),'-f','null','-'],stderr=out,check=True)
    info=log.read_text()
    assert 'Duration: 00:00:30.00' in info and 'frame=  900' in info and '1920x1080' in info
    assert ('Audio: aac' in info)==(f==song)
    print(f,round(f.stat().st_size/1024**2,2),'MiB，900 帧均已解码',flush=True)
video.replace('作品/港科广·夜尽天明·30秒·无声版.mp4')
song.replace('作品/港科广·夜尽天明·30秒.mp4')
