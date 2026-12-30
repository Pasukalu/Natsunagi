using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

// Only local, grounded movement in the two walkable pools produces a step.
// Do not generate a sound on a stationary entry, teleport or seat change.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiShore : UdonSharpBehaviour
{
    public Material sea;
    public Transform[] floatEntries;
    private float fittedEyes=-1f;
    // Only the child anchors move. Never shift a trigger, the surface, the
    // safety boundary or the dry exit point. No camera or head tracking data.
    private void FitFloats(float h){
        if(h<.15f || Mathf.Abs(h-fittedEyes)<.01f)return;
        fittedEyes=h;
        float leg=Mathf.Clamp(h*.266f,.115f,.585f);
        Vector3 anchor=new Vector3(0,-leg,.342f);
        for(int i=0;i<floatEntries.Length;i++)floatEntries[i].localPosition=anchor;
    }
    public GameObject seaPortrait, rainPortrait, koiPortrait;
    private int soleA,soleB,visitorId;
    private float stillFor,curiosity,influence;
    private Vector3 focus;
    [HideInInspector] public int fishResponse;
    private VRCPlayerApi walker;
    private float footRadius=.17f;

    // This position is local to each client, irrespective of avatar visibility
    // settings. When the rig is non-humanoid, use a grounded pair of contacts.
    public override void PostLateUpdate(){
        if(!Utilities.IsValid(walker))return;
        Vector3 root=walker.GetPosition();
        Vector3 aFoot=walker.GetBonePosition(HumanBodyBones.LeftFoot);
        Vector3 bFoot=walker.GetBonePosition(HumanBodyBones.RightFoot);
        if((aFoot-bFoot).sqrMagnitude<.00001f || (aFoot-root).sqrMagnitude>4f || (bFoot-root).sqrMagnitude>4f){
            Vector3 side=walker.GetRotation()*Vector3.right*(footRadius*.57f);
            aFoot=root-side;
            bFoot=root+side;
        }
        float radius=walker.IsPlayerGrounded()?footRadius:0f;
        float h=footRadius*.58f;
        VRCShader.SetGlobalVector(soleA,new Vector4(aFoot.x,Mathf.Max(root.y,aFoot.y-h),aFoot.z,radius));
        VRCShader.SetGlobalVector(soleB,new Vector4(bFoot.x,Mathf.Max(root.y,bFoot.y-h),bFoot.z,radius));
    }

    private void WaterViews(Vector3 p){
        // Keep the extra cameras to player layers only, and turn off each
        // water level away from its receiving surface.
        bool tide=p.z>3.5f || p.z< -17.75f || p.x>5.65f || p.x< -14.3f || (p.x< -7.25f && p.z>-11.45f);
        bool wetStreet=p.y> -.35f && p.z> -24.65f && p.z<9f && p.x> -18.5f && p.x<10f;
        bool pond=(p-new Vector3(-14.293f,.2f,-16.417f)).sqrMagnitude<44f;
        bool indoors=p.x> -7.3f && p.x<.28f && p.z> -5.36f && p.z<3.87f;
        if(indoors){tide=false;wetStreet=false;}
        if(pond && tide && wetStreet){if(p.z< -18.1f)pond=false;else tide=false;}
        if(seaPortrait.activeSelf!=tide)seaPortrait.SetActive(tide);
        if(rainPortrait.activeSelf!=wetStreet)rainPortrait.SetActive(wetStreet);
        if(koiPortrait.activeSelf!=pond)koiPortrait.SetActive(pond);
    }
    public AudioSource splash;
    public AudioClip[] footfalls;
    [HideInInspector] public int steps;
    [HideInInspector] public int lastTake=-1;
    private Vector4 a,b;
    private bool wet,left;
    private Vector3 previous;
    private float next,lastTime,stride;

    void Start(){
        visitorId=VRCShader.PropertyToID("_UdonNagiVisitor");
        VRCShader.SetGlobalVector(visitorId,Vector4.zero);
        soleA=VRCShader.PropertyToID("_UdonNagiSoleA");
        soleB=VRCShader.PropertyToID("_UdonNagiSoleB");
        a=new Vector4(0,0,3,0);b=a;
        lastTime=Time.time;
        Listen();
    }
    public void Listen(){
        VRCPlayerApi local=Networking.LocalPlayer;
        float dt=Time.time-lastTime;
        lastTime=Time.time;
        if(local!=null){
            walker=local;
            Vector3 pos=local.GetPosition();
            WaterViews(pos);
            float eyes=local.GetAvatarEyeHeightAsMeters();
            FitFloats(eyes);
            footRadius=Mathf.Clamp(eyes*.111f,.077f,.35f);
            bool here=pos.y< -1.152f && pos.y> -2.36f &&
                ((pos.z>14.41f&&pos.z<24.99f&&pos.x>9.48f&&pos.x<17.68f)||
                 (pos.z< -24.98f&&pos.z> -33.67f&&pos.x> -1.97f&&pos.x<6.85f));
            Vector3 move=pos-previous;
            move.y=0;
            float length=move.magnitude;
            float speed=length/Mathf.Max(.004f,dt);
            // Approach scatters fish. After a quiet pause they circle the visitor.
            // Keep the previous centre while fading out after leaving the water.
            if(here||influence>0f){
                float elapsed=Mathf.Clamp(dt,0,.2f);
                if(here){
                    if(!wet||length>1.5f){focus=pos;influence=0f;curiosity=0f;}
                    else focus=Vector3.Lerp(focus,pos,1f-Mathf.Exp(-13f*elapsed));
                }
                stillFor=(here&&wet&&speed<.115f)?stillFor+elapsed:0f;
                curiosity=Mathf.MoveTowards(curiosity,stillFor>1.1f?1f:0f,elapsed*(stillFor>1.1f?.57f:2.4f));
                influence=Mathf.MoveTowards(influence,here?1f:0f,elapsed*2.25f);
                VRCShader.SetGlobalVector(visitorId,new Vector4(focus.x,focus.z,curiosity,influence));
                fishResponse=!here?0:curiosity>.84f?2:1;
            }
            if(here && wet && speed>.12f && speed<7.6f && length<.98f && local.IsPlayerGrounded()){
                float pace=Mathf.InverseLerp(.42f,3.7f,speed);
                stride+=length;
                float span=.421f+.354f*pace;
                if(stride>=span && Time.time>=next){
                    stride=0;
                    next=Time.time+Mathf.Lerp(.411f,.268f,pace);
                    left=!left;
                    Vector3 p=pos+local.GetRotation()*Vector3.right*(left?.103f:-.103f);
                    Vector4 circle=new Vector4(p.x,p.z,0,.599f+.351f*pace);
                    if(left)a=circle;else b=circle;
                    int take=Random.Range(0,3)+(left?0:3);
                    lastTake=take;
                    steps++;
                    if(splash.gameObject.activeInHierarchy){
                        splash.pitch=Random.Range(.935f,1.022f)+.045f*pace;
                        splash.PlayOneShot(footfalls[take],.58f+.39f*pace);
                    }
                }
            }else if(!here || !wet || length>.85f || speed<.04f)stride=0;
            previous=pos;
            wet=here;
        }
        if(a.z<1.5f||b.z<1.5f||influence>0f){
            a.z+=Mathf.Min(dt,.11f);b.z+=Mathf.Min(dt,.11f);
            sea.SetVector("_StepA",a);sea.SetVector("_StepB",b);
            SendCustomEventDelayedFrames(nameof(Listen),1);
        }else SendCustomEventDelayedSeconds(nameof(Listen),wet?.063f:.18f);
    }
}


