using UnityEngine;

public static class NagiClose {
    static Vector3 P(float x,float y,float z)=>new Vector3(x,y,z);
    static Spot View(string label, Vector3 p,Vector3 q,float hfov,int sky=0) =>
        new Spot{n=label,p=new[]{p.x,p.y,p.z},aim=new[]{q.x,q.y,q.z},angle=hfov/1.31f,dark=sky==2,dusk=sky==1};
    public static void Run(){
        NagiRender.Shoot(1920,1080,"../QA/Summer/Close",true,new[]{
            View("01 Sill",P(-.768f,.553f,1.394f),P(-1.938f,.592f,1.846f),60),
            View("02 Pleats",P(-6.167f,.733f,-4.092f),P(-7.297f,.673f,-4.921f),57),
            View("03 Branches",P(-13.213f,1.369f,-14.49f),P(-15.831f,1.772f,-11.744f),85),
            View("04 Canopy",P(-14.774f,1.731f,-13.636f),P(-16.02f,2.477f,-12.483f),63),
            View("05 Lantern",P(-12.955f,1.202f,-17.329f),P(-14.335f,.211f,-16.374f),74),
            View("06 Bloom",P(-14.287f,.722f,-17.354f),P(-13.605f,.218f,-17.453f),62),
            View("07 Laurel",P(4.488f,1.599f,3.529f),P(5.509f,2.65f,6.391f),85),
            View("08 Maple",P(-10.971f,1.342f,-10.674f),P(-9.64f,1.172f,-9.514f),84),
            View("09 Walkway",P(-8.41f,1.54f,-5.572f),P(-8.275f,1.16f,-7.332f),81),
            View("10 Porcelain",P(-12.919f,.855f,-10.94f),P(-13.25f,.676f,-10.478f),56),
            View("11 Lamplight",P(-5.932f,1.05f,-3.995f),P(-6.668f,.598f,-5.081f),77,2),
            View("12 At the pier",P(-14.174f,1.043f,-13.925f),P(-15.852f,.879f,-15.022f),72,1),
            View("13 Lantern fish",P(-5.113f,1.536f,-4.941f),P(-4.935f,1.605f,-5.634f),76),
            View("14 Morning",P(-4.368f,1.44f,-2.414f),P(-6.176f,1.032f,-4.276f),87),
            View("15 Blue shade",P(3.114f,.957f,4.588f),P(3.783f,.753f,5.927f),67),
            View("16 Below the bough",P(-16.053f,1.698f,-12.958f),P(-15.574f,2.412f,-12.288f),79),
            View("17 Gate lantern",P(-10.29f,.79f,-12.945f),P(-9.325f,.556f,-11.424f),72,1),
            View("18 Lane lantern",P(-11.124f,.74f,-13.48f),P(-9.679f,.568f,-14.702f),72,2),
            View("19 Pond lantern",P(-11.209f,.872f,-17.712f),P(-12.897f,.57f,-18.264f),77,1)
        });
    }
}
