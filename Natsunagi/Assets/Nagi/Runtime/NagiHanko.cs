using UdonSharp;
using UnityEngine;
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiHanko : UdonSharpBehaviour
{
    public NagiWalkbook guide;
    public Transform handle;
    public GameObject receipt;
    public int index;
    public AudioSource impact;
    private float time;
    private bool busy;
    private bool hit;
    private Vector3 initial;
    public override void Interact(){Press();}
    public void Press(){
        if(busy)return;
        busy=true;hit=false;
        initial=handle.localPosition;time=0;
        Spring();
    }
    public void Spring(){
        time+=Mathf.Clamp(Time.deltaTime,.002f,.05f);
        float depth=1f;
        if(time<.129f)depth=Mathf.SmoothStep(0f,1f,time/.129f);
        else if(time>.21f)depth=1f-Mathf.SmoothStep(0f,1f,(time-.21f)/.257f);
        handle.localPosition=initial-Vector3.up*.024f*depth;
        if(!hit && time>=.126f){
            hit=true;
            if(impact!=null)impact.Play();
            receipt.SetActive(true);
            guide.Imprint(index);
        }
        if(time<.48f)SendCustomEventDelayedFrames(nameof(Spring),1);
        else {handle.localPosition=initial;busy=false;}
    }
}
