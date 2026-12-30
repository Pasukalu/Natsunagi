using UnityEngine;
using System.Linq;
using UdonSharpEditor;
using static IslandAssets;
public static partial class NagiAssemble {
 static void Workshops(){
  foreach(var s in plan.craft){
   var root=AimTarget(s,Group("45 Minami").transform);
   var u=root.AddUdonSharpComponent<NagiWorkshop>();
   u.mode=s.index;u.part=Child("Craft "+s.n,root.transform);
   u.cloth=new GameObject[0];
   if(s.index==0){
    var gate=Node("Door panel",u.part,s.Position,s.Rotation);
    gate.layer=11;Block(gate,new Vector3(1.21f,1.99f,.083f));
   }
   if(s.index==1){
    u.cloth=Enumerable.Range(0,4).Select(k=>Child("Craft Scarf "+k,u.part).gameObject).ToArray();
    for(int i=1;i<4;i++)u.cloth[i].SetActive(false);
   }
   if(s.index==2)u.boat=Child("Craft Model boat",root.transform);
   u.cue=Sound(new[]{"Slider","Pour","Wiper","Cotton","GlassTap"}[s.index],root.transform,.57f,false,s.Position,true);
   if(s.index==4)u.cue.pitch=.64f;
   var b=BakeUdon(u);b.proximity=2.46f;b.interactText=s.label;
  }
 }
}
