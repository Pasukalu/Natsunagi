// Small-format prints for the fishing lane, the potter and the garden.
using System;
using System.Drawing;
static partial class Letterpress
{
    const string SeaInk="29374B", Burnt="A23927", Ochre="E8B351", Fern="76523E", Clay="6D4631";
    static void Vertical(string title,float cx,float cy,float hz,string color,string font=Mincho){
        for(int i=0;i<title.Length;i++)Text(title.Substring(i,1),cx,cy+(i-(title.Length-1)*.5f)*hz,hz*.922f,color,font,hz);
    }
    static void Ripple(float x,float y,int n,float period,float height,float weight,string col){
        for(int i=0;i<n;i++)for(int j=0;j<24;j++){
            float a=(float)(Math.PI/12*j);
            float p=x+(i+j/24f)*period;
            Line(p,y+(float)Math.Cos(a)*height,p+period/24f,y+(float)Math.Cos(a+Math.PI/12)*height,weight,col);
        }
    }
    static void Swallow(float x,float y,float s,string col){
        Line(x-37*s,y-13*s,x-12*s,y-7*s,4*s,col);
        Line(x-13*s,y-8*s,x,y+5*s,6*s,col);
        Line(x,y+5*s,x+16*s,y-5*s,5*s,col);
        Line(x+16*s,y-5*s,x+37*s,y-6*s,4*s,col);
    }
    static void Minato(){
        Panel("m_walk",787,438,Paper,delegate{
            Border(11,4,SeaInk);
            Text("夏 凪 散 步 帖",394,84,76,SeaInk,China,670);
            Line(47,152,740,152,3,SeaInk);
            Text("拿起散步帖，按使用键翻页",394,209,46,Black,China,699);
            Text("靠近印台再按一次，即可盖章",394,289,45,Red,China,698);
            Text("USE TO TURN A PAGE OR COLLECT A STAMP",394,379,28,SeaInk,Latin,671);
        });
        Panel("m_light",208,733,"BEBAA9",delegate{
            Vertical("常夜燈",105,324,161,"4F5143",Mincho);
            Text("夏凪港",104,634,46,Black,Mincho,159);
        });
        Panel("m_nagi",548,193,Deep,delegate{
            Border(10,4,W);Text("夏 凪 漁 港",275,75,71,Paper,Mincho,431);
            Text("NATSUNAGI   /   07",275,148,30,Paper,Roman);
        });
        Panel("m_ocean",429,156,Paper,delegate{
            Border(8,4,SeaInk);Text("瀬戸内　しらす",213,75,47,Blue,Gothic,380);
        });
        Panel("m_summer",335,165,Red,delegate{
            Border(7,3,Paper);Text("夏 休 み",166,57,51,Paper,Mincho,257);
            Text("7.20    —    8.31",166,119,28,Paper,Roman);
        });
        Panel("m_harbor",735,185,Paper,delegate{
            Border(8,3,Deep);Text("港 ま で　こ の 先",367,66,63,Deep,Mincho,648);
            Text("T O   T H E   H A R B O U R",367,137,28,Burnt,Roman);
        });
        Panel("m_lane",880,235,SeaInk,delegate{
            Border(10,4,Paper);Border(19,1,Paper);
            Text("風 待 ち 小 路",445,88,106,Paper,Mincho,695);
            Text("K A Z E M A C H I    /    O L D   P O R T",440,177,31,"EDCD9B",Roman);
            Swallow(97,145,.88f,W);Swallow(781,63,.87f,W);
        });
        Panel("m_ice",318,422,Paper,delegate{
            Rect(0,0,A,28,Red);Spot(242,73,37,"F5AD78");Swallow(74,70,.92f,Blue);
            Text("氷",157,207,229,Red,Mincho);
            Rect(0,362,318,90,"38799D");
            for(int k=0;k<5;k++)Ripple(-12,323+21*k,4,86,11,8,k<2?"38799D":Paper);
        });
        Panel("m_sweets",727,184,"702F1D",delegate{
            Border(9,3,"F6E4BE");Text("甘 味 処　な ぎ さ",364,91,91,"FFF2CF",Mincho,643);
        });
        Panel("m_menu",388,548,Paper,delegate{
            Border(11,3,Burnt);Text("夏 の 氷",193,70,60,Red,Mincho);
            Line(40,121,348,121,3,Red);
            string[] names={"瀬戸内レモン","宇治金時","いちごミルク","冷やし飴"};
            for(int i=0;i<4;i++){
                Text(names[i],42,174+i*66,35,Black,Gothic,213,-1);
                Text(new[]{"550","650","500","300"}[i],344,174+i*66,33,Burnt,Roman,72,1);
            }
            Line(40,425,348,425,2,Red);
            Text("十一時 〜 日暮れ",194,479,32,Black,Mincho,312);
        });
        Panel("m_kiln",646,177,"EFE1C5",delegate{
            Border(9,3,Clay);Spot(86,88,50,Burnt);Text("窯",86,88,66,Paper,Mincho);
            Text("白 波 陶 房",387,88,92,Clay,Mincho,414);
        });
        Panel("m_dye",211,623,"31476D",delegate{
            Border(10,3,"D0DCD2");Vertical("藍染め",105,235,105,Paper);
            Spot(104,476,44,"F2E6C8");
            for(int j=0;j<5;j++)Ripple(13,475+j*17,3,61,7,6,j%2==0?"31476D":"F2E6C8");
        });
        Panel("m_port",615,171,Paper,delegate{
            Border(9,3,Deep);Text("漁 港　 ↓　船 着 場",307,67,62,Deep,Gothic,540);
            Text("F I S H I N G    H A R B O U R",309,129,22,Burnt,Roman);
        });
        Panel("m_address",176,235,"464038",delegate{
            Border(7,3,W);Text("夏凪町",88,48,40,W,Gothic);
            Line(19,87,157,87,2,W);
            Text("3 - 7",88,155,61,Paper,Latin);
        });
        Panel("m_fire",267,118,Red,delegate{
            Border(7,2,W);Text("火の用心",133,59,49,W,Gothic);
        });
        Panel("m_fish",652,168,SeaInk,delegate{
            Border(9,3,Paper);Text("汐 見 船 具 店",325,83,79,Paper,Mincho,556);
        });
        Panel("m_boat",419,116,Paper,delegate{
            Text("第 八 夏 凪 丸",209,55,57,Black,Gothic,378);
        });
        Panel("m_house",173,555,"EFE2C6",delegate{
            Border(10,3,Fern);Vertical("汐音の庭",86,265,99,Fern);
            Spot(86,489,15,Red);
        });
        Panel("m_stamp",208,208,"FFF6E4",delegate{
            Ring(104,104,94,5,SeaInk);Ring(104,104,82,2,SeaInk);
            Text("白波",104,85,60,SeaInk,Mincho);
            Ripple(49,135,2,55,7,5,SeaInk);
        });
        Panel("m_letter",538,721,"FFF7DD",delegate{
            Rect(0,0,A,11,Burnt);
            Text("七 月 十 一 日",272,58,43,Clay,Mincho);
            Line(40,107,498,107,2,Clay);
            string[] lines={"今朝、風鈴をひとつ、","軒下に戻しました。","目を閉じて耳を澄ますと、","湯のみの底にも、","かすかに海が鳴ります。"};
            for(int j=0;j<lines.Length;j++){
                Line(35,202+73*j,504,202+73*j,1,"D1CAB2");
                Text(lines[j],45,172+j*73,38,"353632",Mincho,448,-1);
            }
            Text("澪",444,571,53,Clay,Mincho);
            Stamp(112,594,72,-13,"夏凪","07.11");
            Swallow(297,592,1.19f,SeaInk);Swallow(347,628,.79f,SeaInk);
            for(int i=0;i<3;i++)Ripple(0,684+13*i,8,71,6,3,"8393A9");
        });
        Panel("m_return",597,171,Paper,delegate{
            Border(10,4,SeaInk);Text("夏 凪 駅　→",302,68,70,Deep,Gothic,485);
            Text("N A T S U N A G I   S T A T I O N",295,133,23,Burnt,Roman);
        });
        Panel("m_crate",389,136,"F7BF59",delegate{
            Border(7,3,Burnt);Text("島 み か ん",192,47,54,Burnt,Gothic);
            Text("夏 凪   •   瀬 戸 内",192,103,28,Black,Mincho);
        });
        Panel("m_incense",217,108,Paper,delegate{
            Border(6,2,Fern);Text("蚊 遣 り",108,55,46,Fern,Mincho);
        });
        Panel("m_swallow",192,165,"F7ECCE",delegate{
            Spot(95,69,43,Red);Swallow(87,80,1.71f,SeaInk);
            for(int j=0;j<3;j++)Ripple(0,119+14*j,3,64,6,5,SeaInk);
        });
        Panel("m_net",422,138,SeaInk,delegate{
            Border(5,2,Paper);Text("夏凪漁協   •   網  07",210,52,39,Paper,Gothic,387);
            Text("NATSUNAGI    /    SETOUCHI",211,102,20,Ochre,Roman);
        });
        Panel("m_catch",365,126,"EEEBD7",delegate{
            Border(5,3,Blue);Text("要冷蔵    しらす",182,43,36,Deep,Gothic,323);
            Text("水揚げ　午前 五時半",182,91,24,Burnt,Mincho,318);
        });
        Panel("m_radio",424,104,Deep,delegate{
            Border(5,2,Paper);Text("♫   音 楽    /    B G M",212,50,43,Paper,Gothic,381);
        });
        Panel("m_exit",374,119,Burnt,delegate{
            Border(6,2,Paper);Text("営 業 中",184,59,61,Paper,Mincho);
        });
    }
    static void HarbourPrints(){
        Panel("port_west",680,162,"215454",delegate{
            Border(6,3,"FAEFD4");Spot(83,81,57,Ochre);
            Line(41,84,125,84,5,SeaInk);Line(58,97,108,97,4,SeaInk);
            Line(70,55,85,43,5,SeaInk);Line(85,43,100,55,5,SeaInk);
            Text("潮 見 台",311,61,64,Paper,Mincho,273);
            Text("SHIOMI   /   WEST PIER",310,121,24,Paper,Latin,314);
            Line(491,27,491,135,3,Paper);Text("02",579,77,94,Paper,Latin,116);
        });
        Panel("port_dispatch",756,138,"AE422F",delegate{
            Border(7,3,"FAE9CC");Text("夏凪漁協　南港出張所",373,66,63,Paper,Gothic,672);
        });
        Panel("port_tide",423,503,"1D4143",delegate{
            Border(8,3,"D9D5B9");Text("七月十六日　大潮",208,57,37,Paper,Mincho,363);
            Line(31,96,392,96,3,"89BBB0");
            Text("満潮　06:12   19:05",211,142,33,"FFE5A2",Gothic,353);
            Text("干潮　00:31   12:48",211,202,33,Paper,Gothic,353);
            for(int j=0;j<96;j++){
                double r=Math.PI/24;
                Line(31+3.7f*j,306+39*(float)Math.Cos(r*j),31+3.7f*(j+1),306+39*(float)Math.Cos(r*(j+1)),4,"ADCFCB");
            }
            Spot(120,267,7,Ochre);Spot(297,267,7,Ochre);
            Text("第八夏凪丸　帰港",211,410,36,Paper,Mincho,355);
            Text("西の桟橋は足元に注意",211,462,24,"F9BB66",Gothic,368);
        });
        Panel("port_tour",279,393,"F9E7C5",delegate{
            Rect(11,11,257,371,"E28D52");Spot(139,143,89,"FFF0A9");
            Rect(11,191,257,191,"1B5261");
            for(int j=0;j<6;j++)Line(58+10*j,207+11*j,220-10*j,207+11*j,4,"F8C579");
            Line(178,212,179,91,8,SeaInk);
            for(int j=0;j<67;j++)Line(171-j,180,171-j,105+j,3,Paper);
            Line(93,191,204,191,13,SeaInk);
            Text("夏凪の夕べ",140,311,39,Paper,Mincho,236);
            Text("07.16     /     18:30",140,353,20,"FEDF93",Latin,220);
        });
        Panel("port_lock",207,98,"E7D7AF",delegate{
            Text("漁具庫   03",103,48,32,SeaInk,Gothic,183);
        });
        // The curved paper wraps and drawer cards share Bindery with the
        // tide board. Keep the printable name centred on the nearest arc.
        string[] pantry={"魚醤","七味","青のり","藻塩","昆布","海老","わかめ","白ごま"};
        string[] dyes={"244760","AF4028","166256","315990","5E4433","B6422E","215747","9B5425"};
        for(int i=0;i<pantry.Length;i++){
            int id=i;
            Panel("port_jar"+id,324,128,"FFF0CE",delegate{
                string ink=dyes[id];
                Rect(0,0,324,10,ink);Rect(0,118,324,10,ink);
                Line(0,15,324,15,2,Ochre);Line(0,113,324,113,2,Ochre);
                Text(pantry[id],162,66,77,ink,Gothic,190);
                for(int side=-1;side<=1;side+=2){
                    int x=162+side*128;
                    Spot(x,61,21,ink);
                    Spot(x-3,60,11,Paper);
                    Line(x+2,60,x+13,53,4,Paper);
                    Line(x+2,60,x+13,67,4,Paper);
                    Spot(x-7,58,2,ink);
                    Ripple(x-24,91,2,24,3,2,ink);
                }
            });
        }
        string[] records={"漁券","伝票","日誌","釣針","浮き","釣糸"};
        for(int i=0;i<records.Length;i++){
            int id=i;
            Panel("port_card"+id,240,96,"FFF6DD",delegate{
                string ink=id<3?"2D4A50":"50352D";
                Border(4,3,ink);
                Text(records[id],120,47,66,ink,Gothic,151);
                for(int j=0;j<2;j++)Spot(23+j*194,48,5,"B26A38");
            });
        }
    }
}
