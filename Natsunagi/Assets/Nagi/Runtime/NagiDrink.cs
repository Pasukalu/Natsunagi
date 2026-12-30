using UdonSharp;
using UnityEngine;
using VRC.SDKBase;
using VRC.SDK3.Components;

// ObjectSync owns the pose. Only whole servings cross the network. Each viewer
// eases from the previous level locally, including when joining part-way through.
[UdonBehaviourSyncMode(BehaviourSyncMode.Continuous)]
public class NagiDrink : UdonSharpBehaviour
{
    public VRCPickup pickup;
    public VRCObjectSync pose;
    public int kind; // 0 prop, 1 tea, 2 float, 3 vending can, 4 parfait, 5 shaved ice
    public float returnDelay;
    private float recallAt;
    public Vector3 rack;
    public Quaternion upright;
    public BoxCollider emptyDish;
    public bool making;
    private int verifyFrames;
    private bool verifying;
    [UdonSynced] public int portions=4; // -2 inside dispenser, -1 unopened, 0..4
    public Material tea;
    public GameObject steam;
    public Transform nectar, topping, shell, ring;
    public GameObject opening;
    public GameObject[] scaleMarks;
    public AudioSource feedback;
    public AudioClip sip, refill, pop, roll;
    public BoxCollider canHit;
    // The letter, pillows and uchiwa share ObjectSync, home and pickup protection.
    // Only the release and use gestures differ.
    public int gesture; // 1 cotton, 2 hand fan
    public Transform fabric;
    public Rigidbody body;
    public Material slips;
    [UdonSynced] private int pulse;
    private int seen;
    private float gestureTime;
    private bool moving;
    private Vector3 previous;
    private Vector3 velocity;
    private float stamp;
    private float released;
    private bool falling;
    private bool tracking;
    public Transform slot;
    public AudioClip postmark;
    private bool posting;
    private float sent;
    private Vector3 mailOrigin;
    private Quaternion mailRotation;
    private bool marked;
    private bool serving;
    private float startTime;
    private float lastUse=-10f;
    private float useAfter;
    private float level=1f;
    private float target=1f;
    private bool pouring;
    private Vector3 oldTop;
    private bool ready;

    void Start(){
        if(kind==2)oldTop=topping.localPosition;
        ready=true;
        Apply(true);
    }

    public override void OnPickup(){
        recallAt=0f;verifyFrames=0;
        // On desktop the grab and use buttons coincide. ClientSim sends a
        // synthetic Use after 0.5 s when the initial grab is still down.
        // Ignore that edge while lifting a drink. VR uses a separate trigger.
        useAfter=Time.time+((Networking.LocalPlayer!=null&&!Networking.LocalPlayer.IsUserInVR())?.68f:0f);
        if(kind!=0)UpdateText();
        if(gesture==1){
            falling=false;
            previous=transform.position;
            velocity=Vector3.zero;
            stamp=Time.time;
            if(!tracking){tracking=true;Track();}
        }
    }

    public override void OnDrop(){
        if(posting)return;
        if(returnDelay>0f){
            recallAt=Time.time+returnDelay;
            SendCustomEventDelayedFrames(nameof(ReturnShopItem),1);
            return;
        }
        if(gesture==1){
            released=Time.time;
            SendCustomEventDelayedFrames(nameof(ReleaseCotton),2);
            return;
        }
        if(gesture==2){
            SendCustomEventDelayedFrames(nameof(Hook),2);
            return;
        }
        // Keep the exact release pose, even after a fast hand movement.
        Pin();
        SendCustomEventDelayedFrames(nameof(Pin),2);
    }

    public void ReturnShopItem(){
        if(returnDelay<=0f||recallAt<=0f||making)return;
        // A second pickup cancels the old deadline. Recheck after the drop physics step.
        if(Time.time<recallAt || pickup.IsHeld){
            if(Time.time<recallAt+1f)SendCustomEventDelayedFrames(nameof(ReturnShopItem),1);
            return;
        }
        if(Networking.IsOwner(gameObject))PutBack();
    }
    public override void OnOwnershipTransferred(VRCPlayerApi player){
        if(returnDelay<=0f||!player.isLocal||pickup.IsHeld||making)return;
        if(Vector3.Distance(transform.position,rack)<.001f&&Quaternion.Angle(transform.rotation,upright)<.1f)return;
        recallAt=Time.time+returnDelay;
        SendCustomEventDelayedFrames(nameof(ReturnShopItem),1);
    }
    private void Dock(){
        Pin();
        pose.FlagDiscontinuity();
        transform.SetPositionAndRotation(rack,upright);
    }
    public void VerifyRack(){
        if(verifyFrames<=0||pickup.IsHeld||!Networking.IsOwner(gameObject)){verifying=false;return;}
        if(Vector3.Distance(transform.position,rack)>.0005f||Quaternion.Angle(transform.rotation,upright)>.1f)Dock();
        verifyFrames--;
        if(verifyFrames>0)SendCustomEventDelayedFrames(nameof(VerifyRack),1);
        else verifying=false;
    }
    public void Hook(){
        if(pickup.IsHeld || !Networking.IsOwner(gameObject))return;
        PutBack();
    }
    public void Track(){
        if(!pickup.IsHeld){tracking=false;return;}
        float dt=Time.time-stamp;
        if(dt>.001f){
            Vector3 sample=(transform.position-previous)/dt;
            velocity=Vector3.Lerp(velocity,Vector3.ClampMagnitude(sample,3.75f),Mathf.Clamp01(dt*19f));
            stamp=Time.time;previous=transform.position;
        }
        SendCustomEventDelayedFrames(nameof(Track),1);
    }
    public void ReleaseCotton(){
        if(pickup.IsHeld||!Networking.IsOwner(gameObject)||Time.time-released>1f||falling)return;
        pose.SetKinematic(false);
        pose.SetGravity(true);
        body.velocity=Vector3.ClampMagnitude(velocity,3.35f);
        body.angularVelocity=Vector3.zero;
        falling=true;
        SendCustomEventDelayedSeconds(nameof(Settle),.31f);
    }
    public void Settle(){
        if(!falling || pickup.IsHeld || !Networking.IsOwner(gameObject)){falling=false;return;}
        if(transform.position.y<-1.08f || Time.time-released>12f){PutBack();return;}
        if(body.velocity.sqrMagnitude<.00052f&&body.angularVelocity.sqrMagnitude<.003f){
            falling=false;Pin();
            if(feedback!=null)feedback.PlayOneShot(feedback.clip,.35f);
        }else SendCustomEventDelayedSeconds(nameof(Settle),.24f);
    }
    public void Pin(){
        if(pickup.IsHeld || !Networking.IsOwner(gameObject))return;
        pose.SetGravity(false);
        pose.SetKinematic(true);
    }

    private bool Claim(){
        if(pickup.IsHeld || posting)return false;
        if(!Networking.IsOwner(gameObject))Networking.SetOwner(Networking.LocalPlayer,gameObject);
        return Networking.IsOwner(gameObject) && !pickup.IsHeld;
    }

    // Only the explicit panel reset or a returnable prop uses Respawn.
    public void PutBack(){
        if(!Claim())return;
        released=-10f;falling=false;
        if(gesture!=0){
            if(moving&&gesture==2&&slips!=null)slips.SetVector("_Gust",Vector4.zero);
            moving=false;fabric.localScale=Vector3.one;fabric.localRotation=Quaternion.identity;
        }
        Pin();
        serving=false;
        pose.Respawn();
        if(returnDelay>0f){
            recallAt=0f;Dock();verifyFrames=6;
            if(!verifying){verifying=true;SendCustomEventDelayedFrames(nameof(VerifyRack),1);}
        }
        making=false;
        portions=kind==3?-2:kind==5?-3:4;
        Apply(true);
    }

    public void Dispense(){
        if(kind!=3||serving||!Claim())return;
        Pin();
        pose.Respawn();
        portions=-1;
        serving=true;
        startTime=Time.time;
        Apply(true);
        feedback.PlayOneShot(roll);
        Deliver();
    }

    public void Deliver(){
        if(!serving)return;
        float t=Mathf.Clamp01((Time.time-startTime)/.53f);
        if(!Networking.IsOwner(gameObject) || pickup.IsHeld || t>=1f || portions!=-1){
            serving=false;
            Apply(true);
            return;
        }
        // The can emerges inside the recessed chute, drops onto the lip and settles.
        float k=Mathf.SmoothStep(0f,1f,Mathf.Clamp01(t*1.6f));
        float b=Mathf.Clamp01((t-.55f)/.45f);
        shell.localPosition=new Vector3(0f,.126f*(1f-k*k)+.024f*Mathf.Sin(b*Mathf.PI)*(1f-b),.145f*(1f-k));
        shell.localRotation=Quaternion.Euler(19f*(1f-k),0f,7f*Mathf.Sin(t*10f)*(1f-t));
        SendCustomEventDelayedFrames(nameof(Deliver),1);
    }

    public override void OnPickupUseDown(){
        if(slot!=null){
            if(!pickup.IsHeld||!Networking.IsOwner(gameObject)||Time.time<useAfter||posting)return;
            if(Vector3.Distance(Networking.LocalPlayer.GetPosition(),slot.position)>2.54f ||
                Vector3.Dot(Networking.LocalPlayer.GetPosition()-slot.position,slot.forward)>0f)return;
            posting=true;marked=false;
            mailOrigin=transform.position;
            mailRotation=transform.rotation;
            pickup.Drop();
            Pin();
            sent=Time.time;
            feedback.Play();
            SendCustomEventDelayedFrames(nameof(DeliverLetter),2);
            return;
        }
        if(gesture!=0){
            if(!pickup.IsHeld||!Networking.IsOwner(gameObject)||Time.time<useAfter||Time.time-lastUse<.44f)return;
            lastUse=Time.time;pulse++;Perform();
            return;
        }
        if(kind==5 && (portions<=0||making))return;
        if(!pickup.IsHeld||kind==0||portions==-2||serving||Time.time<useAfter||Time.time-lastUse<.26f)return;
        if(!Networking.IsOwner(gameObject))return;
        lastUse=Time.time;
        if(portions==-1){
            portions=4;
            feedback.PlayOneShot(pop);
        }else if(portions==0){
            portions=4;
            feedback.PlayOneShot(refill);
        }else{
            portions--;
            feedback.PlayOneShot(sip);
        }
        Apply(false);
    }

    public void DeliverLetter(){
        if(!posting)return;
        if(!Networking.IsOwner(gameObject)||pickup.IsHeld){posting=false;return;}
        float age=Time.time-sent;
        if(age>=1.37f){
            posting=false;
            PutBack();
            return;
        }
        // One envelope clears the brass lip, slips entirely behind the hood,
        // then reappears on the counter ready for the next visitor.
        float k=Mathf.SmoothStep(0f,1f,Mathf.Clamp01(age/.64f));
        float travel=Mathf.SmoothStep(0f,1f,Mathf.Clamp01((age-.64f)/.52f));
        Vector3 face=slot.position-slot.forward*(.146f-.272f*travel);
        transform.position=Vector3.Lerp(mailOrigin,face,k)+Vector3.up*(.092f*Mathf.Sin(k*3.14159f));
        transform.rotation=Quaternion.Slerp(mailRotation,slot.rotation,k);
        if(!marked&&travel>.793f){marked=true;feedback.PlayOneShot(postmark,.77f);}
        SendCustomEventDelayedFrames(nameof(DeliverLetter),1);
    }
    public override void OnDeserialization(){
        if(gesture!=0&&seen!=pulse){
            seen=pulse;
            if(ready&&pickup.IsHeld)Perform();
        }
        if(ready)Apply(false);
    }

    private void Perform(){
        seen=pulse;gestureTime=Time.time;
        if(feedback!=null)feedback.Play();
        if(!moving){moving=true;GestureTick();}
    }
    public void GestureTick(){
        if(!moving)return;
        float t=Mathf.Clamp01((Time.time-gestureTime)/(gesture==1?.71f:.877f));
        if(!pickup.IsHeld)t=1f;
        float ease=Mathf.Sin(Mathf.PI*t);
        if(gesture==1){
            float k=ease*(.18f+.14f*Mathf.Sin(t*6.28f));
            fabric.localScale=new Vector3(1f+k*.135f,1f-k,1f+k*.25f);
        }else{
            fabric.localRotation=Quaternion.Euler(43f*Mathf.Sin(t*12.566f)*ease,0,0);
            if(slips!=null){
                Vector3 at=transform.position;
                slips.SetVector("_Gust",new Vector4(at.x,at.y,at.z,ease*.73f));
            }
        }
        moving=t<1f;
        if(moving)SendCustomEventDelayedFrames(nameof(GestureTick),1);
        else{fabric.localScale=Vector3.one;fabric.localRotation=Quaternion.identity;}
    }
    private void UpdateText(){
        if(kind==5){pickup.UseText=portions==0?"放到托盘旁再刨冰 · Place by tray":"吃一口 · Scoop  "+portions+"/4";return;}
        if(kind==4){pickup.UseText=portions==0?"再来一杯 · Refill":"吃一口 · Taste  "+portions+"/4";return;}
        if(portions==-1)pickup.UseText="拉开拉环 · Open";
        else if(portions==0)pickup.UseText="续满 · Refill";
        else pickup.UseText="喝一口 · Sip  "+portions+"/4";
    }

    private void Apply(bool instant){
        if(!ready||kind==0)return;
        UpdateText();
        if(kind==5){
            bool available=portions>=0&&!making;
            pickup.pickupable=available;
            canHit.enabled=available;
            emptyDish.enabled=!available&&!making;
            if(making){nectar.gameObject.SetActive(true);nectar.localScale=Vector3.one;return;}
        }
        if(kind==4&&canHit!=null)canHit.enabled=portions>=3;
        if(kind==3){
            bool visible=portions!=-2;
            shell.gameObject.SetActive(visible);
            canHit.enabled=visible&&!serving;
            pickup.pickupable=visible&&!serving;
            if(!serving){
                shell.localPosition=Vector3.zero;
                shell.localRotation=Quaternion.identity;
            }
            ring.localRotation=Quaternion.Euler(portions<0?0f:-31f,0f,0f);
            opening.SetActive(portions>=0);
            for(int j=0;j<4;j++)scaleMarks[j].SetActive(portions<0||j<portions);
            return;
        }
        target=Mathf.Max(0,portions)*.25f;
        if(instant)level=target;
        if(!pouring)Pour();
    }

    public void StartShaving(){
        making=true;recallAt=0f;
        if(Networking.IsOwner(gameObject))Pin();
        Apply(true);
    }
    public void EndShaving(){
        making=false;
        if(Networking.IsOwner(gameObject))portions=4;
        Apply(true);
    }
    public void Pour(){
        if(making){pouring=false;return;}
        level=Mathf.MoveTowards(level,target,Mathf.Clamp(Time.deltaTime,.002f,.075f)*(target>level?1.7f:1.18f));
        if(kind==1){
            tea.SetFloat("_Fill",level);
            steam.SetActive(level>.02f);
        }else if(kind==2){
            nectar.gameObject.SetActive(level>.006f);
            topping.gameObject.SetActive(level>.015f);
            float radius=.83f+.17f*level;
            nectar.localScale=new Vector3(radius,Mathf.Max(.005f,level),radius);
            topping.localPosition=oldTop-Vector3.up*((1f-level)*.088f);
            float scoop=.69f+.31f*level;
            topping.localScale=new Vector3(scoop,scoop,scoop);
        }
        else if(kind==5){
            float radius=.64f+.36f*Mathf.Sqrt(level);
            nectar.localScale=new Vector3(radius,Mathf.Max(.001f,level),radius);
            nectar.gameObject.SetActive(level>.001f);
        }else if(kind==4){
            for(int j=0;j<4;j++){
                float amount=Mathf.SmoothStep(0f,1f,Mathf.Clamp01(level*4f-j));
                GameObject layer=scaleMarks[j];
                if(layer.activeSelf!=(amount>.001f))layer.SetActive(amount>.001f);
                float width=canHit!=null?.68f+.32f*Mathf.Sqrt(amount):amount;
                layer.transform.localScale=new Vector3(width,Mathf.Max(.001f,amount),width);
            }
        }
        pouring=level!=target;
        if(pouring)SendCustomEventDelayedFrames(nameof(Pour),1);
    }
}
