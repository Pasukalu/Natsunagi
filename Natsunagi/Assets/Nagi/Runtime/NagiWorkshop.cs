using UnityEngine;
using UdonSharp;
using VRC.SDKBase;
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiWorkshop:UdonSharpBehaviour {
 public Transform part,boat;
 public GameObject[] cloth;
 public AudioSource cue;
 public int mode,choice;
 private bool busy,open;
 private float t;
 private Vector3 home;
 private Quaternion rest,keel;
 void Start(){home=part.localPosition;rest=part.localRotation;if(boat!=null)keel=boat.localRotation;}
 public override void OnPlayerTriggerEnter(VRCPlayerApi p){if(mode==0&&p.isLocal&&!open&&!busy)Interact();}
 public override void Interact(){
  if(busy)return;
  if(mode==0&&open&&(Networking.LocalPlayer.GetPosition()-transform.position).sqrMagnitude<1.85f)return;
  busy=true;t=0;open=!open;cue.Play();Tick();
 }
 public void Tick(){
  if(!busy)return;
  t=Mathf.Min(1f,t+Mathf.Min(.066f,Time.deltaTime)/(mode==1?2.05f:mode==0?.38f:.92f));
  float u=Mathf.SmoothStep(0f,1f,t);
  float k=open?u:1f-u;
  if(mode==0)part.localPosition=home+rest*Vector3.right*1.26f*k;
  if(mode==1){
   float down=Mathf.SmoothStep(0f,1f,Mathf.Min(1f,Mathf.Min(t,1f-t)*2.33f));
   part.localPosition=home-Vector3.up*.681f*down;
   int which=t<.5f?choice:choice%3+1;
   for(int i=0;i<4;i++)cloth[i].SetActive(i==which);
   if(t>=1f)choice=which;
  }
  if(mode==2){
   part.localRotation=rest*Quaternion.Euler(0f,0f,144f*k);
   boat.localRotation=keel*Quaternion.Euler(0f,-127f*k,8f*Mathf.Sin(6.283f*u));
  }
  if(mode==3)part.localScale=new Vector3(1f,1f-.81f*k,1f);
  if(mode==4)part.localRotation=rest*Quaternion.Euler(0f,0f,34f*Mathf.Sin(t*16f)*(1f-t));
  if(t<1f)SendCustomEventDelayedFrames(nameof(Tick),1);
  else busy=false;
 }
}
