"""A local 120-second summer festival on the northern pier.

The sky uses a single stereo draw with four reusable particle groups. Keep
the launch table shared by the runtime, the sound mix, and the still cameras.
"""
# Burst time, world X,Y,Z in metres, nominal radius, colour of the outer stars.
SHELLS=[
    ( 2.55,   1,23, 96,16.1,'ffae52'),
    ( 5.32, -19,17, 87,10.9,'ff5867'),
    ( 5.93,  21,18, 92,12.6,'68d8ff'),
    ( 8.16,   6,26,109,18.1,'ffcb66'),
    (10.63, -29,16, 96,10.8,'f788b5'),
    (11.21,   0,18, 85,11.9,'77bcff'),
    (11.75,  33,17, 99,12.3,'ff8258'),
    (14.74,  -7,27,113,20.7,'ffc870'),
    (16.50,  20,21, 90,15.9,'ffa056'),
    (18.91, -22,22,101,14.7,'6fd5ff'),
    (19.48,   8,19, 89,13.2,'ff6673'),
    (20.59,  39,18,103,12.5,'ffb24f'),
    (21.41,  -4,24,104,17.1,'ffe285'),
    (24.30, -27,16, 90,11.8,'ff7573'),
    (24.76,  34,17, 91,12.1,'68d5ff'),
    (25.51,   5,27,108,20.9,'ffd57b'),
    (26.38,   4,16, 85, 9.0,'ff765f')
]
# Four movements. The four GPU lanes are recycled only after the last ember.
DURATION=120.0
def salvo(t,spread,notes):
    for j,(x,y,z,r,c) in enumerate(notes):
        SHELLS.append((round(t+j*spread,3),x,y,z,r,c))
rose='ff739c';ice='75dcff';gold='ffc455';lilac='c69bff';jade='69ffd6';red='ff6049';silver='fff1d1'
salvo(30.7,.58,[(-27,18,90,12,jade),(3,26,105,17,ice),(32,18,91,12,lilac)])
salvo(35.6,.28,[(-18,24,96,16,rose),(24,24,96,16,rose),(4,33,111,21,silver)])
salvo(40.8,.58,[(38,16,92,11,gold),(14,23,93,15,red),(-11,25,101,17,lilac),(-32,19,102,13,ice)])
salvo(46.6,.22,[(-25,21,97,15,jade),(32,21,96,15,jade),(4,29,105,22,gold)])
salvo(51.7,.39,[(-28,16,90,12,ice),(36,16,90,12,rose),(-8,26,104,17,lilac),(16,29,108,18,silver)])
salvo(57.,0,[(4,32,115,24,gold)])
for k in range(5):
    cols=[(ice,jade,lilac,rose),(red,gold,silver,gold),(jade,ice,ice,jade),(rose,lilac,rose,silver),(gold,red,gold,gold)][k]
    row=[(-32,17,95,13,cols[0]),(-8,25,101,17,cols[1]),(16,25,101,17,cols[2]),(40,17,95,13,cols[3])]
    salvo(61.1+k*5.94,[.51,.32,.56,.25,.163][k],row[::-1] if k%2 else row)
for k in range(5):
    cols=[(ice,ice,jade,lilac),(rose,rose,silver,gold),(red,red,rose,silver),(gold,gold,red,gold),(gold,gold,silver,gold)][k]
    salvo(90.78+k*6.05,[.53,.52,.38,.29,.19][k],[(-32,19,94,14,cols[0]),(40,19,94,14,cols[1]),(4,16,84,11.9,cols[2]),(4,32,110,24.3,cols[3])])
assert len(SHELLS)==75
assert all(b[0]-a[0]>4.86 for a,b in zip(SHELLS,SHELLS[4:]))

def matsuri():
    from props import (np,at,batch,arch,cyl,torus,orb,face,sign,mesh,meta,w,V,
                       X,Y,Z,O,brass,bark,iv,gold,ink,ver,cam,rnd,r,rgb)
    state=rnd.getstate()
    rnd.seed(17277)
    # A small cherrywood case, paper label under an enamel rim, a domed
    # vermilion pushbutton and two brass hinges, all within the table edge.
    with batch('09 Promenade'),at((4.05,.487,20.415)):
        arch((0,.014,0),(.442,.028,.203),.024,bark,'Wood',n=5)
        arch((0,.028,0),(.434,.008,.195),.022,brass,'Glaze')
        for side in (-1,1):
            arch((side*.161,.065,.059),(.041,.08,.046),.006,bark,'Wood')
            with at((side*.165,.039,-.075),z=90):
                cyl(O,.018,.072,gold,'Glaze',18)
                for y in (-.023,.023):torus(Y*y,.0176,.0017,bark,'Glaze',16,5)
        with at((0,.093,0),x=50):
            arch(O,(.457,.17,.04),.019,'944732','Wood',axis='z',n=7)
            arch(-Z*.021,(.442,.157,.009),.016,gold,'Glaze',axis='z')
            arch(-Z*.027,(.436,.151,.006),.014,'382d2b','Glaze',axis='z')
            sign((-.05,0,-.0318),.308,.086,'s_night')
            for x in (-.198,.198):
                for y in (-.058,.058):
                    orb((x,y,-.0315),(.009,.009,.004),gold,'Glaze',10,4)
                    with at((x,y,-.03355),z=r(-50,30)):
                        face(O,X*.006,Y*.0011,ink)
            with at((.153,0,-.031),x=-90):
                cyl(O,.046,.009,brass,'Glaze',36)
                cyl(Y*.006,.042,.009,ink,'Glaze',36)
                torus(Y*.012,.039,.0038,gold,'Glaze',40,7)
                cyl(Y*.015,.033,.018,'9f2819','Glaze',36)
                orb(Y*.023,(.066,.017,.066),ver,'Glaze',32,8)
                orb((.009,.031,-.001),(.019,.002,.006),iv,'Glaze',12,5)
                with batch('Festival light'):
                    torus(Y*.014,.039,.0036,'fff3b6','Glow',40,6)
        meta['festival']=dict(n='Summer fireworks',p=w((0,.124,-.032)).tolist(),
                              y=0,pitch=50,d=[.47,.205,.088],width=DURATION)
    meta['shells']=[dict(p=[x,y,z],angle=t,width=rd,d=(rgb(c)/255.).tolist()) for t,x,y,z,rd,c in SHELLS]
    assert max(SHELLS)[0]+3.55<=DURATION
    assert all(b[0]-a[0]>4.7 for a,b in zip(SHELLS,SHELLS[4:]))

    # uv0: corner, uv1: shell and star family, uv2: trail segment, random
    # phase, random speed. A start point and a direction define each curve.
    rng=np.random.default_rng(79219)
    records=[]
    for slot in range(4):
        for family,count in ((0,146),(1,79),(2,76),(3,50),(4,1)):
            for j in range(count):
                az=j*2.399963229729+.68*slot+rng.uniform(-.055,.055)
                up=1-2*(j+rng.uniform(.15,.85))/count
                radius=np.sqrt(1-up*up)
                direction=V(np.cos(az)*radius,up,np.sin(az)*radius)
                if family==2:
                    ang=j*2*np.pi/count+slot*.43
                    direction=V(np.cos(ang),np.sin(ang)*.971,np.sin(ang)*.239)
                a,b=rng.random(2)
                parts=(8 if family==0 else 4 if family==1 else 2 if family==2 else 1)
                for k in range(parts):records.append((slot,family,k if family!=3 else j,a,b,direction))
    n=len(records)
    with batch('34 Summer night'):
        uv=np.tile(np.array([[-1,0],[-1,1],[1,1],[1,0]]),(n,1))
        # Tiny real quads keep importers from dropping the vertex streams.
        p=np.column_stack((uv,np.zeros(len(uv))))*.01+[4,21,96]
        tri=(np.arange(n)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3)
        data=np.repeat([row[:5] for row in records],4,axis=0)
        normals=np.repeat([row[-1] for row in records],4,axis=0)
        obj=mesh(p,tri,'ffffff','Hanabi',uv,normals)
        obj.lm=data[:,:2]
        obj.shade=data[:,2:]
    cam('125 Hanabi switch',(4.122,1.135,19.843),(4.043,.575,20.396),39)
    for title,eye,aim,field,t in [
        ('126 Summer sparks',(3.89,1.518,20.883),(3.2,15.2,85),59,6.86),
        ('127 Gold rain',(4.35,1.458,21.19),(1,15,86),53,15.988),
        ('128 After the tide',(12.88,-.047,23.849),(4,14.68,84),63,12.55),
        ('129 The finale',(3.89,1.47,21.41),(4,15.3,84),64,26.75),
        ('130 Festival lights',(4.11,1.317,16.91),(3.39,11.65,82),69,6.97)]:
        cam(title,eye,aim,field,True)
        meta['camera'][-1]['moment']=t
    rnd.setstate(state)
