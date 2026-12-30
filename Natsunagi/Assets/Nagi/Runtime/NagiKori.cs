using UdonSharp;
using UnityEngine;
using VRC.SDKBase;
using VRC.SDK3.Components;

// Sync the selection and the start time, not the high frequency part transforms.
[UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
public class NagiKori : UdonSharpBehaviour
{
    public Transform wheel,snow,flakes,spindle,block;
    public Transform[] streams;
    private Vector3 chute;
    private Vector3 raised;
    private Quaternion restWheel,restSpindle;
    private float localStart;
    public NagiDrink serving;
    public GameObject[] sauces;
    public VRCPickup bowl;
    public AudioSource grinding;
    [UdonSynced] public int recipe;
    [UdonSynced] private int started;
    private int observed;
    private bool busy, ready;
    [UdonSynced] private int beforeBatch;
    private bool CanFill(){
        Vector3 delta=bowl.transform.position-serving.rack;
        return !bowl.IsHeld && serving.portions<4 && !serving.making &&
            Mathf.Abs(delta.y)<=.15f && delta.x*delta.x+delta.z*delta.z<=.18f*.18f;
    }
    private const float Duration=2.43f;

    private void Start(){
        raised=spindle.localPosition;
        chute=flakes.localPosition;
        restWheel=wheel.localRotation;
        restSpindle=spindle.localRotation;
        ready=true;
        if(started!=0)Begin();
        else Show();
    }
    private void Show(){
        for(int i=0;i<3;i++){
            sauces[i].transform.localScale=Vector3.one;
            sauces[i].SetActive(i==recipe%3);
        }
    }
    public override void Interact(){
        if(!ready||busy||!CanFill())return;
        if(!Networking.IsOwner(bowl.gameObject))Networking.SetOwner(Networking.LocalPlayer,bowl.gameObject);
        if(!Networking.IsOwner(bowl.gameObject)||!CanFill())return;
        if(!Networking.IsOwner(gameObject))Networking.SetOwner(Networking.LocalPlayer,gameObject);
        if(!Networking.IsOwner(gameObject)||!CanFill())return;
        beforeBatch=Mathf.Max(0,serving.portions);
        if(beforeBatch==0)recipe=(recipe+1)%3;
        started=Networking.GetServerTimeInMilliseconds();
        RequestSerialization();
        Begin();
    }
    public override void OnDeserialization(){
        if(ready && started!=observed)Begin();
    }
    private void Begin(){
        observed=started;
        float age=(Networking.GetServerTimeInMilliseconds()-started)*.001f;
        if(bowl.IsHeld||age>=Duration){
            if(busy)Finish();
            else Show();
            return;
        }
        // Match a late observer once. Continue on the local clock even if
        // the network time is corrected during the mechanical stroke.
        localStart=Time.time-Mathf.Clamp(age,0f,Duration);
        if(busy)return;
        busy=true;
        serving.StartShaving();
        grinding.Play();
        for(int i=0;i<3;i++)sauces[i].SetActive(false);
        Tick();
    }
    public void Tick(){
        if(!busy)return;
        float t=Mathf.Clamp01((Time.time-localStart)/Duration);
        if(!serving.making||bowl.IsHeld)t=1f;
        float a=Mathf.SmoothStep(0f,1f,Mathf.Clamp01(t*1.19f));
        wheel.localRotation=restWheel*Quaternion.Euler(-1440f*a,0f,0f);
        float stroke=Mathf.SmoothStep(0f,1f,Mathf.Clamp01(t/.79f))*
                     (1f-Mathf.SmoothStep(0f,1f,Mathf.Clamp01((t-.80f)/.20f)));
        spindle.localPosition=raised-Vector3.up*(.048f*stroke);
        spindle.localRotation=restSpindle*Quaternion.Euler(0f,720f*a,0f);
        block.localScale=new Vector3(1f,1f-stroke*(.048f/.113f),1f);
        float amount=Mathf.SmoothStep(beforeBatch*.25f,1f,Mathf.Clamp01((t-.06f)/.74f));
        snow.localScale=new Vector3(.94f+.06f*amount,.025f+.975f*amount,.94f+.06f*amount);
        bool falling=t>.052f&&t<.793f;
        for(int i=0;i<streams.Length;i++){
            Transform bit=streams[i];
            if(bit.gameObject.activeSelf!=falling)bit.gameObject.SetActive(falling);
            if(falling){
                float phase=Mathf.Repeat(t*10.62f+i/3f,1f);
                // Bend the stream toward the actual rim without moving the dish.
                Vector3 source=bit.parent.TransformPoint(chute);
                Vector3 target=snow.position+bowl.transform.up*(.083f*amount);
                bit.position=Vector3.Lerp(source,target,phase*phase);
                bit.localRotation=Quaternion.Euler(0f,t*962f+117f*i,0f);
            }
        }
        if(t>=.805f){
            float syrup=Mathf.SmoothStep(0f,1f,Mathf.Clamp01((t-.805f)/.187f));
            GameObject topping=sauces[recipe%3];topping.SetActive(true);
            topping.transform.localScale=new Vector3(.025f+.975f*syrup,1f,.025f+.975f*syrup);
        }
        if(t<1f){SendCustomEventDelayedFrames(nameof(Tick),1);return;}
        Finish();
    }
    private void Finish(){
        Show();
        snow.localScale=Vector3.one;
        foreach(Transform bit in streams){
            bit.gameObject.SetActive(false);
            bit.localPosition=chute;
            bit.localRotation=Quaternion.identity;
        }
        grinding.Stop();
        spindle.localPosition=raised;spindle.localRotation=restSpindle;
        block.localScale=Vector3.one;
        wheel.localRotation=restWheel;
        if(serving.making)serving.EndShaving();
        busy=false;
    }
}
