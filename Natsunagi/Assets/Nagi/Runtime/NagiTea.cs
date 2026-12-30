using UdonSharp;
using UnityEngine;

// No per-frame network traffic. Each viewer observes the same synced pickup
// and integrates the wave locally, including motion of a remote player's hand.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiTea : UdonSharpBehaviour
{
    public Material surface;
    private Vector3 previous, velocity, oldUp, slope, speed;
    private Quaternion oldRotation;
    private float energy;
    private bool sleeping;

    void Start()
    {
        previous=transform.position;
        oldUp=transform.up;
        oldRotation=transform.rotation;
        surface.SetVector("_Motion",Vector4.zero);
    }

    void LateUpdate()
    {
        Vector3 position=transform.position;
        Quaternion rotation=transform.rotation;
        Vector3 move=position-previous;
        // Compare with the last integrated pose so even very slow movement
        // wakes the surface. A cup left tilted can rest just like an upright one.
        if(sleeping && move.sqrMagnitude<2e-10f &&
            rotation.x==oldRotation.x && rotation.y==oldRotation.y &&
            rotation.z==oldRotation.z && rotation.w==oldRotation.w)return;
        previous=position;
        Quaternion relative=Quaternion.Inverse(rotation)*oldRotation;
        oldRotation=rotation;
        Vector3 up=transform.up;
        Vector3 turn=up-oldUp;
        oldUp=up;
        float dt=Mathf.Clamp(Time.deltaTime,.002f,.069f);
        bool snap=move.sqrMagnitude>.3025f || Time.deltaTime>.175f;
        if(snap)
        {
            // Respawn / discontinuity. Never turn a teleport into an impact.
            speed=Vector3.zero;
            velocity=Vector3.zero;
            move=Vector3.zero;
            turn=Vector3.zero;
            energy=0f;
            sleeping=false;
        }
        bool still=move.sqrMagnitude<.0000000002f && turn.sqrMagnitude<.00000001f;
        // Transport both oscillator vectors through the twist about local Y.
        // The slope must not rotate with the painted pattern on the cup.
        float scale=relative.y*relative.y+relative.w*relative.w;
        if(scale>1e-6f && Mathf.Abs(relative.y)>1e-7f){
            float c=1f-2f*relative.y*relative.y/scale;
            float s=2f*relative.y*relative.w/scale;
            slope=new Vector3(c*slope.x+s*slope.z,0f,c*slope.z-s*slope.x);
            speed=new Vector3(c*speed.x+s*speed.z,0f,c*speed.z-s*speed.x);
        }
        Vector3 next=Vector3.Lerp(velocity,move/dt,1f-Mathf.Exp(-23f*dt));
        Vector3 accel=transform.InverseTransformDirection((next-velocity)/dt);
        Vector3 angular=transform.InverseTransformDirection(turn/dt);
        velocity=next;
        // In the cup's frame a free surface is perpendicular to world up.
        Vector3 vertical=transform.InverseTransformDirection(Vector3.up);
        Vector3 target=-new Vector3(vertical.x,0f,vertical.z)/Mathf.Max(.3f,vertical.y);
        Vector3 drive=Vector3.ClampMagnitude(new Vector3(-accel.x,0,-accel.z)*.053f
                            -new Vector3(angular.x,0,angular.z)*.052f,.48f);
        float cap=.461f; // Keeps 2.7 mm spare for the meniscus and wave crests.
        target=Vector3.ClampMagnitude(target+drive,cap);
        if(snap)slope=target;
        // Substepped damped oscillator. Stable even on a dropped frame.
        float h=dt*.25f;
        for(int i=0;i<4;i++)
        {
            speed+=((target-slope)*244f-speed*6.75f)*h;
            slope+=speed*h;
            if(slope.sqrMagnitude>cap*cap)
            {
                slope=Vector3.ClampMagnitude(slope,cap);
                speed-=slope* (Mathf.Max(0f,Vector3.Dot(speed,slope))/(cap*cap));
            }
        }
        float kick=drive.magnitude*1.1f+speed.magnitude*.083f+Mathf.Abs(accel.y)*.016f;
        energy=Mathf.Max(energy*Mathf.Exp(-3.13f*dt),Mathf.Min(1f,kick));
        sleeping=still && energy<.002f && speed.sqrMagnitude<.00001f &&
            (target-slope).sqrMagnitude<1e-7f && drive.sqrMagnitude<1e-9f;
        if(sleeping){slope=target;speed=Vector3.zero;energy=0;velocity=Vector3.zero;}
        // Lower the fill as the cup turns over. The meniscus stays inside
        // the wall even at maximum amplitude. No loose particle objects.
        float drained=Mathf.SmoothStep(0f,1f,Mathf.Clamp01((.75f-vertical.y)/.74f));
        float level=-.064f*drained;
        float retain=1f-drained;
        surface.SetVector("_Motion",new Vector4(slope.x*retain,slope.z*retain,level,energy*retain));
    }
}
