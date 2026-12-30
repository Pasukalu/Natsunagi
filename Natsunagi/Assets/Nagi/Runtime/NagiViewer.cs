using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

// A live, local optical finder in the world. Never move a visitor's head or
// override their field of view. A single off-screen view runs only while in use.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiViewer : UdonSharpBehaviour
{
    public Camera lens;
    public GameObject screen;
    public Transform head;
    public AudioSource click;
    public int channel;
    private float lastChange;
    private bool checking, tracking;
    private Quaternion home;
    void Start(){
        home=head.rotation;
        Close();
    }
    public override void Interact(){
        click.Play();
        channel++;
        if(channel>3){Close();return;}
        lastChange=Time.time;
        if(channel==1){
            SetView(new Vector3(-31f,9.37f,75f),19.4f);
        }else if(!tracking)Follow();
        screen.SetActive(true);
        lens.enabled=true;
        if(!checking)CheckRange();
    }
    private void SetView(Vector3 aim,float fov){
        Quaternion sight=Quaternion.LookRotation(aim-lens.transform.position);
        lens.transform.rotation=sight;
        head.rotation=sight;
        lens.fieldOfView=fov;
    }
    public void Follow(){
        tracking=channel==2||channel==3;
        if(!tracking)return;
        // Same two elliptical courses and angular velocities as bay.py.
        float phase=channel==2?Time.time*.117f-1.34f:Time.time*.103f+1.33f;
        Vector3 p=channel==2 ? new Vector3(-3f+18f*Mathf.Cos(phase),2.36f,51f+13.6f*Mathf.Sin(phase)) :
            new Vector3(46f+14f*Mathf.Cos(phase),2.08f,22f+15f*Mathf.Sin(phase));
        SetView(p,2f*Mathf.Atan(6.36f/Vector3.Distance(p,lens.transform.position))*Mathf.Rad2Deg);
        SendCustomEventDelayedFrames(nameof(Follow),1);
    }
    public void CheckRange(){
        checking=false;
        if(channel==0)return;
        if(Time.time-lastChange>45f||Networking.LocalPlayer==null||
           (Networking.LocalPlayer.GetPosition()-transform.position).sqrMagnitude>12.25f){
            Close();return;
        }
        checking=true;
        SendCustomEventDelayedSeconds(nameof(CheckRange),.6f);
    }
    public void Close(){
        lens.enabled=false;
        screen.SetActive(false);
        head.rotation=home;
        channel=0;
    }
}
