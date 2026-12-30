using UdonSharp;
using UnityEngine;

// No network state. In particular the show may never switch a resting
// player's sky or turn on somebody else's sound.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiHanabi : UdonSharpBehaviour
{
    public NagiSwitch timekeeper;
    public GameObject sparks, jewel;
    public Material sky, sea;
    public AudioSource report;
    public Vector4[] bursts, colours;
    public float duration;
    private bool playing, pending;
    private float started;
    private int next, original, change;

    public override void Interact()
    {
        if(playing){FinishShow(true);return;}
        original=timekeeper.selection;
        timekeeper.SetTime(0);
        change=timekeeper.revision;
        playing=true;
        next=0;
        started=Time.time;
        for(int i=0;i<4;i++)SetShell(i,new Vector4(0f,0f,0f,-10f),Vector4.zero);
        SetClock(0f);
        sparks.SetActive(true);
        jewel.SetActive(true);
        if(report!=null && report.gameObject.activeInHierarchy)report.Play();
        if(!pending)Advance();
    }
    private void SetShell(int slot,Vector4 position,Vector4 hue)
    {
        string origin="_Shell"+slot.ToString();
        string chroma="_Hue"+slot.ToString();
        sky.SetVector(origin,position);
        sea.SetVector(origin,position);
        sky.SetVector(chroma,hue);
        sea.SetVector(chroma,hue);
    }
    private void SetClock(float t)
    {
        sky.SetFloat("_Hanabi",t);
        sea.SetFloat("_Hanabi",t);
    }
    private void FinishShow(bool restore)
    {
        playing=false;
        sparks.SetActive(false);
        jewel.SetActive(false);
        SetClock(-1f);
        if(report!=null&&report.isPlaying)report.Stop();
        if(restore&&change==timekeeper.revision)timekeeper.SetTime(original);
    }
    public void Advance()
    {
        pending=false;
        if(!playing)return;
        float now=Time.time-started;
        if(change!=timekeeper.revision){FinishShow(false);return;}
        if(now>=duration){FinishShow(true);return;}
        while(next<bursts.Length && now>=bursts[next].w-1.35f){
            SetShell(next%4,bursts[next],colours[next]);
            next++;
        }
        SetClock(now);
        pending=true;
        SendCustomEventDelayedFrames(nameof(Advance),1);
    }
}
