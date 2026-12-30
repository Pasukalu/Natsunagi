using System;
using System.IO;
using System.Linq;
using UnityEngine;
using static IslandAssets;

// Repeatable near-field camera marks for the south quay and wet streets.
public static class NagiLine
{
    public static Spot[] Views(){
        Spot Cam(string name,Vector3 eye,Vector3 at,float horizontal,int light=0){
            return new Spot{n=name,p=new[]{eye.x,eye.y,eye.z},aim=new[]{at.x,at.y,at.z},angle=horizontal/1.31f,
                dark=light==2,dusk=light==1};
        }
        Vector3 V(float x,float y,float z)=>new Vector3(x,y,z);
        return new[]{
            Cam("01 Passing shower",V(-6.3f,1.49f,-20.365f),V(-8.6f,.03f,-20.82f),87),
            Cam("02 Shione",V(-6.47f,.49f,-20.47f),V(-11.833f,.643f,-21.34f),79),
            Cam("03 Alley",V(-4.98f,.427f,-12.87f),V(2.977f,.419f,-13.46f),84),
            Cam("04 Last light",V(-4.98f,.427f,-12.87f),V(2.977f,.419f,-13.46f),84,1),
            Cam("05 Lantern rain",V(-4.98f,.427f,-12.87f),V(2.977f,.419f,-13.46f),84,2),
            Cam("06 After the rain",V(5.37f,1.524f,-5.96f),V(4.53f,.23f,-.65f),78),
            Cam("07 Fish boxes",V(-5.87f,1.124f,-20.907f),V(-6.477f,.612f,-19.752f),64),
            Cam("08 Ropes",V(-.713f,1.503f,-20.986f),V(-.315f,1.374f,-19.517f),78),
            Cam("09 Rope detail",V(-1.21f,1.252f,-20.163f),V(-.807f,1.031f,-19.601f),62),
            Cam("10 Eaves",V(-9.009f,1.521f,-13.657f),V(-9.667f,2.88f,-10.148f),87),
            Cam("11 Flowers",V(-2.083f,1.087f,-13.368f),V(-2.98f,.49f,-14.102f),63),
            Cam("12 White flowers",V(-2.036f,.716f,4.09f),V(-1.803f,.529f,2.986f),77),
            Cam("13 Quiet water",V(-12.074f,1.275f,-16.587f),V(-14.974f,.43f,-16.931f),74),
            Cam("14 Cab",V(8.517f,1.278f,2.704f),V(7.834f,1.393f,3.294f),95),
            Cam("15 Outbound",V(-15.76f,1.271f,-18.586f),V(-18.45f,.983f,-18.9f),82),
            Cam("16 Fishing boat",V(-5.742f,1.458f,-22.322f),V(-6.89f,-.693f,-25.33f),86),
            Cam("17 Pier",V(10.967f,-.061f,22.215f),V(3.35f,-.258f,19.112f),82),
            Cam("18 Near sunset",V(10.967f,-.061f,22.215f),V(3.35f,-.258f,19.112f),82,1),
            Cam("19 Crossing",V(5.17f,1.535f,-12.619f),V(8.514f,.046f,-13.241f),82),
            Cam("20 Rails",V(9.003f,1.346f,-17.658f),V(9.003f,.17f,-29.166f),71),
            Cam("21 Platform",V(5.31f,.495f,4.763f),V(1.182f,.661f,4.962f),80),
            Cam("22 Cloud bank",V(4.21f,1.36f,21.587f),V(.783f,4.14f,39.43f),72),
            Cam("23 Quayside",V(-12.49f,1.225f,-21.83f),V(-7.338f,-.287f,-24.116f),81,1),
            Cam("24 Rain on stone",V(-5.17f,1.44f,-20.65f),V(-7.883f,0f,-20.837f),79),
        };
    }
    public static void Run(){
        bool full=Environment.GetEnvironmentVariable("NAGI_LINE_HD")=="1";
        string ids=Environment.GetEnvironmentVariable("NAGI_LINE_IDS");
        var list=Views();
        if(!string.IsNullOrEmpty(ids))list=list.Where(v=>ids.Split(',').Contains(v.n.Substring(0,2))).ToArray();
        NagiRender.Shoot(full?2560:1056,full?1440:594,full?"../Gallery/Line":"../QA/Line/Review",full,list);
        Debug.Log("NAGI Coastal studies "+list.Length+" frames, final="+full);
    }
}
