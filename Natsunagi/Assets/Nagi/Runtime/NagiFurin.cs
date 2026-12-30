using UdonSharp;
using UnityEngine;

// One local impulse affects only nearby slips. At rest the vertex shader
// supplies the breeze and this behaviour has no pending Update calls.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiFurin : UdonSharpBehaviour
{
    public Material slips;
    public AudioSource strike;
    private bool active;
    private float elapsed;

    public override void Interact()
    {
        if(active && elapsed<.32f)return;
        if(strike!=null && strike.gameObject.activeInHierarchy)strike.Play();
        elapsed=0f;
        if(!active)Swing();
    }
    public void Swing()
    {
        active=true;
        elapsed+=Time.deltaTime;
        if(elapsed>=3.15f)
        {
            slips.SetVector("_Gust",Vector4.zero);
            active=false;
            return;
        }
        Vector3 p=transform.position;
        float swing=Mathf.Exp(-elapsed*1.74f)*Mathf.Sin(elapsed*12.55f);
        slips.SetVector("_Gust",new Vector4(p.x,p.y,p.z,swing));
        SendCustomEventDelayedFrames(nameof(Swing),1);
    }
}
