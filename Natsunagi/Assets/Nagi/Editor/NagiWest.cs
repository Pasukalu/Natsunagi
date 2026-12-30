using UnityEngine;
public static class NagiWest {
    public static void Run(){
        Spot Shot(string name,float x,float y,float z,float a,float b,float c,float fov,int mode=0){
            return new Spot{n=name,p=new[]{x,y,z},aim=new[]{a,b,c},angle=fov/1.31f,dark=mode==2,dusk=mode==1};
        }
        var list=new[]{
          Shot("01 West pier",-10.47f,1.54f,-20.65f,-14.23f,2.68f,-27.14f,91),
          Shot("02 Above the water",-15.91f,3.74f,-29.38f,-5.72f,1.54f,-23.32f,89),
          Shot("03 Watch shelter",-15.97f,3.53f,-29.54f,-13.09f,3.12f,-27.31f,84,1),
          Shot("04 Tide office",-4.01f,1.56f,-22.47f,-4.07f,1.627f,-19.27f,101),
          Shot("05 Closed for the day",-5.56f,1.59f,-20.947f,-3.815f,1.68f,-19.48f,75,2),
          Shot("06 Last ferry",-8.163f,1.52f,-21.66f,-14.49f,2.357f,-27.45f,85,1),
          Shot("07 Night watch",-10.59f,1.49f,-21.602f,-14.32f,2.34f,-26.36f,76,2),
          Shot("08 Notice",-3.931f,1.59f,-21.12f,-4.04f,1.723f,-19.47f,71),
          Shot("09 Port walk",-11.365f,1.59f,-21.483f,-4.174f,1.146f,-20.85f,86),
          Shot("10 Waterline",-7.412f,.347f,-34.12f,-13.5f,.607f,-27.53f,76)
        };
        NagiRender.Shoot(2560,1440,"../Gallery/West",true,list);
    }
}
