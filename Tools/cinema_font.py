from pathlib import Path
import sys
sys.path.insert(0,'Work/CinemaTools')
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
folder=Path("Natsunagi/Assets/Nagi")
font=TTFont("C:/Windows/Fonts/NotoSansSC-VF.ttf")
chars=''.join(chr(i) for i in range(32,127))+'×–−… ·：，。！、放映加入一起看控制播放暂停停止个人音量静音返回重连快进快退继续开声收起画面秒视频链接同步加载空请稍后重试超时错误网络地址无效关闭房间直播本地缓冲失败当前没有就绪共享点此版本点击屏幕输入换片'+''.join((folder/k).read_text(encoding='utf-8-sig') for k in ['Runtime/NagiCinema.cs','Editor/NagiCinemaBuilder.cs'])
chars=set(ord(c) for c in chars if ord(c)>31)
missing=chars-set(font.getBestCmap())
print("Unsupported",''.join(chr(x) for x in sorted(missing)))
options=subset.Options()
options.name_IDs=['*'];options.name_languages=['*'];options.layout_features=[]
ss=subset.Subsetter(options);ss.populate(unicodes=chars);ss.subset(font)
font=instantiateVariableFont(font,{'wght':530},inplace=True)
for r in font['name'].names:
    if r.nameID in (1,3,4,6,16,17):
        r.string=({1:'Nagi Cinema',3:'Nagi Cinema Regular',4:'Nagi Cinema',6:'NagiCinema',16:'Nagi Cinema',17:'Regular'}[r.nameID]).encode(r.getEncoding())
font.save(folder/'Art/NagiCinema.ttf')
print('glyphs',len(font.getBestCmap()))
