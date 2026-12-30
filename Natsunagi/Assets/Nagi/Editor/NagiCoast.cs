using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using static IslandAssets;
public static class NagiCoast {
 static Vector3 P(float a,float b,float c)=>new Vector3(a,b,c);
 public static Spot[] Angles(){
    Spot View(string name,Vector3 a,Vector3 b,float angle,int light=0)=>new Spot{n=name,p=new[]{a.x,a.y,a.z},aim=new[]{b.x,b.y,b.z},angle=angle/1.31f,dark=light==2,dusk=light==1};
    return new[]{
    View("78 Strait",P(6.92f,1.36f,-22.09f),P(9f,2.32f,-44.12f),76),
    View("79 High water",P(-10.1f,1.43f, -9.13f),P(-28, -.13f,68),79),
    View("80 Garden",P(-13.08f,1.18f,-12.24f),P(-14.12f,.63f,-16.63f),83),
    View("81 Maple",P(-10.97f,1.32f,-10.65f),P(-9.65f,1f,-9.49f),85),
    View("82 Terminus",P(5.074f,1.61f,8.172f),P(8.86f,-.41f,6.478f),82),
    View("83 Cab",P(9.04f,1.33f,1.739f),P(9.04f,1.265f,3.3f),80),
    View("84 Controls",P(8.909f,1.407f,2.518f),P(8.956f,1.142f,3.199f),80),
    View("85 Drinks",P(-5.74f,1.367f,5.16f),P(-7.223f,.953f,4.416f),87),
    View("86 Breeze",P(-6.47f,1.358f,.593f),P(-6.99f,1.25f,-.42f),57),
    View("87 Observatory",P(2.335f,1.31f,20.382f),P(1.596f,1.27f,21.15f),61),
    View("88 Seto",P(-5.81f,1.61f,13.99f),P(-29f,7.62f,73.7f),51),
    View("89 White sails",P(2.76f,1.55f,21.564f),P(1f,5.326f,57),84),
    View("90 Last light",P(5.883f,1.65f,-21.81f),P(9.033f,2.606f,-44),66,1),
    View("91 Evening in Shione",P(-12.07f,1.108f,-15.37f),P(-14.851f,.441f,-16.79f),82,1),
    View("92 Evening watch",P(3.78f,1.616f,21.53f),P(-5.11f,8.76f,62),82,2),
    View("93 Harbour side",P(-8.18f,1.495f,-22.12f),P(8.6f,1.7f,-41),73),
    View("94 West wall",P(-10.43f,1.173f,-8.415f),P(-8.84f,.389f,-2.579f),73),
    View("95 Rock pool",P(-13.66f,.814f,-14.472f),P(-14.89f,.286f,-16.874f),69),
    View("96 Northbound",P(6.84f,1.344f,5.338f),P(9.18f,1.151f,3.323f),78),
    View("97 The keeper",P(-9.07f,2.199f,44.01f),P(-31,9.75f,75),44),
    View("98 Tunnel",P(8.422f,1.388f,-36),P(9.011f,2.502f,-44.6f),78),
    View("99 Harbour road",P(-11.235f,1.43f,-21.02f),P(4.17f,2.12f,-43.36f),50,2)};
 }
 public static void Run()=>NagiRender.Shoot(1920,1080,"../QA/SeaGlass/After",false,Angles());
}
public static class NagiBefore {
 public static void Run()=>NagiRender.Shoot(1440,810,"../QA/SeaGlass/Before",false,NagiCoast.Angles());
}
