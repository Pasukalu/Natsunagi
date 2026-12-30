using UnityEngine;
using UdonSharp;
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiMugi : UdonSharpBehaviour
{
    public Material coat;
    public AudioSource purr;
    private bool active;
    private float time;
    public override void Interact(){
        if(active && time<.96f)return;
        time=0;
        if(purr!=null && purr.gameObject.activeInHierarchy){
            purr.pitch=Random.Range(.964f,1.036f);
            purr.Play();
        }
        if(!active)Stretch();
    }
    public void Stretch(){
        active=true;
        time+=Mathf.Clamp(Time.deltaTime,.002f,.065f);
        if(time>=3.9f){
            active=false;
            coat.SetVector("_Stroke",Vector4.zero);
            return;
        }
        float pulse=Mathf.SmoothStep(0f,1f,time/.32f)*(1f-Mathf.SmoothStep(0f,1f,(time-1.16f)/2.74f));
        float tail=pulse*(.75f+.24f*Mathf.Sin(time*6.32f));
        float ears=pulse*Mathf.Sin(12.2f*time)*Mathf.Exp(-.81f*time);
        coat.SetVector("_Stroke",new Vector4(tail,ears,0,0));
        SendCustomEventDelayedFrames(nameof(Stretch),1);
    }
}
