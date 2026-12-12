"""《河涌晨光》原创三拍子器乐小品，全部声部由程序合成，无采样。"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np
from scipy import signal as sg
from scipy.io import wavfile
R=24000
T=30
n=R*T
mix=np.zeros((2,n))
piano=np.zeros_like(mix)
rng=np.random.default_rng(280812)
rand=rng.uniform
pi=np.pi
def hz(k):return 440*2**((k-69)/12)
def filt(x,h,order=2,kind='low'):
    return sg.sosfilt(sg.butter(order,h,kind,fs=R,output='sos'),x)
def place(dest,t,s,p=0):
    offset=round(t*R)
    end=min(n,offset+len(s))
    dest[:,offset:end]+=np.sqrt(np.array([1-p,1+p]))[:,None]*s[:end-offset]
def curve(t):
    return .5-.5*np.cos(pi*np.clip(t,0,1))
def key(on,k,v,duration):
    # 软槌击弦的两段衰减，琴弦轻微失谐，各分音的振幅和延音独立。
    f=hz(k); L=duration+1.35
    t=np.arange(round(R*L))/R
    a=np.zeros_like(t)
    B=.000085*2**((k-62)/13)
    for j,gain in enumerate([1,.42,.19,.14,.109,.095,.073,.043,.03,.015,.015,.011,.008],1):
        base=f*j*np.sqrt(1+B*j*j)
        if base>9400:break
        decay=(329/f)**.41*(1.30/(1+.38*(j-1)))
        theta=2*pi*base*(t+.000014*(1-np.exp(-t*57)))
        wav=np.sin(theta+rand(-.26,.26))+.46*np.sin(theta*1.00093+rand(.12,.4))
        if j<=4:wav+=.39*np.sin(theta*.99942-rand(.15,.65))
        a+=gain*rand(.91,1.09)*v**((j-1)*.12)*wav*(.40*np.exp(-t/decay)+.60*np.exp(-t*10/decay))
    a*=curve(t/(.005-.002*v))*np.exp(-6*np.maximum(0,t-duration))
    mallet=filt(rng.normal(size=len(t)),min(3800,5*f+580))
    a+=.43*mallet*np.exp(-60*t)*curve(t/.004)
    a+=.080*np.sin(2*pi*(153+rand(-6,6))*t)*np.exp(-42*t)*curve(t/.005)
    place(piano,on,a*v*min(1.1,(390/f)**.52),np.clip((k-60)*.016,-.38,.38))
def choir(on,off,k,amp):
    # 弦群采用独立弓速和起音，避开同相叠加。
    t=np.arange(round(R*(off-on+1.2)))/R
    env=curve(t/.99)*curve((off-on+1.2-t)/1.25)
    f=hz(k)
    for i,pan in enumerate([-.54,.55,-.23,.18]):
        phase=2*pi*rand(.0,1)
        theta=2*pi*f*(1+rand(-.003,.003))*t+rand(.048,.132)*np.sin(2*pi*rand(4.2,5.68)*t+phase)+.34*np.sin(2*pi*rand(.4,.79)*t+phase)
        a=np.sin(theta+phase)
        for h,g in enumerate([.34,.19,.118,.08,.052,.041,.021,.014,.01],2):
            a+=g*np.sin(h*theta+rand(-pi,pi))
        a*=env*(1+.075*np.sin(2*pi*.46*t+phase))
        place(mix,max(.0,on+rand(.0,.16)),amp*.045*a,pan)
# 时点、根音、左手、弦群、弦群强度
bars=[
 (.04,35,[42,50,57],[47,54,57,62,73],.42),
 (2.56,31,[43,50,54],[43,50,54,59,69],.55),
 (5.10,30,[45,50,57],[42,50,57,64],.62),
 (7.66,33,[45,52,59],[45,52,59,62,69],.65),
 (10.20,31,[38,47,54,59],[43,50,54,59,69],.98),
 (12.80,33,[40,47,52,57],[45,52,57,62,71],.88),
 (15.40,38,[45,54,57,64],[38,50,54,57,64,69],1.13),
 (18.05,37,[45,52,57],[45,52,57,61,69],.90),
 (20.68,35,[42,50,57,61],[47,50,54,61,69],1.02),
 (23.30,31,[43,50,59],[43,50,54,59,69],.92),
 (24.64,33,[45,52,61],[45,52,57,61],.86),
 (26.00,26,[38,45,50,54,64],[38,50,54,57,64,69],.92)]
for i,(time,root,left,strings,power) in enumerate(bars):
    span=(bars[i+1][0] if i<len(bars)-1 else 29.14)-time
    key(time,root,.42*power+.12,span*.95)
    for j,k in enumerate(left):
        gap=(.293 if i%3==0 else .34) if i<4 else .214
        if i==11:gap=.089
        key(time+gap*(j+1)+rand(-.02,.02),k,(.27+.14*power)*rand(.77,1.09),max(.48,span-gap*(j+1)))
    for j,k in enumerate(strings):
        choir(max(0,time-.47),time+span-.57,k,power*(1.18-.127*j))
# 钢琴独奏。起始乐句的下行二度在破晓后转为上行。
notes=[
 (.27,73,.65,1.24),(.98,71,.64,1.28),(1.86,66,.48,1.25),
 (2.64,69,.58,1.43),(3.54,71,.60,1.23),(4.76,62,.43,.86),
 (5.18,64,.57,1.2),(5.85,66,.68,1.56),(6.86,69,.69,1.47),
 (7.68,71,.73,1.07),(8.24,69,.63,1.3),(9.01,64,.53,1.38),(9.79,66,.51,.92),
 (10.25,71,.74,1.49),(11.11,74,.73,1.25),(11.95,76,.66,1.13),(12.45,78,.70,1.03),
 (12.85,76,.71,1.42),(13.64,74,.6,1.16),(14.17,73,.55,1.04),(14.60,71,.56,.86),(15.02,73,.65,1.07),
 (15.43,74,.91,1.92),(15.46,66,.54,1.52),(16.76,69,.66,1.14),(17.35,76,.58,1.19),
 (18.09,78,.75,1.41),(18.95,76,.59,.98),(19.40,73,.65,1.31),(20.25,69,.52,.84),
 (20.70,71,.69,1.62),(21.64,74,.70,1.43),(22.52,78,.76,1.38),
 (23.32,81,.74,1.45),(23.39,71,.46,.89),(24.23,78,.62,1.16),
 (24.69,76,.68,1.21),(25.50,73,.51,.76),
 (26.06,74,.79,2.58),(26.10,66,.49,2.31),(27.04,69,.36,1.75),(27.47,76,.31,1.49),(27.91,81,.27,1.5)]
for args in notes:key(*args)
piano=filt(piano,6700)
mix+=piano*.41
# 弱风与高频泛音轻微涌起，配合天亮和收尾。
t=np.arange(n)/R
for i in range(2):
    wind=filt(rng.normal(size=n),[450,5000],2,'bandpass')
    mix[i]+=wind*(.0055*np.exp(-((t-15.22)/1.6)**2)+.003*np.exp(-((t-25.86)/.72)**2))
# 房间的早期反射、混响尾声。
rt=np.arange(round(3.25*R))/R
for i in range(2):
    ir=filt(rng.normal(size=len(rt)),3400)*np.exp(-2.46*rt)*curve((rt-.046)/.14)
    ir=ir/np.linalg.norm(ir)
    for delay,gain in [(.023,.24),(.039,.18),(.051,.14),(.077,.11),(.112,.115)]:
        ir[round(R*delay*rand(.88,1.14))]+=gain
    mix[i]+=sg.fftconvolve(mix[i]+.25*piano[1-i],ir)[:n]*.40
mix=filt(mix,37,2,'high')
mix=sg.resample_poly(mix,2,1,axis=1)
mix=np.tanh(.54*mix)
mix*=curve(np.arange(2*n)/(R*.13))*curve((29.79-np.arange(2*n)/(2*R))/2.37)
mix*=.578/np.max(np.abs(mix))
print('峰值与均方根分贝',20*np.log10(np.max(np.abs(mix))),20*np.log10(np.sqrt(np.mean(mix**2))))
output=Path(__file__).resolve().parents[1]/'build/dawn/score.wav'
output.parent.mkdir(parents=True,exist_ok=True)
wavfile.write(output,48000,np.rint(32767*mix.T).astype(np.int16))
