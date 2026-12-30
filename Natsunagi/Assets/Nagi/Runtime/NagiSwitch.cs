using UdonSharp;
using UnityEngine;
using VRC.SDKBase;
using VRC.SDK3.Components;

// All comfort preferences belong to the local player. No timers run when idle.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiSwitch : UdonSharpBehaviour
{
    public int mode;
    public NagiRemote remote;
    public GameObject target;
    public GameObject[] lamps;
    public Material[] paint;
    public Light keyLight;
    public NagiDrink[] objects;
    public AudioSource clickSound;
    public AudioSource song;
    private bool fadingMusic;
    private bool ducked;
    public void CinemaSound(bool value){
        if(mode!=6||ducked==value)return;
        ducked=value;
        if(!fadingMusic)FadeSong();
    }
    public bool state;
    private bool moving;
    public NagiSwitch timekeeper;
    [HideInInspector] public int selection=4;
    [HideInInspector] public int revision;
    private float night, sunset;

    public override void Interact()
    {
        Press();
    }

    public void Press()
    {
        if (clickSound != null) clickSound.Play();
        if(mode==2){remote.Mirror();return;}
        if (mode == 3)
        {
            for (int i = 0; i < objects.Length; i++)
            {
                if(objects[i]!=null)objects[i].PutBack();
            }
            return;
        }
        if(mode==0 || mode==4 || mode==5)
        {
            timekeeper.SetTime(mode);
            return;
        }
        state=!state;
        for(int i=0; i<lamps.Length; i++) lamps[i].SetActive(state);
        if(mode==6&&!fadingMusic)FadeSong();
        if(target!=null)target.SetActive(state);
    }

    public void FadeSong(){
        if(song==null)return;
        float goal=state?(ducked?.038f:.315f):0f;
        if(state&&!song.isPlaying)song.UnPause();
        song.volume=Mathf.MoveTowards(song.volume,goal,Mathf.Min(.09f,Time.deltaTime)*.67f);
        fadingMusic=Mathf.Abs(song.volume-goal)>.0001f;
        if(fadingMusic)SendCustomEventDelayedFrames(nameof(FadeSong),1);
        else if(!state)song.Pause();
    }

    public void SetTime(int selected)
    {
        selection=selected;
        revision++;
        lamps[0].SetActive(selection==0);
        lamps[1].SetActive(selection==4);
        lamps[2].SetActive(selection==5);
        if(!moving) FadeSky();
    }

    public void FadeSky()
    {
        float n=selection==0?1f:0f;
        float s=selection==5?1f:0f;
        float delta=Mathf.Clamp(Time.deltaTime,.002f,.09f)*.772f;
        night=Mathf.MoveTowards(night,n,delta);
        sunset=Mathf.MoveTowards(sunset,s,delta);
        float t=night*night*(3f-2f*night);
        float d=sunset*sunset*(3f-2f*sunset);
        for(int i=0; i<paint.Length; i++)
        {
            paint[i].SetFloat("_Twilight",t);
            paint[i].SetFloat("_Sunset",d);
        }
        if(keyLight!=null)
        {
            keyLight.color=new Color(1f-.44f*t,.963f-.16f*d-.28f*t,.906f-.235f*d+.094f*t);
            keyLight.intensity=1.02f-.1f*d-.76f*t;
        }
        moving=night!=n || sunset!=s;
        if(moving)SendCustomEventDelayedFrames(nameof(FadeSky),1);
    }
}
