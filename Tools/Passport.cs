// A 2048 sheet. The top four spreads use fixed locations for the animated leaf.
// The small pictures are drawn as local print blocks, with a separate ink per stop.
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
static partial class Letterpress {
    static readonly string[] Places={"夏凪郵便局","風鈴の庭","風待ち小路","汐音の庭"};
    static readonly string[] Towns={"POST OFFICE","WIND CHIMES","OLD PORT","KOI GARDEN"};
    static readonly string[] Inks={"B73624","485A86","995124","275674"};
    static void CarpMark(float x,float y,float a,float scale,string c){
        var state=g.Save();
        g.TranslateTransform(x,y); g.RotateTransform(a);g.ScaleTransform(scale,scale);
        using(var b=Fill(c)){
            g.FillEllipse(b,-20,-46,40,80);
            g.FillPolygon(b,new PointF[]{new PointF(-18,12),new PointF(0,68),new PointF(16,12)});
            g.FillPolygon(b,new PointF[]{new PointF(-24,81),new PointF(0,46),new PointF(24,81),new PointF(0,71)});
            g.FillPolygon(b,new PointF[]{new PointF(-34,10),new PointF(0,-21),new PointF(34,10),new PointF(0,5)});
        }
        Spot(-10,-25,3,Paper);Spot(10,-25,3,Paper);
        Ripple(-17,-9,1,34,4,4,Paper);Ripple(-13,12,1,26,3,4,Paper);
        g.Restore(state);
    }
    static void SealArt(float x,float y,int i,float scale){
        var state=g.Save();g.TranslateTransform(x,y);g.ScaleTransform(scale,scale);g.RotateTransform(new[]{-7f,6,-4,8}[i]);
        string c=Inks[i];
        Ring(0,0,170,8,c);Ring(0,0,155,2,c);
        Text(Places[i],0,-108,35,c,Mincho,186);
        Line(-101,-81,101,-81,3,c);
        Line(-109,81,109,81,3,c);Text("N A G I   /   0 "+(i+1),0,107,22,c,Roman,176);
        if(i==0){
            Spot(-5,-22,46,c);Rect(-51,-22,92,78,c);Rect(-57,-26,104,10,c);
            Rect(-37,-23,64,12,Paper);Post(-5,19,41,Paper);
            Rect(-16,50,22,17,c);Rect(-43,64,76,7,c);
            Swallow(-88,-34,.98f,c);Swallow(78,-12,.74f,c);
            for(int k=0;k<3;k++)Ripple(-119,22+k*13,2,30,4,4,c);
            Ripple(56,32,2,36,6,5,c);
        }else if(i==1){
            for(int j=-1;j<=1;j++){
                float u=j*78,v=j==0?0:-20;
                Line(u,-81,u,-42+v,4,c);Ring(u,v-16,29,6,c);Rect(u-32,v-12,64,24,Paper);
                Frame(u-29,v-14,58,10,5,c);Spot(u,v,6,c);
                Line(u,v,u,v+19,4,c);Line(u,v+12,u-13,v+68,23,c);Line(u,v+26,u-7,v+43,3,Paper);
            }
        }else if(i==2){
            for(int j=-1;j<=1;j++){
                float u=j*77,v=j==0?-11:7;
                Frame(u-34,v-16,68,68,6,c);
                Line(u-40,v-14,u+1,v-57,8,c);Line(u,v-57,u+40,v-14,8,c);
                Rect(u-8,v-34,16,14,c);
                for(int k=-2;k<=2;k++)Line(u+k*10,v-6,u+k*10,v+48,5,c);
            }
            Line(-123,60,123,60,6,c);
        }else{
            CarpMark(-47,-20,39,1.12f,c);CarpMark(56,17,208,.96f,c);
            Ring(3,-47,9,4,c);Ring(0,-68,4,3,c);
            Ripple(-116,53,4,26,4,4,c);Ripple(57,-47,2,33,5,4,c);
        }
        g.Restore(state);
    }
    static void Walk(){
        Begin();
        string[] headings={"迟到的信","风经过时","柠檬刨冰","雨声停了"};
        string[][] lines={
            new[]{"今天的信晚了半天。","打开邮袋，才发现","一只蜗牛正背着","整座小岛慢慢回家。"},
            new[]{"我在纸条上写下","你的名字。风一吹，","三十只玻璃风铃","替我轻轻叫了你。"},
            new[]{"小巷深处，冰店的","手摇机器转了三圈。","老板把半个太阳","挤进了我的碗里。"},
            new[]{"雨停后，屋檐还在","一滴一滴地计时。","圆窗里游过一朵云，","池底的鱼也抬了头。"}
        };
        string[] directions={"下一站　出门往海侧，沿左边木桥走","下一站　原路回车站，沿铁轨往南走","下一站　背对铁轨，穿过小巷到池边","回程　沿石板小巷回到夏凪站"};
        for(int i=0;i<4;i++){
            var st=g.Save();g.TranslateTransform((i%2)*1024,(i/2)*672);
            string ink=Inks[i];
            Rect(0,0,1024,672,"FCF5E3");
            Rect(31,34,8,48,ink);Text("夏 凪 散 步 帖",61,58,28,Deep,China,289,-1);
            Text("0"+(i+1)+"   /   04",452,57,24,ink,Roman,113,1);
            Line(32,100,457,100,2,ink);
            Text(headings[i],43,158,55,ink,Hand,390,-1);
            for(int j=0;j<4;j++){
                Line(41,261+j*63,465,261+j*63,1.5f,"DBCEB3");
                Text(lines[i][j],45,233+j*63,39,Black,Song,411,-1);
            }
            for(int j=0;j<4;j++){
                Ring(92+j*107,532,35,3,"B7A88C");
                Text("0"+(j+1),92+j*107,532,26,"847461",Roman);
            }
            Text("集齐四枚，留住这个夏天",252,612,28,Deep,China,410);
            Text(Places[i],776,67,45,ink,Mincho,391);
            Text(Towns[i]+"   /   NATSUNAGI",776,124,21,ink,Roman,356);
            SealArt(776,338,i,.98f);
            Text("靠近印台按使用键盖章",776,544,29,ink,China,400);
            Line(568,580,985,580,2,ink);
            Text(directions[i],776,617,25,Black,China,421);
            g.Restore(st);
        }
        for(int i=0;i<4;i++){
            var st=g.Save();g.TranslateTransform(512*i,1344);
            var c=Inks[i];
            Rect(0,0,512,316,c);Frame(14,14,484,288,3,Paper);
            Text("記 念 ス タ ン プ",256,54,31,Paper,Gothic,415);
            Text(Places[i],255,136,70,Paper,Mincho,429);
            Line(49,200,463,200,2,Paper);
            Text("0"+(i+1)+"   /   "+Towns[i],256,253,32,Paper,Roman,410);
            Rect(0,316,512,388,"FCF5E3");
            Text("第 "+(i+1)+" 枚   ·   已盖章",256,371,31,c,China,410);
            Text("夏凪集印纪念　七月十一日",256,478,30,Red,China,430);
            Text("下一页   /   NEXT",256,574,27,SeaInk,China,407);
            Text("散步帖　·　集齐四枚印章",256,660,32,c,China,450);
            g.Restore(st);
        }
        g.Dispose();atlas.Save(folder+"Walk.png",ImageFormat.Png);
        using(var thumb=new Bitmap(atlas,1024,1024))thumb.Save("QA/Walk-proof.png",ImageFormat.Png);
        atlas.Dispose();
    }
}
