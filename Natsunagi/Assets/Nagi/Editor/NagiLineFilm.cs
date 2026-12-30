using System;
using System.IO;
using UnityEditor;
using UnityEngine;

public static class NagiLineFilm
{
    public static void Run()=>NagiTour.CoastFilm();
}

public static partial class NagiTour
{
    const string coastFolder="../Work/CoastFilm";
    const int coastLength=20*90;
    static Spot[] coast;
    public static void CoastFilm(){
        Directory.CreateDirectory(coastFolder);
        SessionState.SetBool(Key+".Coast",true);
        Begin(false);
    }
    static void ShootCoast(){
        if(frame<0){frame++;return;}
        if(coast==null)coast=NagiLine.Views();
        int cut=frame/90;
        float u=(frame%90)/89f;
        float t=Mathf.Lerp(u,Mathf.SmoothStep(0,1,u),.48f);
        void From(int id,Vector3 a,Vector3 b,Vector3 startAim,Vector3 endAim,float scale=1){
            Spot s=coast[id-1];
            lens.transform.position=s.Position+Vector3.Lerp(a,b,t);
            lens.transform.LookAt(Spot.To3(s.aim)+Vector3.Lerp(startAim,endAim,t));
            lens.fieldOfView=Camera.HorizontalToVerticalFieldOfView(s.angle*1.31f*scale,lens.aspect);
        }
        void West(Vector3 a, Vector3 b, Vector3 focus, Vector3 endFocus, float wide){
            lens.transform.position=Vector3.Lerp(a,b,t);
            lens.transform.LookAt(Vector3.Lerp(focus,endFocus,t));
            lens.fieldOfView=Camera.HorizontalToVerticalFieldOfView(wide,lens.aspect);
        }
        var zero=Vector3.zero;
        switch(cut){
            case 0: From(3,V(-.84f,.19f,-.21f),V(.55f,-.052f,.07f),V(0,-.22f,-.53f),V(0,.161f,.188f));break;
            case 1: From(1,V(.184f,.023f,-.117f),V(-.93f,-.39f,.047f),V(.13f,0,.213f),V(-.784f,.332f,-.183f));break;
            case 2: From(10,zero,zero,zero,zero);break;
            case 3: From(11,zero,zero,zero,zero,.862f);break;
            case 4: From(12,zero,zero,zero,zero,1.03f);break;
            case 5: From(7,V(-.142f,.201f,0),V(.105f,-.112f,-.031f),V(-.079f,.116f,0),V(.057f,-.109f,0));break;
            case 6: From(8,V(-.123f,-.041f,.176f),V(.558f,.089f,.027f),V(-.48f,-.221f,-.099f),V(.295f,.066f,0),.91f);break;
            case 7: From(14,V(-.11f,.034f,.007f),V(.194f,.011f,-.076f),V(-.148f,-.066f,-.27f),V(.604f,.084f,.193f));break;
            case 8: From(20,V(0,.112f,2.358f),V(0,-.013f,-3.114f),V(0,.1f,-1),V(0,.046f,-6));break;
            case 9: From(13,V(.065f,-.02f,.117f),V(-.101f,-.11f,-.053f),V(0,-.24f,.165f),V(0,.068f,-.197f));break;
            case 10: From(17,V(.417f,.056f,.805f),V(-.053f,.158f,1.95f),V(0,-.73f,.23f),V(-.519f,-.22f,.939f));break;
            case 11: {
                // Pace the first skiff while the coast passes behind it.
                float a=Time.timeSinceLevelLoad*.117f-1.34f;
                Vector3 ship=V(-3+18*Mathf.Cos(a),.146f,51+13.6f*Mathf.Sin(a));
                lens.transform.position=V(4.05f,1.445f-.133f*t,21.69f);
                lens.transform.LookAt(ship);
                lens.fieldOfView=2f*Mathf.Atan(6.91f/Vector3.Distance(lens.transform.position,ship))*Mathf.Rad2Deg;
                if(frame%90==33)Press("Panel · 夕照");
                break;
            }
            case 12: From(4,V(-.541f,.087f,.133f),V(.214f,-.092f,-.13f),V(0,-.086f,.114f),V(0,.523f,-.184f));break;
            case 13: West(V(-10.88f,1.51f,-21.04f),V(-12.84f,1.59f,-21.43f),V(-14.29f,2.38f,-26.6f),V(-14.26f,2.56f,-26.96f),87);break;
            case 14: West(V(-14.32f,1.66f,-22.42f),V(-14.32f,3.86f,-26.95f),V(-14.3f,2.76f,-27.14f),V(-14.32f,3.58f,-34),82);break;
            case 15: West(V(-15.99f,3.69f,-29.33f),V(-15.43f,3.41f,-29.66f),V(-13.03f,3.21f,-27.49f),V(-12.64f,3.17f,-27.41f),81);break;
            case 16: West(V(-13.35f,3.72f,-29.72f),V(-12.45f,3.72f,-29.52f),V(-4.41f,1.43f,-26.33f),V(-5.42f,1.53f,-23.166f),77);break;
            case 17: West(V(-8.47f,.58f,-34.71f),V(-6.21f,.82f,-33.01f),V(-13.7f,1.31f,-27.48f),V(-13.37f,1.49f,-27.72f),77);
                if(frame%90==43)Press("Panel · 星夜");break;
            case 18: West(V(-5.75f,1.515f,-21.279f),V(-4.928f,1.611f,-21.041f),V(-3.933f,1.64f,-19.42f),V(-3.91f,1.73f,-19.49f),79);break;
            case 19: West(V(-10.15f,1.455f,-21.631f),V(-11.068f,1.621f,-21.32f),V(-14.35f,2.651f,-26.27f),V(-14.316f,2.493f,-26.533f),88);break;
        }
        Capture(coastFolder+"/"+frame.ToString("D4")+".jpg");
        if(frame%90==0)Debug.Log("NAGI Coast shot "+cut+", frame "+frame+" / "+coastLength);
        frame++;
        if(frame<coastLength)return;
        Debug.Log("NAGI Coast recorded "+frame+" ClientSim frames, skipped "+skips);
        SessionState.SetBool(Key+".Coast",false);
        Finish(skips==0?0:42);
    }
}
