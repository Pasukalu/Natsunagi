using System;
public static class NagiCover {
    static Spot View(string name,float x,float y,float z,float dx,float dy,float angle,bool sunset=true){
        return new Spot{n=name,p=new[]{x,y,z},aim=new[]{x+dx,y+dy,z+50},angle=angle/1.31f,dusk=sunset};
    }
    public static void Run(){
        NagiRender.Shoot(2560,1920,"../QA/Cover",true,new[]{
            View("Pier",3.45f,1.52f,15.9f,-4,4,85),
            View("Lights",3.41f,1.47f,14.1f,-7,4,79),
            View("West",4.66f,1.58f,16.4f,-14,4,82),
            View("Summer",4.66f,1.55f,16.4f,-14,4,82,false),
            View("Shore",1.35f,1.52f,16.95f,-6,4,74),
            View("Cape",-5.81f,1.61f,13.99f,-12,5,49,false)
        });
    }}
