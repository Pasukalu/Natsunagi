using UnityEngine;
using UdonSharp;
using VRC.SDKBase;
using VRC.SDK3.Components;

// The guide and progress belong to one visitor, even when a friend is
// looking at the same desk. No hand transforms or page state go over the wire.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiWalkbook : UdonSharpBehaviour
{
    public Material paper;
    public NagiHanko[] presses;
    public VRCPickup pickup;
    public AudioSource turn;
    public Rigidbody body;
    public Vector3 home;
    public Quaternion facing;
    private bool[] visited=new bool[4];
    private Vector4 marks;
    private int page;
    private int destination;
    private int pending=-1;
    private bool moving;
    private float progress;
    private float readAfter;

    public override void OnPickup(){
        // Keep a long desktop grab at the stamp desk from printing a seal.
        readAfter=Time.time+((Networking.LocalPlayer!=null&&!Networking.LocalPlayer.IsUserInVR()) ? .68f : 0f);
    }

    void Start(){
        paper.SetVector("_Collected",Vector4.zero);
        paper.SetFloat("_Page",0);
        paper.SetFloat("_Leaf",0);
        paper.SetFloat("_ToPage",0);
    }
    public override void OnDrop(){
        SendCustomEventDelayedFrames(nameof(ReturnGuide),2);
    }
    public void ReturnGuide(){
        if(pickup.IsHeld)return;
        body.position=home;
        body.rotation=facing;
        transform.SetPositionAndRotation(home,facing);
    }
    public override void OnPickupUseDown(){
        if(!pickup.IsHeld||Time.time<readAfter)return;
        Vector3 here=Networking.LocalPlayer.GetPosition();
        for(int i=0;i<4;i++){
            if(visited[i])continue;
            Vector3 d=here-presses[i].transform.position;
            if(Mathf.Abs(d.y)<2.1f && d.x*d.x+d.z*d.z<3.24f){
                presses[i].Press();
                return;
            }
        }
        int next=moving?destination:page;
        Open((next+1)%4);
    }
    public void Imprint(int i){
        visited[i]=true;
        if(i==0)marks.x=1;
        if(i==1)marks.y=1;
        if(i==2)marks.z=1;
        if(i==3)marks.w=1;
        paper.SetVector("_Collected",marks);
        Open(i);
    }
    public void Open(int i){
        if(moving){pending=i;return;}
        if(i==page)return;
        destination=i;
        paper.SetFloat("_ToPage",i);
        if(turn!=null)turn.Play();
        progress=0;
        moving=true;
        Flip();
    }
    public void Flip(){
        progress=Mathf.Min(1f,progress+Mathf.Clamp(Time.deltaTime,.002f,.075f)*1.97f);
        if(progress<1f){
            paper.SetFloat("_Leaf",progress*progress*(3f-2f*progress));
            SendCustomEventDelayedFrames(nameof(Flip),1);
            return;
        }
        page=destination;
        paper.SetFloat("_Page",page);
        paper.SetFloat("_Leaf",0);
        moving=false;
        if(pending>=0){
            int next=pending;
            pending=-1;
            Open(next);
        }
    }
}
