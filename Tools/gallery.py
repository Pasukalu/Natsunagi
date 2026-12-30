"""Generate a portable album; use delivered camera renders unmodified."""
from pathlib import Path
from html import escape
import json, re, subprocess
root=Path(__file__).resolve().parents[1]
plan=json.loads((root/'Natsunagi/Assets/Nagi/Editor/Plan.json').read_text(encoding='utf-8-sig'))
shots={int(s['n'].split()[0]):s['n']+'.jpg' for s in plan['camera']}
coast=(root/'Natsunagi/Assets/Nagi/Editor/NagiCoast.cs').read_text('utf-8-sig')
for name in re.findall(r'View\("(\d+ [^"]+)"',coast):
    shots[int(name.split()[0])]=name+'.jpg'
groups=[
('到站','站台与末班车',[(1,'一场阵雨过后'),(2,'夏凪邮便局'),(22,'踏出车站'),(29,'海岸线的钟'),(30,'下一班车'),(7,'平交道'),(36,'星之滨方向'),(37,'空车厢'),(38,'靠窗的座位'),(39,'驾驶台'),(40,'逆光的吊环'),(3,'退潮时分')]),
('邮局','热茶与七月手记',[(4,'窗边四席'),(14,'木托盘上的茶点'),(25,'海 · 青花瓷'),(26,'空 · 白瓷'),(27,'第一封　晚到的列车'),(33,'第二封　窗台上的信'),(34,'第三封　两只茶杯'),(35,'末页　寄往明年'),(28,'岛上小书架'),(5,'柜台与蜜瓜苏打'),(16,'信件分拣格'),(75,'柜台上的暖光'),(76,'值班的小麦'),(77,'猫与斜阳'),(21,'窗外的海'),(11,'明信片墙'),(15,'本地设置'),(6,'双人休息区'),(23,'红邮筒'),(19,'邮局门外')]),
('集章','一本散步帖，四枚印章',[(64,'从入口右侧取书'),(65,'一 · 迟到的信'),(66,'二 · 风经过时'),(67,'三 · 柠檬刨冰'),(68,'四 · 雨声停了'),(69,'风铃庭院的印台')]),
('庭院','木桥与汐音庭院',[(41,'沿着木桥'),(42,'朝颜'),(43,'风铃下的愿望'),(44,'夏日树荫'),(56,'小巷尽头'),(57,'借景的圆窗'),(58,'竹筧与石钵'),(59,'澪的短笺'),(60,'池里的锦鲤'),(62,'在这里歇脚'),(63,'庭院晚照'),(61,'石灯亮了'),(45,'月下风铃')]),
('渔港','风待小路与南码头',[(50,'转身前往旧港'),(46,'风待小路'),(47,'手摇刨冰店'),(48,'白浪陶房'),(54,'瓷器陈列架'),(49,'蓝染门帘'),(51,'汐见船具店'),(53,'积水里的夕照'),(52,'巷灯'),(55,'南岸步道'),(74,'渔具与晒架'),(71,'第八夏凪丸'),(70,'望向南港'),(72,'常夜灯'),(73,'潮汐的夜晚')]),
('近景','邮差的日常',[(121,'红色邮车'),(122,'濑户内柠檬'),(136,'分拣台上的信'),(137,'柜台一角'),(86,'桌扇吹过柜台'),(85,'自选一罐饮料'),(123,'睡前读物'),(124,'金鱼团扇'),(138,'写给明天的愿望'),(139,'手绘玻璃风铃'),(80,'绿荫下的池塘'),(81,'枫树下'),(94,'西侧围墙'),(95,'水边的石头'),(91,'庭院的最后一束光')]),
('沿岸','驾驶台与远岛',[(82,'终点站'),(96,'北行电车'),(83,'驾驶席前窗'),(84,'雨刷开关'),(98,'隧道口'),(78,'海峡对岸'),(93,'南港民居'),(79,'涨潮时'),(87,'栈桥望远镜'),(88,'远岛'),(97,'守灯人的屋子'),(89,'海风与白帆'),(90,'暮色中的海峡'),(99,'海岸夜灯'),(92,'灯塔值夜')]),
('浅滩','沿台阶走入海水',[(100,'栈桥下海口'),(101,'靠在泳圈上'),(104,'水下鱼群'),(105,'南港石阶'),(102,'浅礁与浮标'),(103,'潮水里的晚霞')]),
('入夜','从晴空到星夜',[(24,'走向海面'),(13,'从栈桥回望'),(8,'尽头的长椅'),(17,'望向星之滨'),(31,'落日'),(32,'晚茶'),(12,'最后一封信'),(18,'栈桥的灯串'),(9,'海上星夜'),(20,'午夜茶室'),(10,'晚安')])]
groups.append(('花火','夏夜最后一班船',[(125,'按下栈桥桌边的按钮'),(130,'从长椅望去'),(126,'第一轮花火'),(128,'水面倒影'),(127,'金雨'),(129,'终场')]))
water_titles=['南岸的云影','雨停后的石灯','水里的风待小路','暮色沿着街角走','夜灯','车站前的水洼','漁協的四只箱子','渔具台','系紧的麻绳','两扇屋檐之间','蓝染门口的绣球','长椅旁的白花','锦鲤与天光','左手边的车窗','海风里的栏柱','第八夏凪丸的船舷','栈桥下方','远处的晚霞','跨越铁轨','沿桥望向隧道','邮筒下的水光','帆和灯塔','南港泊船','积水边的石板']
water=sorted((root/'Gallery'/'Line').glob('*.jpg'))
assert len(water)==len(water_titles) and [int(f.stem[:2]) for f in water]==list(range(1,25))
for j,f in enumerate(water,140):shots[j]='Line/'+f.name
groups.insert(1,('雨后','云影落在街角和海面',[(j,t) for j,t in enumerate(water_titles,140)]))
west=sorted((root/'Gallery'/'West').glob('*.jpg'))
west_names=['踏上潮见台','从西栈桥回望','等风的双人座','南港出张所','归港以后','最后一班渡船','夜灯指路','潮汐黑板','海边的长椅','海面下的桩影']
assert len(west)==len(west_names)==10
for j,f in enumerate(west,164):shots[j]='West/'+f.name
groups.insert(1,('西栈桥','潮见台与南港渔协',[(j,t) for j,t in enumerate(west_names,164)]))
assert sorted(k for _,_,ls in groups for k,_ in ls)==sorted(shots)
play=sorted((root/'QA/InPlay').glob('*.jpg'))
labels=['取书后的玩家视角','纸页翻动','第二枚纪念章','集齐四枚章','青杯 · 加速','青杯 · 回摆','青杯 · 静置','青杯 · 倾斜 18°','白杯 · 加速','白杯 · 回摆','白杯 · 静置','白杯 · 倾斜 18°','手记翻页']
if len(play)==len(labels):
    groups.append(('实测','ClientSim 运行画面',[(-i,t) for i,t in enumerate(labels,1)]))
    for i,p in enumerate(play,1):shots[-i]='../QA/InPlay/'+p.name
def live(tab,title,frames):
    entries=[]
    for path,caption in frames:
        jpg=root/'QA'/(path+'.jpg')
        assert jpg.is_file(),jpg
        key=-1+min(shots)
        shots[key]='../QA/'+path+'.jpg'
        entries.append((key,caption))
    groups.append((tab,title,entries))
live('操作','从大厅到卧室',[
    ('SeaGlass/Play/01 Handset','从上沿提起面板'),('OnFoot/Carry','随身携带'),('OnFoot/Placed','把面板悬在床边'),
    ('SeaGlass/Play/02 Lobby reflection','大厅明信片墙'),('SeaGlass/Play/03 Bedroom reflection','卧室独立镜面'),('SeaGlass/Play/04 Bedroom print','关镜后恢复挂画'),
    ('OnFoot/Journal','翻到下一篇手记'),('OnFoot/Tea','端起白瓷杯'),('OnFoot/TeaSip','第一口茶后'),
    ('SeaGlass/Play/05 Oscillator','转动的扇叶'),('OnFoot/Melon','蜜瓜苏打'),('SeaGlass/Play/06 Tray','取货口'),
    ('SeaGlass/Play/07 Optics','镜中灯塔'),('SeaGlass/Play/08 Optics','追踪第一艘帆船'),('SeaGlass/Play/09 Optics','追踪第二艘帆船')])
live('铁道','过道口，走到隧道前再回来',[
    ('OnFoot/RailCrossing','在两轨之间望向海上铁桥'),('OnFoot/TunnelReturn','隧道口回望邮局'),
    ('OnFoot/SouthReturn','从南边踏上木阶'),('OnFoot/NorthReturn','从电车这一侧走回站台')])
live('海边','从栈桥走到水里',[
    ('OnFoot/JettySteps','走下木阶'),('OnFoot/JettyRings','两只泳圈'),('OnFoot/JettySeated1','坐在水面上'),
    ('OnFoot/HarbourSteps','另一处入口'),('OnFoot/HarbourTide','涉水看海底'),('OnFoot/HarbourSeated2','南港的海风'),
    ('OnFoot/FestivalCase','玩家眼中的开关'),('OnFoot/Night2','花火升空'),('OnFoot/Night5','终场前的海面')])
live('树荫','窗边、树下与水面',[
    ('Summer/Close/14 Morning','早上的卧室'),('Summer/Close/01 Sill','帘边与窗台'),('Summer/Close/02 Pleats','灯旁的褶裥'),
    ('Summer/Close/13 Lantern fish','团扇上的金鱼'),('Summer/Close/11 Lamplight','枕边灯'),('Summer/Close/15 Blue shade','栈桥边的树影'),
    ('Summer/Close/07 Laurel','顺着树干往上看'),('Summer/Close/09 Walkway','穿过木廊'),('Summer/Close/08 Maple','廊外新绿'),
    ('Summer/Close/03 Branches','枫树与圆窗'),('Summer/Close/04 Canopy','叶隙里的一小片天'),('Summer/Close/16 Below the bough','伸向檐外的枝条'),
    ('Summer/Close/10 Porcelain','缘侧两盏茶'),('Summer/Close/05 Lantern','池畔锦鲤'),('Summer/Close/06 Bloom','石岸边的睡莲'),
    ('Summer/Close/12 At the pier','灯笼上的青苔'),('Summer/Close/17 Gate lantern','庭门前的石灯'),
    ('Summer/Close/18 Lane lantern','小径夜灯'),('Summer/Close/19 Pond lantern','池岸余晖')])
live('日常','把信寄出去，回来喝杯茶',[
    ('Summer/Play/11 Mailbox','信封滑进邮筒'),('Summer/Play/08 Sprinkle','撒一把鱼食'),('Summer/Play/09 Shoal','循着水纹游来'),
    ('Summer/Play/10 Scales','池里的红白花纹'),('Summer/Play/12 Sencha','坐到圆窗旁喝煎茶'),
    ('Summer/Play/01 Hem','茶室的窗帘下摆'),('Summer/Play/02 Tea closed','拉上茶室窗帘'),('Summer/Play/03 Privacy','卧室的另一对帘子'),
    ('Summer/Play/04 Lamps out','关掉床头灯'),('Summer/Play/05 Uchiwa','取下金鱼团扇'),('Summer/Play/06 Squeeze Plum','捏一下梅色床铺的枕头'),
    ('Summer/Play/06 Squeeze Tide','再试试另一只'),('Summer/Play/07 After play','松手后落回床上')])
head='''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>雨后夏凪　｜　夏凪郵便局</title>
<style>
*{box-sizing:border-box}html{background:#faf6ec;color:#28263a;scroll-padding-top:5rem;scroll-behavior:smooth}
body{margin:0;font:16px/1.65 "Yu Gothic UI","Microsoft YaHei",sans-serif}
main,header,footer,.strip{width:min(1420px,92%);margin:auto}
header,footer,nav,.strip,section h2,figcaption,.bar,.cap{display:flex;align-items:center;justify-content:space-between;gap:.7em}
header{padding:1.3rem 0}.brand{font:700 23px "Yu Mincho","SimSun",serif;letter-spacing:.1em}.brand b{font:700 25px serif;color:#bd3b22;margin-right:.5em}
small,i,.sub,.no{font:12px/1.6 Georgia,serif;letter-spacing:.12em;font-style:normal}
header small,.no{color:#a83c26}.hero{position:relative;overflow:hidden;background:#20283d}
.hero>img{display:block;width:100%;height:clamp(340px,44vw,640px);object-fit:cover;object-position:center 47%}
.hero:after{content:"";position:absolute;inset:0;background:linear-gradient(0deg,#101925ef,#10192566 32%,transparent 66%);pointer-events:none}
.title{position:absolute;bottom:7%;left:4%;right:4%;z-index:2;color:white}
h1,h2{font-family:"Yu Mincho","Songti SC","SimSun",serif}h1{line-height:1.35;font-size:clamp(34px,5vw,68px);font-weight:500;letter-spacing:.12em;margin:.1em 0 .15em}
.bar{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;font-size:14px}
.bar span{grid-column:1/-1;font-size:16px;text-shadow:0 1px 4px #111a27;margin:0 0 10px}
.bar a{padding:.78em .2em;background:#fff9ebf5;color:#372b27;text-decoration:none;letter-spacing:.02em;text-align:center;white-space:nowrap}
.bar a:hover{background:white;text-decoration:underline;text-underline-offset:.3em}
#compare{background:#a63422;color:#fffaf2}
#pierwalk{background:#12535a;color:#fffcf4}#picture{touch-action:pan-y pinch-zoom}
a{color:inherit;text-underline-offset:.3em;cursor:pointer}button{font:inherit;cursor:pointer;border:0;color:inherit;background:none;padding:.5rem .8rem}
nav{position:sticky;top:0;z-index:4;background:#faf6ecf7;border-bottom:1px solid #cabfa9}
.strip{justify-content:flex-start;gap:clamp(1em,2.05vw,2rem);padding:1rem 0;overflow:auto;white-space:nowrap;scrollbar-width:thin}
.strip a{text-decoration:none}.strip a:hover,.strip .active{color:#ae3119;text-decoration:underline;text-underline-offset:.55em}
.strip small{margin-left:auto}section{margin:4.4em 0}
h2{font-size:clamp(22px,2.2vw,35px);font-weight:500;margin:0 0 .93em;border-top:1px solid #9faaa1;padding-top:.56em}
h2 i{font-size:.49em;color:#ae3119}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.5em 1.15em}
figure{margin:0}figure a{display:block;background:#e7e2d7;overflow:hidden}
figure img{display:block;aspect-ratio:16/9;object-fit:cover;width:100%;transition:transform .4s ease}
figure a:hover img{transform:scale(1.035)}figcaption{padding-top:.58em;font-size:14px}
.no{font-size:13px}footer{border-top:1px solid #9faaa1;padding:1.5rem 0 3.5rem;font-size:14px}
dialog{background:#111522;color:#fffefa;border:0;padding:0;width:100%;max-width:none;height:100%;max-height:none}
dialog::backdrop{background:#111522}dialog[open]{display:flex;flex-direction:column;align-items:center;justify-content:center}
#picture,video{display:block;max-width:97vw;max-height:86vh;object-fit:contain}dialog .cap{width:min(1360px,96vw);padding:.55rem 0}
dialog [hidden]{display:none!important}dialog button{font-size:20px}dialog a{font-size:.88rem}
#chapters{width:min(1360px,96vw);display:flex;overflow-x:auto;flex-shrink:0;gap:.6rem;white-space:nowrap}
#chapters button{font-size:14px;padding:.35em .65em;border-bottom:2px solid transparent}
#chapters button[aria-current],#chapters button:hover{color:#ffce97;border-color:#ffce97}
#screen{max-height:calc(100dvh - 8rem)}
#screen.proof{max-height:calc(100dvh - 11.5rem)}
#frames{width:min(1360px,96vw);display:flex;gap:8px;align-items:center;flex-shrink:0;padding:4px 0;border-top:1px solid #fffcf42b}
#frames button,#speed{font-size:14px;line-height:1.35;padding:7px 11px;background:#233546;color:#fff9ee;border:none;border-radius:4px;white-space:nowrap}
#frames button:hover,#frames button:focus-visible,#speed:focus-visible{background:#3a5c6d;color:white}
#frames output{color:#a9eadf;font:15px/1.3 Consolas,monospace;min-width:89px;text-align:center}
#frames #speed{margin-left:auto}#frames .jump{color:#fed5ac}
#frames button:focus-visible,#speed:focus-visible,button:focus-visible,.bar a:focus-visible{outline:2px solid #ffce97;outline-offset:2px}
@media(max-width:1220px){.bar{grid-template-columns:repeat(3,minmax(0,1fr))}.strip small{display:none}.bar span{width:100%;margin-bottom:3px}.bar a{padding:.6em .15em}.hero:after{background:linear-gradient(0deg,#111b2ae0,transparent 87%)}}
@media(max-width:910px){.bar{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.bar span{grid-column:1/-1}.bar a{padding:.55em .15em;text-align:center;white-space:nowrap;letter-spacing:0}}
@media(max-width:610px){.bar{grid-template-columns:repeat(2,minmax(0,1fr))}.hero>img{height:400px}.cap{gap:.45rem}#frames{gap:5px;flex-wrap:wrap}#frames button,#speed{padding:6px;font-size:13px}#frames output{font-size:13px;min-width:74px}#frames{display:grid;grid-template-columns:1fr auto 1fr 1fr;gap:5px}
#atPier{grid-column:1/3;grid-row:2}#atSail{grid-column:3/5;grid-row:2}
#frames #speed{margin:0;width:100%;padding:6px 1px}
#resume{font-size:13px;padding:.32em;white-space:nowrap;color:#a9eadf}
#screen.proof{max-height:calc(100dvh - 13.5rem)}}
@media(max-width:380px){.bar a{font-size:11.5px}.bar a,.bar span{letter-spacing:-.025em}header .brand b{margin-right:.22em}header a{font-size:12px!important}.cap{font-size:12px!important}#name{overflow-wrap:anywhere}}
#picture{max-height:min(86vh,calc(100dvh - 5rem))}
@media(min-width:901px){.grid:has(figure:nth-child(4):last-child){grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.strip small{display:none}.cap{font-size:13px}}
@media(max-width:610px){.grid{grid-template-columns:1fr}.strip{font-size:14px;gap:20px}.brand{font-size:17px}header small{font-size:10px}.bar{font-size:13px}section{margin:2.6em 0}h2 i{display:none}dialog button{padding:.36em}.hero:after{background:linear-gradient(0deg,#161526fa,#16152681 54%,transparent 99%)}}
.sub a{display:inline-block;text-decoration:none;background:#fff9ebf5;color:#20283d;padding:.4em .85em;letter-spacing:.04em;font:600 14px/1.5 "Yu Gothic UI","Microsoft YaHei",sans-serif}
.sub a:hover,.sub a:focus-visible{background:#fff;color:#a63422;text-decoration:underline}
.sub a+a{margin-left:.5em}
@media(max-width:400px){.sub a{font-size:12px;letter-spacing:0;padding:.3em .45em}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}figure img{transition:none}}
</style></head>
<body id="top"><header><div class="brand"><b>〒</b>夏凪郵便局</div><a href="Map.html" style="color:#a83c26;font-size:14px">散步地图与试听　↗</a></header>
<main><div class="hero"><img src="02 Post office.jpg" alt="夏凪邮局门外的红邮筒与雨后站台">
<div class="title"><div class="sub"><a id="wind" href="Wind.mp4">▶　云的流动 · 原速 26″</a><a href="Details.html">门廊与花坛对照 ↗</a></div><h1>雨后夏凪</h1>
<div class="bar"><span>沿站台走到海边，去听屋檐下的风铃。</span><a id="hanabi" href="Hanabi.mp4">▶　花火原声　00′31″</a><a id="compare" href="Compare.mp4">▶　前后对照　00′18″</a><a id="pierwalk" href="PierWalk.mp4">▶　栈桥横移　00′08″</a><a id="coast" href="AfterRain.mp4">▶　雨后南港　01′00″</a><a id="play" href="Play.mp4">▶　互动　00′28.8″</a><a id="movie" href="Natsunagi.mp4">▶　漫游　01′55.5″</a></div></div></div></main>
<nav><div class="strip">'''
tail='''</main><footer><span>夏凪郵便局　·　Unity 场景与 ClientSim 实录</span><a href="#top">回到站台 ↑</a></footer>
<dialog id="viewer" aria-label="浏览原图或视频">
<img id="picture" alt=""><video id="screen" preload="none" controls playsinline hidden></video>
<div id="chapters" role="group" aria-label="跳到影片章节" hidden></div>
<div id="frames" role="group" aria-label="逐帧复看" hidden>
<button id="backFrame" aria-label="上一帧">‹ 上一帧</button>
<output id="position" aria-label="画面时间" aria-live="off">00:00.000</output>
<button id="nextFrame" aria-label="下一帧">下一帧 ›</button>
<button class="jump" id="atPier">12 秒 · 栈桥</button><button class="jump" id="atSail">16 秒 · 帆船</button>
<select id="speed" aria-label="播放速度"><option value=".25">0.25×</option><option value=".5">0.5×</option><option value="1" selected>1×</option></select>
</div>
<div class="cap"><button id="prev" aria-label="上一张">←</button><span id="name"></span><button id="next" aria-label="下一张">→</button>
<button id="resume" aria-label="继续播放" hidden>▶ 继续</button><a id="source" target="_blank" rel="noopener">原文件</a><button id="close" aria-label="关闭">×</button></div></dialog>
<script>
const $=id=>document.getElementById(id),items=Array.from(document.querySelectorAll("figure a")),dlg=$("viewer"),image=$("picture"),video=$("screen");
let current=0;
const chaptersBar=$("chapters"),times=[[0,"到站"],[14,"茶水回摆"],[17.5,"翻书"],[21,"小麦"],[24.5,"盖章"],[31.5,"风铃"],[42,"小路"],[52.5,"锦鲤"],[59.5,"浅滩"],[63,"夕照"],[73.5,"星夜"],[80.5,"海上花火"],[112,"晚安"]];
const coastal=['风待小路','云影','树梢','绣球','白花','堆箱','渔具','驾驶台','铁轨','锦鲤','栈桥','白帆','雨后夕照','西栈桥','登台','双人座','回望','水线','归港','夜灯'].map((v,i)=>[i*3,v]);
const actions=[[0,"茶室"],[2.4,"拉帘"],[4.8,"投信"],[7.2,"汐音庭院"],[9.6,"投喂"],[12,"锦鲤"],[14.4,"煎茶"],[16.8,"团扇"],[19.2,"捏枕头"],[21.6,"松手"],[24,"卧室"],[26.4,"调灯"]];
function setChapters(list){
chaptersBar.replaceChildren();
list.forEach(([time,label])=>{
 const btn=document.createElement("button");
 btn.textContent=String(Math.floor(time/60)).padStart(2,"0")+":"+String(Math.floor(time%60)).padStart(2,"0")+' '+label;
 btn.onclick=()=>{video.currentTime=time;video.play().catch(()=>{});};
 chaptersBar.appendChild(btn);
});
chaptersBar.scrollLeft=0;
video.ontimeupdate=()=>list.forEach(([t],i)=>{
 const btn=chaptersBar.children[i];
 if(video.currentTime>=t && (i+1===list.length||video.currentTime<list[i+1][0]))btn.setAttribute("aria-current","true");
 else btn.removeAttribute("aria-current");
});
}
const films=[
 ["wind","云的流动 · 真实速度 · 无声",[[0,"出站"],[5,"海面"],[12,"夕照"],[19,"星夜"]]],
 ["movie","雨后夏凪 · ClientSim",times],
 ["play","夏日互动 · ClientSim",actions],
 ["coast","云影与潮汐 · ClientSim",coastal],
 ["hanabi","海上花火 · 游戏原声",[[0,"入夜"],[3,"第一发"],[10,"连发"],[18,"海上花束"],[24,"终幕"]]],
 ["compare","早期版本对照 · 无声",[[0,"终点信号牌"],[4,"旧云层 · 16 倍速"],[10,"栈桥"],[14,"帆船"]]],
 ["pierwalk","栈桥横移 · ClientSim · 无声",[[0,"走向浮标"],[2.2,"折返"],[4.1,"再次横移"],[6,"走回木阶"]]]
];
// These two films use a constant 60 Hz time base. Seek inside the
// selected frame instead of directly on an H.264 presentation boundary.
let requested=null,playingFrame=null,tickHandle=null;
function displayFrame(index){
 const i=Math.max(0,Math.min(Math.round(video.duration*60||1080)-1,index));
 playingFrame=i;
 const ms=Math.round(i*1000/60);
 $("position").value="00:"+String(Math.floor(ms/1000)).padStart(2,"0")+"."+String(ms%1000).padStart(3,"0");
}
function stopFrameClock(){
 if(tickHandle!=null&&video.cancelVideoFrameCallback)video.cancelVideoFrameCallback(tickHandle);
 tickHandle=null;
}
function frameClock(){
 stopFrameClock();
 if($("frames").hidden||video.paused||!video.requestVideoFrameCallback)return;
 tickHandle=video.requestVideoFrameCallback((_,meta)=>{
   tickHandle=null;
   if(!video.paused){displayFrame(Math.round(meta.mediaTime*60));frameClock();}
 });
}
function seekFrame(index){
 if(!Number.isFinite(video.duration)||$("frames").hidden)return;
 video.pause();video.controls=false;$("resume").hidden=false;
 requested=Math.max(0,Math.min(Math.round(video.duration*60)-1,index));
 video.currentTime=(requested+.25)/60;
 displayFrame(requested);
}
function stepFrame(dir){seekFrame((requested??playingFrame??Math.floor(video.currentTime*60))+dir);}
$("backFrame").onclick=()=>stepFrame(-1);
$("nextFrame").onclick=()=>stepFrame(1);
$("atPier").onclick=()=>seekFrame(720);
$("atSail").onclick=()=>seekFrame(960);
$("speed").onchange=()=>{video.playbackRate=Number($("speed").value);};
$("resume").onclick=()=>video.play().catch(()=>{video.controls=true;});
video.addEventListener("play",()=>{requested=null;video.controls=true;$("resume").hidden=true;frameClock();});
video.addEventListener("pause",stopFrameClock);
video.addEventListener("seeked",()=>{
 if($("frames").hidden)return;
 const i=Math.floor(video.currentTime*60+.0001);
 if(video.paused)requested=i;
 displayFrame(i);
});
video.addEventListener("timeupdate",()=>{
 if(!$("frames").hidden&&!video.requestVideoFrameCallback&&!video.paused)displayFrame(Math.floor(video.currentTime*60));
});
function openItem(n){
const movie=n<0;
video.controls=true;$("resume").hidden=true;
chaptersBar.hidden=!movie;
current=n;image.hidden=movie;video.hidden=!movie;$("next").hidden=movie;$("prev").hidden=movie;
const film=films[-n-1];const el=movie?$(film[0]):items[n];$("source").href=el.href;
const proof=movie&&(film[0]==="compare"||film[0]==="pierwalk");
$("frames").hidden=!proof;video.classList.toggle("proof",proof);
$("atPier").hidden=$("atSail").hidden=!proof||film[0]!=="compare";
if(movie){requested=null;playingFrame=null;$("speed").value="1";setChapters(film[2]);video.src=el.href;video.playbackRate=1;
if(proof)displayFrame(0);$("name").textContent=film[1];video.play().catch(()=>{});}
else{image.alt=el.firstElementChild.alt;image.src=el.href;$("name").textContent=(n+1)+" / "+items.length+"　"+image.alt;}
if(!dlg.open){dlg.showModal();document.documentElement.style.overflow="hidden";}
}
function shift(d){if(current>=0)openItem((current+d+items.length)%items.length)}
if(dlg.showModal){
items.concat(films.map(f=>$(f[0]))).forEach((a,i)=>a.onclick=e=>{if(!e.ctrlKey&&!e.metaKey&&!e.shiftKey){e.preventDefault();openItem(i>=items.length?items.length-i-1:i)}});
let touch=null;
image.addEventListener("touchstart",e=>{touch=e.touches.length===1?e.touches[0]:null},{passive:true});
image.addEventListener("touchcancel",()=>{touch=null},{passive:true});
image.addEventListener("touchend",e=>{
 if(!touch||e.touches.length)return;
 const dx=e.changedTouches[0].clientX-touch.clientX,dy=e.changedTouches[0].clientY-touch.clientY;
 touch=null;
 if(Math.abs(dx)>50&&Math.abs(dx)>Math.abs(dy)*1.6)shift(dx<0?1:-1);
},{passive:true});
$("close").onclick=()=>dlg.close();$("prev").onclick=()=>shift(-1);$("next").onclick=()=>shift(1);
dlg.addEventListener("click",e=>{if(e.target===dlg)dlg.close()});
dlg.addEventListener("close",()=>{stopFrameClock();video.pause();video.removeAttribute("src");video.load();document.documentElement.style.overflow="";});
document.addEventListener("keydown",e=>{
 if(!dlg.open||e.altKey||e.ctrlKey||e.metaKey)return;
 if(current<0){
  if(!$("frames").hidden&&e.target!==$("speed")&&(e.key===","||e.key===".")){
   e.preventDefault();stepFrame(e.key===","?-1:1);
  }
  return;
 }
 if(e.key==="ArrowLeft"||e.key==="ArrowRight"){
  e.preventDefault();shift(e.key==="ArrowLeft"?-1:1);
 }
});
}
const links=document.querySelectorAll(".strip a"),chapters=document.querySelectorAll("section");
function update(){let n=0;chapters.forEach((s,i)=>{if(s.getBoundingClientRect().top<innerHeight*.4)n=i});links.forEach((a,i)=>a.classList.toggle("active",n===i))}
window.addEventListener("scroll",update,{passive:true});update();
</script></body></html>'''
previews=root/'Gallery'/'Preview'
previews.mkdir(exist_ok=True)
sources=[(root/'Gallery'/file).resolve() for file in shots.values()]
missing=[str(p) for p in sources if not p.is_file()]
if missing:raise FileNotFoundError(missing)
subprocess.run(['pwsh.exe','-NoProfile','-File',
                str(root/'Tools'/'AlbumPreviews.ps1')],check=True)
out=[head]
for i,(tab,_,_) in enumerate(groups,1):out.append(f'<a href="#s{i}">{tab}</a>')
out.append(f'<small>{len(shots)} FRAMES　/　SUMMER</small></div></nav><main>')
for i,(tab,title,items) in enumerate(groups,1):
    out.append(f'<section id="s{i}"><h2>{title}<i>{i:02d}　/　{len(items):02d} 张</i></h2><div class="grid">')
    for n,caption in items:
        url=escape(shots[n]);label=f'{n:02}' if n>0 else 'P'+str(-n).zfill(2)
        thumb=previews/Path(shots[n]).name
        assert thumb.exists(),thumb
        out.append(f'<figure><a href="{url}"><img loading="lazy" decoding="async" alt="{caption}" width="896" height="504" style="height:auto" src="Preview/{escape(thumb.name)}"></a><figcaption>{caption}<span class="no">{label}</span></figcaption></figure>')
    out.append('</div></section>')
out.append(tail)
(root/'Gallery'/'index.html').write_text('\n'.join(out),encoding='utf8')
print('Album:',len(shots),'images in',len(groups),'sections')
import walk_map
