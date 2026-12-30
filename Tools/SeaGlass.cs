using System;
using System.Drawing;

static partial class Letterpress
{
    // One atlas for the four souvenir labels and enamel plaques. The circular
    // instruments use moving needles as geometry over these unlit markings.
    static void Can(int i){
        string[] title={"青空ラムネ","さくらんぼ","島レモン","港の珈琲"};
        string[] english={"SUMMER SODA","CHERRY SODA","SETO LEMON","ICED COFFEE"};
        string[] ink={"174989","AC3147","DD871A","4C3533"};
        string[] rim={"8EB4DC","EC6351","F1C537","87553A"};
        Panel("s_can"+i,536,514,ink[i],delegate{
            Rect(0,23,A,4,Gold);
            Rect(0,485,A,4,Gold);
            for(int j=0;j<18;j++){
                float x=(27+j*311)%517, y=71+(j*41)%296;
                Ring(x,y,5+j%4*3,2,rim[i]);
            }
            Spot(268,175,113,Paper);
            Ring(268,175,99,3,ink[i]);
            if(i==0){
                // A sail above the harbour.
                using(var b=Fill(ink[i]))g.FillPolygon(b,new[]{new Point(218,190),new Point(268,98),new Point(268,190)});
                using(var b=Fill(Red))g.FillPolygon(b,new[]{new Point(277,132),new Point(312,190),new Point(277,190)});
                Line(206,203,331,203,11,Deep);
                Line(233,220,295,220,5,rim[i]);
                Line(246,235,318,235,4,rim[i]);
            }else if(i==1){
                Line(231,189,271,116,7,Deep);Line(302,199,271,116,7,Deep);
                using(var b=Fill(Blue))g.FillEllipse(b,260,110,56,23);
                Spot(231,192,39,ink[i]);Spot(302,211,37,rim[i]);
                Spot(219,176,8,W);Spot(291,196,7,W);
            }else if(i==2){
                Spot(268,175,76,rim[i]);Ring(268,175,64,7,Paper);
                for(int j=0;j<8;j++){
                    double a=Math.PI*j/4;
                    Line(268,175,268+61*(float)Math.Cos(a),175+61*(float)Math.Sin(a),5,Paper);
                }
                using(var b=Fill(Deep))g.FillEllipse(b,269,97,55,23);
            }else{
                Ring(315,188,26,11,ink[i]);
                Spot(260,182,54,ink[i]);Rect(206,181,108,26,ink[i]);
                Rect(192,119,144,53,Paper);
                Line(193,175,327,175,7,ink[i]);Line(202,236,323,236,7,ink[i]);
                for(int j=0;j<3;j++)Line(232+j*21,153,242+j*21,118,6,rim[i]);
            }
            Text(title[i],268,340,68,Paper,Mincho,354);
            Text(english[i],268,399,25,Paper,Latin,318);
            Text("夏 凪  製 造 所     250 ml",268,452,19,Paper,Gothic,302);
        });
    }
    static void Instrument(int id){
        Panel("s_meter"+id,478,478,"F3EDD5",delegate{
            Ring(239,239,221,4,Black);Ring(239,239,214,2,Gold);
            int div=id==0?60:50;
            for(int j=0;j<=div;j++){
                double a=(137+j*266f/div)*Math.PI/180;
                float x=(float)Math.Cos(a),y=(float)Math.Sin(a);
                int b=j%5==0?169:185;
                string ink=j>div*.832?Red:Black;
                Line(239+201*x,239+201*y,239+b*x,239+b*y,j%5==0?5:3,ink);
                if(j%5==0)Text(id==0?(j*2).ToString():(j*20).ToString(),239+141*x,239+141*y,26,ink,Latin,50);
            }
            Text(id==0?"速 度 計":"圧 力 計",239,173,22,Deep,Gothic);
            Text(id==0?"km/h":"kPa",239,308,27,Black,Roman);
            Text(id==0?"N-07":"BC    MR",239,348,21,Red,Latin);
            for(int i=0;i<2;i++){Spot(198+82*i,380,6,Black);Line(194+82*i,380,202+82*i,380,2,W);}
        });
    }
    static void SeaGlass(){
        Panel("s_author",528,144,"1E4150",delegate{
            Border(6,3,"E3B96A");
            Text("地图作者：帕苏卡露",264,47,48,Paper,China,460);
            Text("（@Pasukalu0）",264,103,40,"FFE0A2",China,395);
            for(int side=-1;side<=1;side+=2){
                Line(264+side*155,103,264+side*223,103,2,Gold);
                Spot(264+side*232,103,4,Gold);
            }
        });
        string[] scents={"檜木","蜜柑","潮風","白茶","薄荷"};
        string[] perfume={"HINOKI","MIKAN","SHIOKAZE","WHITE TEA","MINT"};
        string[] lacquer={"1C6559","A24429","214779","846044","39756C"};
        for(int j=0;j<5;j++){
            int n=j;
            Panel("s_aroma"+j,172,112,Paper,delegate{
                string c=lacquer[n];
                Border(4,2,c); Rect(9,8,154,19,c);
                Text("夏 凪 香 房",86,17,15,Paper,Gothic,126);
                Text(scents[n],86,55,39,c,Mincho,89);
                Text(perfume[n],86,90,15,c,Latin,136);
                for(int side=-1;side<=1;side+=2){
                    int x=86+side*56;
                    Ring(x,54,11,2,Gold);
                    if(n==1){Spot(x,55,6,"E39731");Line(x,49,x+4,46,2,"58835C");}
                    else if(n==2){for(int k=-1;k<=1;k++)Line(x-7,55+4*k,x+7,52+4*k,2,c);}
                    else{Line(x,60,x,48,2,c);for(int k=0;k<2;k++)for(int s=-1;s<=1;s+=2)Line(x,54+5*k,x+s*5,49+5*k,2,c);}
                }
            });
        }
        for(int i=0;i<4;i++)Can(i);
        Instrument(0);Instrument(1);
        Panel("s_duty",420,570,Paper,delegate{
            Border(9,4,Deep);
            Text("夏凪線　運転時刻表",210,54,36,Black,Gothic,372);
            Text("平 日   707 列車   普 通",210,107,25,Red,Gothic,351);
            string[] s={"夏　凪","汐見坂","青葉台","風　待","灯台下","星ヶ浜"};
            string[] b={"17 : 08","17 : 12","17 : 15","17 : 18","17 : 22","17 : 27"};
            for(int i=0;i<6;i++){
                Line(21,140+56*i,399,140+56*i,2,Blue);
                Text(s[i],118,168+i*56,29,Black,Mincho);
                Text(b[i],298,168+i*56,31,Black,Latin);
            }
            Line(21,476,399,476,2,Blue);Line(210,140,210,476,2,Blue);
            Text("指 差 確 認　・　安 全 第 一",210,518,26,Red,Gothic,365);
        });
        Panel("s_vendor",670,122,Deep,delegate{
            Border(6,3,Warm);
            Text("冷 た い お 飲 み 物 　  無 料",335,42,38,Paper,Gothic,595);
            Text("按键出货　下方取罐    /    FREE  ·  PRESS & COLLECT",335,87,23,Paper,China,610);
        });
        Panel("s_lens",592,124,Deep,delegate{
            Border(6,3,Gold);
            Text("海　を　の　ぞ　く",296,41,44,W,Gothic);
            Text("点击切换远景　·　第四次关闭",296,89,26,Paper,China);
        });
        Panel("s_tea",616,237,Paper,delegate{
            Border(10,4,Deep);
            Text("おかわり自由",308,61,55,Deep,Mincho);
            Line(41,104,575,104,3,Red);
            Text("拿起后点左键喝一口　喝完再点续满",308,143,31,Black,China,545);
            Text("右键放下会悬停    /    SIP  ·  REFILL",308,191,28,Blue,China,540);
        });
        Panel("s_fan",540,110,Paper,delegate{
            string[] keys={"切","弱","中","強"};
            for(int j=0;j<4;j++)Text(keys[j],68+j*135,55,79,j==0?Red:Deep,Gothic);
        });
        Panel("s_panel",576,117,Black,delegate{
            string[] keys={"前照灯","戸　閉","制　動","ワイパー"};
            for(int j=0;j<4;j++)Text(keys[j],72+j*144,54,31,Paper,Gothic,118);
        });
        Panel("s_portal",618,152,Deep,delegate{
            Border(9,4,Gold);
            Text("汐 見 隧 道",309,58,63,Paper,Mincho);
            Text("S H I O M I      1 9 3 2",309,117,24,Gold,Roman);
        });
        Panel("s_lobby",369,240,Paper,delegate{
            Border(7,3,Deep);Frame(160,20,48,43,4,Blue);Line(175,53,195,30,3,Blue);
            Text("大厅镜",184,114,64,Black,China);
            Text("LOBBY",184,183,33,Blue);
        });
        Panel("s_room",369,240,Paper,delegate{
            Border(7,3,Red);Frame(160,20,48,43,4,Red);Line(175,53,195,30,3,Red);
            Text("卧室镜",184,114,64,Black,China);
            Text("BEDROOM",184,183,33,Red);
        });
        Panel("s_header",792,136,Deep,delegate{
            Text("海 辺 の 時 間",396,43,68,Paper,Mincho);
            Text("抓取上方提手   ·   放下悬停后操作",396,104,31,Paper,China);
        });
        Panel("s_hook",540,114,Paper,delegate{
            Border(6,3,Deep);
            Text("召 回 面 板",270,42,43,Deep,China);
            Text("RECALL    /    LOCAL",270,84,22,Red);
        });
        Panel("s_dip",425,170,Deep,delegate{
            Border(7,2,Paper);
            Text("海 へ の 階 段",212,42,40,Paper,Mincho);
            Text("浅滩　·　沿台阶下水　·　原路上岸",212,93,23,Paper,China,391);
            Text("↓    T I D E   P O O L     /    0.5 m    ↓",212,135,18,Gold,Gothic);
        });
        Panel("s_night",540,142,"202F4B",delegate{
            Border(6,3,Gold);
            for(int j=0;j<2;j++){
                for(int k=0;k<18;k++){
                    double a=k*Math.PI/9;
                    float x=(float)Math.Cos(a),y=(float)Math.Sin(a);
                    float u=62+j*416,v=57;
                    int rad=k%2==0?32:23;
                    Line(u+9*x,v+9*y,u+rad*x,v+rad*y,2.8f,k%2==0?"FFF0C3":"EE7646");
                    Spot(u+(rad+5)*x,v+(rad+5)*y,2.3f,Gold);
                }
            }
            Text("夏　凪　花　火",270,48,49,Paper,Mincho,309);
            Text("点亮花火　·　再按停止　 /　LOCAL",270,106,25,W,China,492);
        });
    }
}
