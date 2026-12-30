using UdonSharp;
using UnityEngine;

[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiWiper : UdonSharpBehaviour
{
    public Transform leftArm, rightArm, leftBlade, rightBlade;
    public AudioSource motor;
    private bool moving;
    private float start;
    public override void Interact(){
        if(moving)return;
        moving=true;
        start=Time.time;
        motor.Play();
        Sweep();
    }
    public void Sweep(){
        float t=Mathf.Clamp01((Time.time-start)/2.6f);
        float a=25.5f*(1f-Mathf.Cos(t*12.566371f));
        Quaternion q=Quaternion.Euler(0,0,a);
        leftArm.localRotation=q;
        rightArm.localRotation=q;
        leftBlade.localRotation=Quaternion.Inverse(q);
        rightBlade.localRotation=Quaternion.Inverse(q);
        moving=t<1f;
        if(moving)SendCustomEventDelayedFrames(nameof(Sweep),1);
    }
}
