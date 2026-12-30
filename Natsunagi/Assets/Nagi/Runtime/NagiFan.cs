using UdonSharp;
using UnityEngine;

// Local controls. The blades and guard have different pivot points.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiFan : UdonSharpBehaviour
{
    public Transform motor, blades;
    public Transform[] keys;
    public AudioSource wind, click;
    public int setting;
    private float spin, angle, sway;
    private bool running;
    private Quaternion original;
    private Vector3[] up=new Vector3[4];

    void Start(){
        original=motor.localRotation;
        for(int j=0;j<4;j++)up[j]=keys[j].localPosition;
        Select(0);
    }
    public void Select(int speed){
        speed=Mathf.Clamp(speed,0,3);
        if(speed!=setting)click.Play();
        setting=speed;
        for(int j=0;j<4;j++)keys[j].localPosition=up[j]-Vector3.up*(j==speed?.007f:0f);
        if(!running&&setting>0){
            wind.Play();
            running=true;
            Turn();
        }
    }
    public void Turn(){
        float dt=Mathf.Clamp(Time.deltaTime,.001f,.066f);
        float desired=setting==0?0f:setting==1?465f:setting==2?821f:1216f;
        spin=Mathf.MoveTowards(spin,desired,(desired>spin?803f:484f)*dt);
        angle=(angle+spin*dt)%360f;
        sway+=dt*.74f*Mathf.Min(1f,spin/465f);
        blades.localRotation=Quaternion.Euler(0f,0f,angle);
        motor.localRotation=original*Quaternion.Euler(0f,33f*Mathf.Sin(sway),0f);
        // A continuous curve keeps low speed audible and coasts down to silence.
        float rate=spin/1216f;
        wind.volume=.77f*Mathf.Sqrt(rate);
        wind.pitch=.73f+spin*.000433f;
        running=spin>0f||setting!=0;
        if(running)SendCustomEventDelayedFrames(nameof(Turn),1);
        else wind.Stop();
    }
}
