// Device-independent layout for the station's signs and printed matter.
// All glyph paths are scaled *uniformly* into a measured box using ink bounds.
using System;
using System.Linq;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Globalization;
using System.Text;

static partial class Letterpress
{
    const string Mincho="Yu Mincho Demibold", Gothic="Yu Gothic UI Semibold", Latin="Segoe UI Semibold",
        Roman="Georgia", China="Microsoft YaHei UI", Hand="KaiTi", Song="SimSun";
    const string W="FFFEF7", Paper="FFF9EB", Black="20242A", Deep="25354D", Blue="385684",
        Red="C93725", Gold="D29442", Lilac="8180A8", Haze="E6E8ED", Warm="F6E8D4";
    static int Size=4096;
    const int Pad=10;
    static string folder="Natsunagi/Assets/Nagi/Art/";
    static Bitmap atlas;
    static Graphics g;
    static float A,B;
    static List<Rectangle> free;
    static Dictionary<string,int[]> tiles=new Dictionary<string,int[]>();
    static List<Action> paint=new List<Action>();
    static List<Tuple<int,int,string>> specs=new List<Tuple<int,int,string>>();
    static void Begin(){
        atlas=new Bitmap(Size,Size,PixelFormat.Format24bppRgb);
        g=Graphics.FromImage(atlas);
        g.SmoothingMode=SmoothingMode.AntiAlias;
        g.PixelOffsetMode=PixelOffsetMode.HighQuality;
        g.Clear(Dye(Paper));
        free=new List<Rectangle>{new Rectangle(0,0,Size,Size)};
        paint.Clear();specs.Clear();
    }
    static Rectangle Slot(int w,int h){
        var p=free.Where(q=>q.Width>=w&&q.Height>=h)
            .OrderBy(q=>Math.Min(q.Width-w,q.Height-h)).ThenBy(q=>q.Y).ThenBy(q=>q.X).FirstOrDefault();
        if(p.IsEmpty)throw new InvalidOperationException("Atlas full at "+w+" x "+h);
        var zone=new Rectangle(p.X,p.Y,w,h);
        var output=new List<Rectangle>();
        foreach(var q in free){
            if(!q.IntersectsWith(zone)){output.Add(q);continue;}
            if(zone.Left>q.Left) output.Add(Rectangle.FromLTRB(q.Left,q.Top,zone.Left,q.Bottom));
            if(zone.Right<q.Right)output.Add(Rectangle.FromLTRB(zone.Right,q.Top,q.Right,q.Bottom));
            if(zone.Top>q.Top)output.Add(Rectangle.FromLTRB(q.Left,q.Top,q.Right,zone.Top));
            if(zone.Bottom<q.Bottom)output.Add(Rectangle.FromLTRB(q.Left,zone.Bottom,q.Right,q.Bottom));
        }
        free=output.Distinct().Where(a=>!output.Any(b=>a!=b&&b.Contains(a))).ToList();
        return zone;
    }
    static void Panel(string name,int w,int h,string color,Action content){
        specs.Add(Tuple.Create(w,h,name));
        paint.Add(delegate(){
            var slot=Slot(w+2*Pad,h+2*Pad);
            g.ResetTransform();g.ResetClip();
            using(var brush=Fill(color))g.FillRectangle(brush,slot);
            int x=slot.X+Pad,y=slot.Y+Pad;
            tiles.Add(name,new[]{x,y,w,h});
            A=w;B=h;
            g.TranslateTransform(x,y);
            g.SetClip(new Rectangle(0,0,w,h));
            content();
        });
    }
    static void Finish(string name){
        foreach(int k in Enumerable.Range(0,paint.Count).OrderByDescending(i=>Math.Max(specs[i].Item1,specs[i].Item2))){
            try{paint[k]();}catch(Exception ex){Console.Error.WriteLine(specs[k].Item3+" "+ex.Message);throw;}
        }
        g.Dispose();
        atlas.Save(folder+name+".png",ImageFormat.Png);
        using(var thumb=new Bitmap(atlas,1024,1024))thumb.Save("QA/"+name+"-proof.png",ImageFormat.Png);
        atlas.Dispose();
        Console.WriteLine(name+"   "+paint.Count+" panels   "+(specs.Sum(s=>s.Item1*s.Item2)*100.0/(Size*Size)).ToString("F1")+"%");
    }
    static Color Dye(string hex){return ColorTranslator.FromHtml("#"+hex);}
    static SolidBrush Fill(string hex){return new SolidBrush(Dye(hex));}
    static void Rect(float x,float y,float a,float b,string color){
        using(var brush=Fill(color))g.FillRectangle(brush,x,y,a,b);
    }
    static void Frame(float x,float y,float a,float b,float thick,string color){
        using(var pen=new Pen(Dye(color),thick))g.DrawRectangle(pen,x,y,a,b);
    }
    static void Border(float d,float thick,string color){Frame(d,d,A-2*d,B-2*d,thick,color);}
    static void Line(float x,float y,float u,float v,float thick,string col){
        using(var pen=new Pen(Dye(col),thick))g.DrawLine(pen,x,y,u,v);
    }
    static void Spot(float x,float y,float r,string col){
        using(var brush=Fill(col))g.FillEllipse(brush,x-r,y-r,2*r,2*r);
    }
    static void Ring(float x,float y,float r,float t,string col){
        using(var pen=new Pen(Dye(col),t))g.DrawEllipse(pen,x-r,y-r,2*r,2*r);
    }
    static void Text(string s,float x,float y,float size,string color,string family=Latin,float width=0,int align=0){
        using(var path=new GraphicsPath(FillMode.Winding))
        using(var face=new FontFamily(family))
        using(var brush=Fill(color))
        using(var m=new Matrix()){
            path.AddString(s,face,0,120,new PointF(0,0),StringFormat.GenericTypographic);
            RectangleF box=path.GetBounds();
            float scale=size/120f;
            if(width>0)scale=Math.Min(scale,width/box.Width);
            float left=x-(1+align)*.5f*scale*box.Width;
            m.Translate(left-box.Left*scale,y-(box.Top+box.Height*.5f)*scale);
            m.Scale(scale,scale);
            path.Transform(m);
            g.FillPath(brush,path);
        }
    }
    static void Post(float x,float y,float k,string col){
        Rect(x-k*.5f,y-k*.41f,k,k*.14f,col);
        Rect(x-k*.5f,y-k*.12f,k,k*.14f,col);
        Rect(x-k*.08f,y,k*.16f,k*.47f,col);
    }
    static void Route(float x,float y,float r){
        Spot(x,y,r,Red);Spot(x,y,r*.86f,W);
        Text("N",x,y-.39f*r,.51f*r,Deep);
        Text("07",x,y+.217f*r,.942f*r,Red);
    }
    static void Rim(string ink,string mark){
        Ring(61,28,12,3,mark);
        Line(14,62,108,62,2,ink);
        Rect(0,410,122,9,mark);
        Rect(0,427,122,3,ink);
    }
    static void Station(){
        Panel("train",2016,466,W,delegate{
            Border(12,5,Deep);
            Line(29,31,1987,31,3,Blue);
            Line(29,435,1987,435,3,Blue);
            Route(254,233,161);
            Rect(482,76,5,314,Deep);
            Text("な つ な ぎ",1230,182,238,Black,Gothic,1250);
            Text("N A T S U N A G I",1232,363,79,Deep,Latin);
            for(int i=0;i<2;i++) Rect(597+995*i,358,171,8,Red);
        });
        Panel("office",2320,442,Paper,delegate{
            Border(15,6,Black);Border(29,2,Black);
            Spot(260,221,147,Red);Post(260,221,168,W);
            Text("夏 凪 郵 便 局",1320,171,211,Black,Mincho,1670);
            Text("N A T S U N A G I     P O S T   O F F I C E",1320,342,54,Red,Roman);
        });
        Panel("plate",606,296,Red,delegate{
            Post(A/2,104,156,W);Text("P O S T",A/2,241,56,W);
        });
        Panel("collect",416,364,W,delegate{
            Border(8,4,Red);Text("取 集 時 刻",208,59,58,Red,Gothic);
            Line(31,112,385,112,4,Red);
            Text("平日     09:20   16:30",209,166,38,Black,Gothic,349);
            Text("休日     10:15   15:00",209,229,38,Black,Gothic,349);
            Rect(23,276,370,65,Red);Text("夏 凪 郵 便 局",207,307,34,W,Gothic);
        });
        Panel("station",1780,578,W,delegate{
            Border(10,5,Deep);
            Text("夏　　 凪",890,132,195,Black,Gothic);
            Text("な つ な ぎ",890,282,63,Black,Gothic);
            Rect(8,344,1764,91,Blue);
            Route(196,374,134);
            Text("N A T S U N A G I",890,392,69,W);
            Text("潮見   Shiomi",580,501,51,Black,Gothic);
            Text("星ヶ浜  Hoshigahama  →",1368,501,49,Black,Gothic);
        });
        Panel("pillow",1120,230,Paper,delegate{
            Border(12,4,Deep);Text("お や す み 処",560,85,107,Deep,Mincho);
            Text("Q U I E T    R O O M",560,178,40,Red);
        });
        Panel("clock",788,788,Deep,delegate{
            Spot(394,394,383,Gold);Spot(394,394,372,W);
            for(int i=0;i<60;i++){
                float s=(float)Math.Sin(i*Math.PI/30),c=(float)Math.Cos(i*Math.PI/30);
                float l=i%5==0?311:333;
                Line(394+355*s,394-355*c,394+l*s,394-l*c,i%5==0?10:4,Black);
                if(i%5==0)Text((i==0?12:i/5).ToString(),394+256*s,394-256*c,82,Black,Roman);
            }
            Text("NATSUNAGI",394,267,28,Blue);Post(394,521,43,Red);
        });
        Panel("counter",1144,344,Deep,delegate{
            Border(16,4,W);Text("手 紙 と 喫 茶",572,127,135,W,Mincho);
            Text("L E T T E R S    &    T E A",572,260,51,W,Roman);
        });
        Panel("controls",987,228,Deep,delegate{
            Text("海 辺 の 時 間",493,80,91,W,Mincho);
            Text("环 境 设 置     /     L O C A L",493,173,33,W,China);
        });
        for(int i=0;i<6;i++){
            int j=i;
            Panel("key"+i,504,328,Paper,delegate{
                Border(9,4,Deep);
                Text(new[]{"星夜","海浪","镜子","归位","晴空","夕照"}[j],250,158,85,Black,China);
                Text(new[]{"NIGHT","WAVES","MIRROR","RESET","DAY","DUSK"}[j],250,249,40,Blue);
                if(j==0){Spot(252,61,29,Deep);Spot(264,51,26,Paper);}
                if(j==1)for(int k=0;k<2;k++)for(int m=-44;m<44;m++)
                    Line(252+m,51+20*k+6*(float)Math.Sin(m*.105),253+m,51+20*k+6*(float)Math.Sin((m+1)*.105),5,Blue);
                if(j==2){Frame(231,33,42,54,5,Deep);Line(240,61,254,47,4,Blue);Line(246,69,262,53,4,Blue);}
                if(j==3){Frame(218,38,68,45,5,Red);Line(218,38,252,63,4,Red);Line(252,63,286,38,4,Red);}
                if(j==4){Spot(252,61,21,Gold);for(int k=0;k<8;k++){float s=(float)Math.Sin(k*Math.PI/4),c=(float)Math.Cos(k*Math.PI/4);Line(252+s*26,61+c*26,252+s*36,61+c*36,5,Gold);}}
                if(j==5){Spot(252,61,27,Red);Rect(209,63,87,27,Paper);Line(209,65,295,65,5,Red);Line(224,79,280,79,5,Red);}
            });
        }
        Panel("airmail",1080,706,Paper,delegate{
            for(int i=0;i<18;i++){
                string c=i%2==0?Red:Deep;
                Line(i*64-31,31,i*64,0,33,c);Line(i*64-31,706,i*64,675,33,c);
                if(i<12){Line(0,i*64,31,i*64-31,33,c);Line(1049,i*64,1080,i*64-31,33,c);}
            }
            Text("P O S T   C A R D",540,99,43,Deep,Roman);
            Text("夏 の あ な た へ",515,331,82,Black,Mincho);
            Text("海の向こう、星のそば。",515,450,49,Blue,Mincho);
            Text("A I R   M A I L     /     0 7",256,611,32,Red);
            Rect(831,71,169,206,Red);Post(916,145,96,Paper);Text("84",915,241,33,W);
            for(int i=0;i<7;i++)Frame(83+54*i,175,44,55,3,Red);
        });
        Panel("timetable",1180,1270,W,delegate{
            Border(9,5,Deep);
            Text("発 車 時 刻 表",590,112,131,Black,Gothic);
            Rect(6,216,1168,100,Deep);
            Text("星ヶ浜 ゆき     /     HOSHIGAHAMA",590,265,54,W,Gothic,1070);
            string[] times={"02      17      35      51","08      21      33      56","14      28      44      59"};
            for(int i=0;i<9;i++){
                int y=332+i*88;
                if(i%2==0)Rect(25,y,1130,88,Haze);
                Rect(25,y,164,88,i%2==0?Deep:Blue);
                Text((6+2*i).ToString("D2"),107,y+44,58,W);
                Text(times[i%3],664,y+44,57,Black);
            }
            Text("夏 ダ イ ヤ   /   JUL – AUG",590,1191,52,Red,Gothic);
        });
        Panel("soda",782,435,"4D8ADB",delegate{
            Spot(591,278,240,"9CC9F4");Spot(219,136,85,"FFE0A5");
            for(int i=0;i<3;i++)Line(36,336+i*33,746,336+i*33,6,W);
            Text("青 空 ラ ム ネ",391,168,104,Black,Mincho);
            Text("S H I O S A I    S O D A",391,288,38,W,Roman);
        });
        Panel("garden",1152,328,Paper,delegate{
            Border(11,5,Deep);Text("風 鈴 の 庭",576,120,125,Black,Mincho);
            Text("W I N D   C H I M E   G A R D E N",576,250,39,Red,Roman);
        });
        Panel("library",928,144,Paper,delegate{
            Line(18,14,910,14,3,Deep);Line(18,130,910,130,3,Deep);
            Text("島の文庫　 /　 LIBRARY",464,70,70,Deep,Mincho,841);
        });
        Panel("reading",660,190,Deep,delegate{
            Border(10,2,W);
            Text("点击书页翻阅",330,70,68,W,China,594);
            Text("T U R N    T H E    P A G E",330,143,26,W,Latin);
        });
        Panel("post",656,204,Paper,delegate{
            Border(12,3,Red);Post(86,99,85,Red);
            Text("夏凪局  取扱便",388,81,62,Black,Mincho,412);
            Text("I S L A N D   P O S T",388,152,29,Red,Roman);
        });
        string[] wishes={"海風","星降る夜","明日も晴れ","夏の便り","月の舟","朝顔","風待ち","雲の旅"};
        string[] paper={"EBF3FF","303F78","FFF3D8","F4C8C3","D1DBF7","FFF8ED","CC4655","F1DBBE"};
        for(int i=0;i<wishes.Length;i++){
            int tag=i;
            Panel("wish"+i,122,448,paper[i],delegate{
                string ink=tag==1||tag==6?W:Black;
                string mark=tag==6||tag==1?Gold:Red;
                Rim(ink,mark);
                int count=wishes[tag].Length;
                for(int j=0;j<count;j++)Text(wishes[tag].Substring(j,1),61,209+68*(j-(count-1)*.5f),63,ink,Mincho,87);
                Post(61,379,28,mark);
            });
        }
        Panel("ramune",618,391,"305BB5",delegate{
            Spot(304,182,147,"608FE1");Text("ラムネ",309,156,132,W,Gothic);
            Text("S H I O S A I",309,301,56,W);
        });
        Panel("lemon",618,391,"F2BE50",delegate{
            Text("レモン",309,156,132,Deep,Gothic);
            Text("L E M O N",309,301,56,Deep);
        });
        Panel("coffee",618,391,"4E3542",delegate{
            Border(15,5,Warm);
            Text("珈 琲",309,156,132,W,Mincho);
            Text("C O F F E E",309,301,56,Warm);
        });
        Panel("cherry",618,391,"D43849",delegate{
            Text("サイダー",309,156,121,W,Gothic);
            Text("C I D E R",309,301,56,Warm);
        });
        Panel("local",876,200,Black,delegate{
            Rect(15,15,255,170,W);
            Text("各 停",144,100,89,Black,Gothic);
            Text("星 ヶ 浜",557,100,116,W,Gothic);
        });
        Panel("caution",780,132,"FFD060",delegate{
            Border(7,5,Black);Text("ふ み き り　注 意",390,66,68,Black,Gothic);
        });
        Panel("serving",600,797,Paper,delegate{
            Border(13,5,Deep);Text("喫 茶",300,103,84,Black,Mincho);
            Text("M E N U",300,183,38,Red,Roman);
            Line(68,234,532,234,3,Blue);
            string[] dishes={"珈琲","紅茶","ソーダ","プリン","かき氷"};
            string[] prices={"400","350","300","420","500"};
            for(int i=0;i<5;i++){
                Text(dishes[i],76,305+99*i,56,Black,Mincho,244,-1);
                Text(prices[i],514,305+99*i,52,Black,Roman,150,1);
            }
        });
        Panel("ticket",1144,260,Warm,delegate{
            Border(11,5,Red);Text("片 道 乗 車 券",572,51,46,Deep,Mincho);
            Text("夏 凪　→　星 ヶ 浜",572,134,81,Black,Gothic);
            Text("7月7日　　当日限り有効　　 ¥ 240",572,214,34,Red,Gothic);
        });
        Panel("help",1132,874,Paper,delegate{
            Border(14,6,Deep);Text("夏 凪 案 内",566,96,99,Deep,Mincho);
            Text("入门右侧取散步帖　·　STAMP WALK",566,201,40,Red,China,955);
            Line(75,253,1057,253,4,Deep);
            string[] a={"海上桟橋","喫茶・郵便","お休み処","風鈴の庭","漁港・小路"};
            string[] b={"PIER","POST & TEA","QUIET ROOM","CHIME GARDEN","PORT & GARDEN"};
            for(int i=0;i<5;i++){
                int y=326+i*115;
                Text(a[i],107,y,72,Black,Gothic,398,-1);Text(b[i],545,y,39,Deep,Latin,332,-1);
                Text(i==0?"↑":i==3?"↖":i==4?"↓":"←",978,y,74,Red,"Yu Gothic UI");
            }
        });
    }
    static void Main(){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        Directory.CreateDirectory("QA");
        Begin();Station();Finish("Type");
        Begin();Pages();Library();HarbourPrints();Finish("Bindery");
        Size=2048;Begin();Minato();Finish("Minato");Walk();
        Size=2048;Begin();SeaGlass();Finish("SeaGlass");
        File.WriteAllText("Tools/labels.json","{\n"+String.Join(",\n",tiles.Select(x=>"  \""+x.Key+"\": ["+String.Join(",",x.Value)+"]"))+"\n}\n",new UTF8Encoding(false));
    }
}
