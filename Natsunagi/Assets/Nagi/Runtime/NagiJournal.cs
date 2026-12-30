using UdonSharp;
using UnityEngine;

[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiJournal : UdonSharpBehaviour
{
    public Material paper;
    public NagiJournal book;
    public AudioSource rustle;
    public int direction;
    private int current;
    private int active;
    private int queued;
    private float phase;

    public override void Interact()
    {
        if(book!=null)book.Turn(direction);
        else Turn(direction);
    }

    public void Turn(int step)
    {
        if(active!=0){queued=step;return;}
        active=step;
        phase=0;
        if(rustle!=null)rustle.Play();
        Curl();
    }

    public void Curl()
    {
        phase=Mathf.Min(1f,phase+Mathf.Clamp(Time.deltaTime,.002f,.075f)*1.54f);
        if(phase<1f)
        {
            paper.SetFloat("_Turn",active*phase*phase*(3f-2f*phase));
            SendCustomEventDelayedFrames(nameof(Curl),1);
            return;
        }
        current=(current+active+4)%4;
        paper.SetFloat("_Spread",current);
        paper.SetFloat("_Turn",0);
        active=0;
        if(queued!=0)
        {
            int step=queued;
            queued=0;
            Turn(step);
        }
    }
}
