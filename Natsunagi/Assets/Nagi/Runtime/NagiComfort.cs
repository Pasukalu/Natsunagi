using UdonSharp;
using UnityEngine;

// Both pulls at one window dispatch to the same owner of its local animation.
// Neither the sleeping area nor the fish feeding clock write to network state.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiComfort : UdonSharpBehaviour
{
    public int mode;
    public NagiComfort partner;
    public Material[] surfaces;
    public AudioSource sound;
    private bool running;
    private float progress;
    private float target;
    private float started;
    private int setting;
    private float last=-2f;

    void Start(){
        if(partner!=null)return;
        progress=mode==2?1f:mode==3?-1f:0f;
        target=progress;
        Show(progress);
    }
    public override void Interact(){
        if(partner!=null)partner.Tap();
        else Tap();
    }
    public void Tap(){
        if(Time.time-last<.18f || (mode==3&&running))return;
        last=Time.time;
        if(mode==3)started=Time.time;
        else if(mode==2){
            setting=(setting+1)%3;
            target=setting==1?.29f:setting==2?0f:1f;
        }else target=target>.5f?0f:1f;
        if(sound!=null && sound.gameObject.activeInHierarchy)sound.Play();
        if(!running){running=true;Animate();}
    }
    private void Show(float value){
        for(int i=0;i<surfaces.Length;i++){
            if(mode==3)surfaces[i].SetFloat("_Feast",value);
            else if(mode==2)surfaces[i].SetFloat("_BedLight",value);
            else surfaces[i].SetFloat("_Draw",value);
        }
    }
    public void Animate(){
        if(!running)return;
        if(mode==3){
            float elapsed=Time.time-started;
            running=elapsed<13.1f;
            Show(running?elapsed:-1f);
        }else{
            progress=Mathf.MoveTowards(progress,target,Mathf.Min(Time.deltaTime,.09f)*(mode==2?2.29f:.784f));
            Show(mode==2?progress:Mathf.SmoothStep(0f,1f,progress));
            running=progress!=target;
        }
        if(running)SendCustomEventDelayedFrames(nameof(Animate),1);
    }
}
