// The first 3072 x 2048 pixels are eight 3:4 journal leaves.
// Journal.shader samples this grid directly. The other tiles are packed by size.
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Linq;
static partial class Letterpress
{
    static string[] Parchment={"FFFBEC","FFF8EE","FFFAE9","FFF8EE"};
    static string[] Titles={
        "晚到的列车","窗台上的信","两只茶杯","寄往明年"
    };
    static string[] Dates={"七月七日","七月八日","七月九日","七月十日"};
    static string[] Weather={"午后　阵雨初晴","清晨　有风","傍晚　多云","夜里　月明"};
    static string[][] Writing={
        new[]{"列车在海上停了七分钟。","车长打开门，让风进来。","我在车票背面写下海的颜色。"},
        new[]{"到夏凪时，雨刚好停了。","站台只站着一个人，","手上举着一把没收的伞。","我朝她挥手，才发现，","她在等身后那袋邮件。","","后来我常想起那把伞。","晴天里一小片移动的云，","跟着我们一直走到邮局。"},
        new[]{"邮局有一位不领薪水的局长。","它每天趴在待寄的信上，","用一只爪子压住整个夏天。"},
        new[]{"风从最西边的窗户进来，","翻乱了今天的报纸。","猫只睁开了左眼。","","有人寄来一张旧照片。","照片里的花开得正好，","窗框上还留着那道抓痕。","","背后写着：它还在吗？","我画了一只脚印寄回去。"},
        new[]{"茶凉之前，先把信读完。","你总爱把最后一行","挤在邮票下面那一点空白里。"},
        new[]{"桌上有两只杯子。","蓝的是你的，白的是我的。","船经过时，杯里的云","从一边晃到了另一边。","","最后一行只有几个字。","“等风小一点，就回来。”","","我把窗子关了一半。","另一半，留给风铃。"},
        new[]{"灯塔的光扫过防波堤。","我把这几天的事写成一封信，","在收件人那栏填上了自己。"},
        new[]{"亲爱的，明年的我：","","收到信的时候，","先去看看那株绣球。","如果花已经谢了，","就顺着木桥走到海上。","","长椅上总会有空位。","坐下来，听完一趟潮水，","再决定下一站去哪里。"}
    };
    static void Stamp(float x,float y,float r,float angle,string place,string date){
        var saved=g.Save();
        g.TranslateTransform(x,y);g.RotateTransform(angle);
        Ring(0,0,r,4,Red);Ring(0,0,r-8,2,Red);
        Text(place,0,-r*.49f,r*.33f,Red,Mincho,r*1.35f);
        Text(date,0,1,r*.353f,Red,Latin,r*1.55f);
        Text("N 0 7",0,r*.49f,r*.274f,Red,Latin);
        Line(-r*.85f,-r*.23f,r*.85f,-r*.23f,2,Red);Line(-r*.85f,r*.23f,r*.85f,r*.23f,2,Red);
        g.Restore(saved);
    }
    static void Pages(){
        free=new System.Collections.Generic.List<Rectangle>{
            new Rectangle(3072,0,1024,4096),new Rectangle(0,2048,3072,2048)};
        for(int i=0;i<8;i++){
            var x=768*(i%4);var y=1024*(i/4);int j=i/2;bool left=i%2==0;
            tiles.Add("leaf"+i,new[]{x,y,768,1024});
            g.ResetTransform();g.ResetClip();g.TranslateTransform(x,y);g.SetClip(new Rectangle(0,0,768,1024));
            A=768;B=1024;Rect(0,0,A,B,Parchment[j]);
            Rect(0,0,A,26,Deep);
            Line(69,114,699,114,3,Deep);Line(69,935,699,935,2,Deep);
            Text(left?"夏 凪 手 记":"海 辺 の 郵 便 局",73,77,33,Deep,left?Song:Mincho,352,-1);
            Text(left?"N A T S U N A G I":"I S L A N D   P O S T",695,77,20,Deep,Roman,322,1);
            Text((i+1).ToString("D2"),384,970,29,Deep,Roman);
            Text(left?"‹    上一页":"下一页    ›",left?140:628,971,26,Blue,China);
            if(left){
                Text(Titles[j],385,194,84,Black,Hand);
                Text(Dates[j]+"   /   "+Weather[j],384,281,35,Red,Hand);
                // Artwork is sampled in the inset by the real-time page shader.
                Frame(180,320,408,333,4,Deep);
                for(int k=0;k<3;k++)Text(Writing[i][k],385,727+70*k,45,Black,Hand,632);
                Stamp(626,617,69,13,"夏凪","07."+ (j+7).ToString("D2"));
            } else {
                for(int k=0;k<10;k++){
                    Line(72,222+k*67,696,222+k*67,1.8f,"CBC8BC");
                    if(k<Writing[i].Length&&Writing[i][k]!="")Text(Writing[i][k],90,190+67*k,45,Black,Hand,595,-1);
                }
                Text("—　 澪",598,876,43,Deep,Hand);
                for(int w=0;w<3;w++)for(int k=0;k<100;k++)
                    Line(92+k,857+13*w+5*(float)Math.Sin(k*.12f),93+k,857+13*w+5*(float)Math.Sin((k+1)*.12f),2,Blue);
            }
        }
    }
    static string[] Volumes={
        "潮汐表","夏の天文台","山と海の間","星を拾う日","夏凪郵便史","落日の島","雲の図鑑","岬の小鳥","貝殻採集","海岸線","七月の雷","砂浜の窓","青い列車",
        "飛行機雲","風向計","海辺の灯り","猫の昼寝","渡り鳥","桜貝の庭","流星観測","水色の手紙","西の港","橋の記憶","野の花","銀の波","風鈴の音",
        "島の地図","星ヶ浜日記","夜の駅","朝の桟橋","風の手帳","灯台の影","白い帆","海の標本","遠い屋根","雲の名前","港の喫茶店","夕立のあと","月の軌道",
        "窓と猫","小さな航海","砂の時計","帰りの切符","遠雷","雲の航路","浜辺の詩集","星の旅","群青の夏","山の図鑑","白波","桟橋の椅子","花の切手",
        "虹の観察","島の便り","青い約束","水平線","紅茶の時間","古い自転車","夕陽の駅","夏の終点","遠くの町","花の歳時記","午後の庭","旅の続き","小さな切手"
    };
    static string[] Cloth={"253957","D5C4AC","8D424A","EDDDBD","526DA2","995D45","DDDDE0","404761","AF835C","8596B6","A84039","EFD7CB","574858"};
    static void Library(){
        for(int i=0;i<Volumes.Length;i++){
            int n=i;
            int dye=(i*7+i/13*3+i/5)%Cloth.Length;
            string cloth=Cloth[dye];
            bool light=dye==1||dye==3||dye==6||dye==9||dye==11;
            string ink=light?Black:Paper,foil=light?Red:"F6CB84";
            Panel("spine"+i,112,546,cloth,delegate{
                bool label=n%4==1||n%4==2;
                int a=n%5;
                if(a==0||a==3){Rect(0,33,A,6,foil);Rect(0,47,A,2,foil);}
                else {Spot(56,35,13,foil);Spot(56,35,6,cloth);}
                if(label){Rect(10,67,92,304,Paper);Frame(15,73,82,292,2,Black);}
                string title=Volumes[n];
                int l=title.Length;
                for(int j=0;j<l;j++)Text(title.Substring(j,1),56,216+(j-.5f*(l-1))*55,49,label?Black:ink,n%3==1?Gothic:Mincho,68);
                if(a%2==0){Line(20,404,92,404,3,foil);Text("海",56,434,32,foil,Mincho);}
                else Text("文庫",56,427,32,foil,Mincho);
                Rect(0,467,A,49,label?foil:Paper);Text((n+1).ToString("D2"),56,491,36,Black);
                Rect(0,522,A,5,foil);
            });
        }
        for(int i=0;i<4;i++){
            int n=i;
            string cloth=new[]{Deep,"7B4258","9B513B","435482"}[i];
            Panel("cover"+i,470,680,cloth,delegate{
                Border(19,4,"EBCD8D");Border(29,1,"EBCD8D");
                Text(new[]{"夏 凪","海 鳥","路 線","星 空"}[n],235,151,117,Paper,Mincho,372);
                Text(new[]{"島 の 記 憶","岬 の 記 録","夏 の 旅","夜 の 海"}[n],235,283,53,Paper,Mincho);
                Spot(235,424,60,"EBCD8D");
                for(int k=0;k<7;k++){float w=196-17*k;Line(235-w,445+k*14,235+w,445+k*14,6,cloth);Line(235-w,450+k*14,235+w,450+k*14,4,"EBCD8D");}
                Text("V O L .    0 "+(n+1),235,604,27,Paper,Roman);
            });
        }
    }
}
