"""Offline guide drawn from the walk test waypoints and scene colliders."""
from pathlib import Path
import json, math, random
root=Path(__file__).resolve().parent.parent
gallery=root/'Gallery'
plan=json.loads((root/'Natsunagi/Assets/Nagi/Editor/Plan.json').read_text(encoding='utf-8-sig'))
walk={p['n']:p['points'] for p in plan['paths']}
pier=walk['Spawn to pier']
post=pier[:2]+walk['Post and tea'][1:2]
tea=post+walk['Post and tea'][2:3]
outside=tea+walk['Post and tea'][3:5]
mail=tea+[(.43,1.7),(-4.41,1.693),(-5.991,.456),(-4.41,1.696),(.43,1.693),(.947,3.907),(1.357,4.993),(3.484,5.023)]
port=walk['Platform to the port']
lane=port[:3]+walk['Kazemachi alley'][1:]
court=lane+walk['Garden stepping stones'][1:2]
pond=court+walk['Pond to south quay'][1:3]
def pos(obj):
    x,y,z=obj['p']
    return x,z
def at(name):
    return pos(next(p for p in plan['pickups'] if p['n']==name))
def sea(i):
    return [(x,z) for x,y,z in plan['lagoons'][i]['points']]
stamps=list(map(pos,plan['seals']))
stops=[
 ('邮局取书','进邮局后向右看，窗下就是散步帖。拿起书，在印台旁再点一下，盖好第一枚章。',64,stamps[0],post+walk['Get the book']),
 ('风铃之庭','从茶室穿到红邮筒一侧，左转沿屋檐过木桥。在长椅旁向右看，印台就在栏杆边。',69,stamps[1],outside+walk['Wind chime boardwalk']+walk['Wind chime seats'][1:5]+walk['Stamp the bell']),
 ('风待小路','回到站台，背向栈桥沿铁轨走。看见「風待ち小路」牌子后右转，沿石板路找到店前的印台。',46,stamps[2],lane[:5]+walk['Stamp the lane'][1:]),
 ('汐音之庭','穿过小路尽头的庭门，走到踏石旁左转。沿池边小径找到竹篱边的最后一枚章。',56,stamps[3],pond+walk['Stamp the garden'][1:]),
 ('窗边茶席','进邮局后向右走到窗边。青花杯和白瓷杯都能端起来，手记左右两页分别往前、往后翻。',4,at('Hold Umi'),tea+walk['Tea aisle'][1:]),
 ('双人卧室','进门向左，穿过布帘。拉绳合上窗帘，点灯调亮度。床头能召回个人面板。',6,at('Hold Pillow Plum'),post+walk['Quiet room'][1:4]),
 ('红邮筒','先到柜台的小麦旁取信，再沿窗边折返，走到海边的木廊。到红邮筒正面再用一次信封。',23,pos(plan['slot']),mail),
 ('电车驾驶台','沿站台迎海走到靠邮局的车门，向右上车。前窗下方的红开关可以启动雨刷。',39,pos(plan['wipers'][0]),pier[:2]+walk['Board the train']),
 ('池边喂鱼','穿过风待小路，进庭门向左走。点画着红鱼的木架上那只小碗，等水纹散开，再看鱼群。',60,pos(next(t for t in plan['comfort'] if t['index']==3)),pond+walk['Pond to south quay'][3:4]+[(-11.178,-16.182)]),
 ('圆窗茶桌','从庭门踏上石板，靠右走到木廊前。松叶煎茶、玄米茶和澪的短笺都放在圆窗前的矮桌上。',59,at('Hold Sencha'),court+walk['Garden stepping stones'][2:4]+[(-13.38,-11.756)]),
 ('栈桥花火','沿栈桥直走到底。点桌上的红按钮，抬头看海面上方。演出持续约半分钟，再点一次可提前结束。',125,pos(plan['festival']),pier),
 ('栈桥浅滩','走到栈桥尽头后向右转，沿木阶下水。浮标内有两个泳圈，可坐下看海，沿原路上岸。',100,sea(0)[2],pier+sea(0)[:3]),
 ('南港浅滩','背向栈桥，沿站台边的石板路直走到南港。常夜灯一侧有石阶，下水后转向右边的泳圈。',105,sea(1)[2],port+sea(1)[:3]),
 ('海上铁道','背向栈桥，走到风待小路口，向左从两根黄黑柱之间下木坡。沿铁轨向右走约 30 米到隧道口。回来时从道口木坡或两侧踏步上岸。','Line/19 Crossing.jpg',(9.005,-13.16),port[:3]+[(6.89,-13.16),(9.005,-13.16)]),
 ('音乐面板','进邮局后向左，走到明信片墙边。点面板右上角的「音楽 / BGM」暂停或继续播放，左下角的「海浪」单独控制环境声。没找到面板时，点下方的召回键。',15,pos(plan['remote']),post+walk['Mirror'][1:]),
 ('渔协窗口','沿南港岸线向西走。三人长椅后的红招牌下，能读到当天的潮汐和归港消息。','West/04 Tide office.jpg',(-4.05,-19.6),port+[(-4.05,-21.1),(-4.05,-20.64)]),
 ('潮见台','经过渔协窗口，沿岸走到西端。朝海走上黄色扶手间的 14 级踏步，棚下可以坐两个人。','West/01 West pier.jpg',(-13.19,-27.42),port+walk['Landing and bench'][1:]+[(-14.323,-20.97),(-14.323,-28.61),(-13.19,-28.61)])]
def xy(p):return round((21+p[0])*16,1),round((27-p[1])*16,1)
def points(seq):return ' '.join('%g,%g'%xy(v) for v in seq)
def path(seq,color,width,extra=''):
    return f'<polyline fill="none" points="{points(seq)}" stroke="{color}" stroke-linecap="round" stroke-linejoin="round" stroke-width="{width}" {extra}/>'
svg=['''<svg viewBox="0 0 672 992" role="group" aria-label="从站台出发的散步地图">
<defs>
<linearGradient id="tide" x1="0" x2=".7" y1="0" y2="1"><stop stop-color="#aadfd8"/><stop offset="1" stop-color="#6ab0c4"/></linearGradient>
<pattern id="waves" width="72" height="44" patternUnits="userSpaceOnUse"><path d="M5 12q6 5 12 0q6 5 12 0M42 30q6 5 12 0q6 5 12 0" stroke="#ecffed" opacity=".38" stroke-width="2" fill="none"/></pattern>
<pattern id="deck" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#edc796"/><path d="M0 0H8" stroke="#b39269"/></pattern>
<pattern id="tiles" width="16" height="8" patternUnits="userSpaceOnUse"><rect width="16" height="8" fill="#537381"/><path d="M0 0H16M4 0V8" stroke="#a7bfbb" opacity=".5"/></pattern>
</defs>
<rect width="672" height="992" fill="url(#tide)"/><rect width="672" height="992" fill="url(#waves)"/>''']
palette={'West pier deck':'url(#deck)','Lookout stairs':'url(#deck)','Quay':'#f4e3bf','Port and garden paths':'#f1dfb8','Floor':'#fffbdf','Futon':'#d88774','Counter':'#b88463','Veranda':'url(#deck)','Wind garden deck':'url(#deck)','Pier':'url(#deck)','Machiya wall':'url(#tiles)','Garden veranda':'url(#deck)','Carriage floor':'#457771','Flower bed':'#86aa68','Jetty ramp':'url(#deck)','Harbour ramp':'url(#deck)','Jetty sea floor':'#bdeadd','Harbour sea floor':'#bdeadd'}
for name,fill in palette.items():
    for s in plan['solid']:
        if s['n']!=name:continue
        x,y=xy(pos(s));w,_,h=[v*16 for v in s['d']]
        decor='stroke="#fff9ce" stroke-width="3" stroke-dasharray="5 9" fill-opacity=".54"' if name.endswith('sea floor') else 'stroke="#8c7e60" stroke-width="1.5"'
        svg.append(f'<rect transform="translate({x} {y}) rotate({s["y"]})" x="{-w/2:.2f}" y="{-h/2:.2f}" width="{w:.2f}" height="{h:.2f}" rx="3" fill="{fill}" {decor}/>')
svg+=['''<path d="M481 540V992" stroke="#96644b" stroke-width="52"/>
<path d="M481 540V992" stroke="#b9906e" stroke-width="45"/>
<path d="M470 385V992M491 385V992" stroke="#484f4e" stroke-width="3" opacity=".83"/><path d="M481 385V992" stroke="#665443" stroke-width="30" stroke-dasharray="2 11" opacity=".54"/>
<path d="M448 643H498" stroke="#c19a68" stroke-width="31"/><path d="M454 630H499M454 656H499" stroke="#ffe099" stroke-width="2"/>
<path d="M505 893V968l-7 -10M505 968l7 -10" fill="none" stroke="#fff6d2" stroke-width="3"/>
<text class="area" x="569" y="955">往隧道口</text>
<rect x="76" y="617" width="116" height="124" rx="34" fill="#b2c87c"/><ellipse cx="107" cy="695" rx="34" ry="27" fill="#549ba2" stroke="#91aa6c" stroke-width="6"/>
<path d="M92 690q16 -17 21 0q-12 -6 -21 0M112 705q10 8 17 -6q-10 4 -17 6" fill="ivory"/>
<path d="M216 467H305M303 467V490" stroke="#ba8665" stroke-width="4" fill="none"/>
<rect x="277" y="423" width="34" height="26" rx="11" fill="#dbab77"/><rect x="300" y="420" width="8" height="8" rx="4" fill="#fff9e3"/>
<path d="M460 406h42M460 537h42" stroke="#f5ce79" stroke-width="7"/>''']
rng=random.Random(27)
for a,b in [(-16.1,-12),(-9.6,-17.6),(-10,-9.6),(-7.9,5.1),(-2,5.5),(6,5.7),(-8.2,-7.2),(2.7,-8.4),(-15.6,-18.6),(-7.9,11),(-8.3,14),(-12,-18.8)]:
    x,y=xy((a,b))
    for u,v,shade in [(1,5,'#527c58'),(-8,-4,'#739a60'),(7,-4,'#8eb364'),(-3,-12,'#a8c66d')]:
        svg.append(f'<circle cx="{x+u}" cy="{y+v}" r="{rng.randint(8,15)}" fill="{shade}"/>')
for route in list(walk.values())+[sea(0),sea(1)]:
    svg.append(path(route,'#fffef3',5,'opacity=".85"'))
svg.append('<polyline id="under" fill="none" stroke="#fffef5" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/><polyline id="route" fill="none" stroke="#c7462b" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
for x,y,label in [(155,174,'风铃庭院'),(262,52,'栈桥'),(582,205,'浅滩'),(135,455,'邮便局'),(558,479,'电车'),(503,531,'出发'),(315,634,'风待小路'),(105,582,'汐音庭院'),(296,827,'南港'),(270,926,'浅滩')]:
    svg.append(f'<text x="{x}" y="{y}" class="area">{label}</text>')
sx,sy=xy(pos(plan['spawn']))
svg.append(f'<g transform="translate({sx} {sy})"><circle r="13" fill="white"/><path d="M-5 -12L11 7L0 4L-7 12Z" fill="#276762"/></g>')
svg.append('''<g transform="translate(47 82)" fill="#22575d"><path d="M0 -34L12 2 0 -5 -12 2Z"/><text class="area" y="30">海侧</text></g>
<path d="M38 939v10h80v-10" stroke="#235e61" stroke-width="3" fill="none"/><text class="area" x="78" y="932">5 m</text>''')
cards=[]
for i,(title,desc,num,marker,route) in enumerate(stops):
    key=str(i+1) if i<4 else chr(61+i)
    x,y=xy(marker)
    photo=num if isinstance(num,str) else next(gallery.glob(f'{num:02d} *.jpg')).name
    assert (gallery/photo).is_file()
    assert route[0]==plan['paths'][2]['points'][0]
    svg.append(f'<g role="button" tabindex="0" class="pin" aria-label="{key} {title}" data-i="{i}" transform="translate({x} {y})"><circle r="23" fill="transparent"/><circle class="head" r="17" fill="{"#b73725" if i<4 else "#194d55"}"/><text y="7">{key}</text></g>')
    length=sum(math.dist(a,b) for a,b in zip(route,route[1:]))
    cards.append(dict(key=key,title=title,desc=desc,photo=photo,route=points(route),length=round(length)))
svg.append('</svg>')
page=(root/'Tools'/'map.template.html').read_text(encoding='utf8')
(gallery/'Map.html').write_text(page.replace('<!--island-->',''.join(svg)).replace('/*places*/[]',json.dumps(cards,ensure_ascii=False)),encoding='utf8')
print('Map:',len(cards),'places')
