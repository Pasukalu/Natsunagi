using System;
using System.IO;
using System.Linq;
using UnityEngine;
using VRC.SDK3.ClientSim;
using VRC.SDK3.Components;
using VRC.SDKBase;
using VRC.Udon;
using VRC.Udon.Common;
using Object=UnityEngine.Object;
using static NagiSimulation;

// Feed the SDK's desktop hand its ordinary input events. The first hovering
// target is selected here; the actual ray reach is checked in NagiCheck.
public static class NagiWalkProbe {
    static int stage;
    static double when;
    static VRCPickup book;
    static Material paper;
    static ClientSimInputBase input;
    static Vector3 pose;
    static void Use(){
        input.SendUseEvent(true,HandType.RIGHT);
        input.SendUseEvent(false,HandType.RIGHT);
    }
    static void Aim(Spot place){
        var ray=place.Rotation*Vector3.forward;
        var p=place.Position-1.09f*ray;p.y=.11f;
        Networking.LocalPlayer.TeleportTo(p,place.Rotation);
    }
    static void Grab(){
        foreach(var hand in Resources.FindObjectsOfTypeAll<ClientSimPlayerHand>().Where(x=>x.gameObject.scene.IsValid()))
            hand.SetHoverPickupable(book.GetComponent<ClientSimPickupHelper>());
        input.SendGrabEvent(true,HandType.RIGHT);
        input.SendGrabEvent(false,HandType.RIGHT);
    }
    static void Drop(){
        input.SendDropEvent(true,HandType.RIGHT);
        input.SendDropEvent(false,HandType.RIGHT);
    }
    static bool Leaf(int index)=>Mathf.Abs(paper.GetFloat("_Page")-index)<.001f&&paper.GetFloat("_Leaf")==0;
    static Vector4 Marks=>paper.GetVector("_Collected");
    public static void Shot(string name,Vector3 pos,Quaternion rot,float field=61f,string folder="InPlay"){
        var old=RenderTexture.active;
        var cam=new GameObject("Proof of play").AddComponent<Camera>();
        cam.enabled=false;cam.nearClipPlane=.022f;cam.farClipPlane=880;cam.allowHDR=false;cam.allowMSAA=true;
        cam.useOcclusionCulling=false;cam.stereoTargetEye=StereoTargetEyeMask.None;
        cam.cullingMask=LayerMask.GetMask("Default","Water","Interactive","Environment","Pickup");
        if(folder=="Cinema")cam.cullingMask|=1<<5;
        cam.transform.SetPositionAndRotation(pos,rot);cam.aspect=16f/9f;cam.fieldOfView=field;
        var target=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        var pixels=new Texture2D(1920,1080,TextureFormat.RGB24,false,false);
        try{
            NagiFrame.Create(target,4);cam.targetTexture=target;
            cam.Render();NagiFrame.Read(target,pixels);
            string path=System.IO.Path.Combine("../QA",folder);
            Directory.CreateDirectory(path);
            File.WriteAllBytes(System.IO.Path.Combine(path,name+".jpg"),pixels.EncodeToJPG(95));
        }finally{
            cam.targetTexture=null;RenderTexture.active=old;target.Release();
            Object.DestroyImmediate(cam.gameObject);Object.DestroyImmediate(pixels);Object.DestroyImmediate(target);
        }
    }
    public static bool Run(IslandPlan plan,double now){
        if(stage>17)return true;
        if(now<when)return false;
        var user=Networking.LocalPlayer;
        var hd=user.GetTrackingData(VRCPlayerApi.TrackingDataType.Head);
        double delay=.35;
        switch(stage){
        case 0:
            book=GameObject.Find(plan.passport.n).GetComponent<VRCPickup>();
            paper=book.transform.Find("Passport").GetComponent<MeshRenderer>().sharedMaterial;
            input=(ClientSimInputBase)Resources.FindObjectsOfTypeAll<ClientSimInputManager>().Single(x=>x.gameObject.scene.IsValid() && x.GetInput()!=null).GetInput();
            Check(Leaf(0)&&Marks==Vector4.zero&&!book.IsHeld,"Personal stamp book begins clean");
            Aim(plan.seals[0]);break;
        case 1:
            Grab();delay=.79;break;
        case 2:
            Check(book.IsHeld && book.currentHand==VRC_Pickup.PickupHand.Right,"ClientSim auto-hold on right hand after releasing grab");
            var t=book.transform;
            var eye=Quaternion.Inverse(hd.rotation)*(t.position-hd.position);
            float face=Vector3.Dot((hd.position-t.position).normalized,t.up);
            float upright=Vector3.Dot(t.forward,hd.rotation*Vector3.up);
            Check(face>.75f&&upright>.75f&&eye.z>.225f&&Mathf.Abs(eye.x)<.101f&&Mathf.Abs(eye.y)<.164f,
                "Guide facing player, upright; eye offset "+eye.ToString("F3")+" normal "+face.ToString("F2")+" up "+upright.ToString("F2"));
            Shot("01 Holding the book",hd.position,hd.rotation);
            Use();delay=.86;break;
        case 3:
            Check(Marks==new Vector4(1,0,0,0)&&Leaf(0),"Use at the post office prints only its own seal");
            Use();delay=.216;break;
        case 4:
            Check(paper.GetFloat("_Leaf")>0 && paper.GetFloat("_Leaf")<1,"An additional Use turns the page, no duplicate seal");
            Shot("02 Turning a leaf",hd.position,hd.rotation);
            delay=.68;break;
        case 5:
            Check(Leaf(1)&&Marks==new Vector4(1,0,0,0),"Handheld page has settled at the chimes");
            Aim(plan.seals[1]);break;
        case 6:
            Use();delay=.86;break;
        case 7:
            Check(Marks==new Vector4(1,1,0,0)&&Leaf(1),"Wind chime imprint from the held book");
            Shot("03 Wind chime seal",hd.position,hd.rotation);
            Aim(plan.seals[2]);break;
        case 8:
            Use();delay=1.13;break;
        case 9:
            Check(Marks==new Vector4(1,1,1,0)&&Leaf(2),"Kazemachi imprint opens the lane entry");
            Aim(plan.seals[3]);break;
        case 10:
            Use();delay=.95;break;
        case 11:
            Check(Leaf(3)&&Marks==Vector4.one&&plan.seals.All(x=>GameObject.Find("Seal slip "+(x.index+1))),
                "All four local marks and all four receipt flags");
            var lastEye=Quaternion.Inverse(hd.rotation)*(book.transform.position-hd.position);
            Check(book.IsHeld && lastEye.z>.25f && lastEye.z<.65f && Mathf.Abs(lastEye.x)<.1f,"Guide follows player through four changes of location "+lastEye);
            Shot("04 Four stamps",hd.position,hd.rotation);
            Drop();delay=.75;break;
        case 12:
            Check(!book.IsHeld&&Vector3.Distance(plan.passport.Position,book.transform.position)<.037f&&Marks==Vector4.one,
                "Dropping the book returns it to the desk without erasing progress "+book.transform.position);
            Aim(plan.seals[0]);break;
        case 13:
            var desk=GameObject.Find(plan.seals[0].n);
            pose=desk.transform.Find("Hanko 1").localPosition;
            desk.GetComponent<UdonBehaviour>().Interact();
            delay=.167;break;
        case 14:
            Check((GameObject.Find("Hanko 1").transform.localPosition-pose).y<-.006f,"Wooden stamp descends on direct interaction");
            delay=.78;break;
        case 15:
            Check(Leaf(0)&&Marks==Vector4.one&&Vector3.Distance(GameObject.Find("Hanko 1").transform.localPosition,pose)<.0001f,
                "Stamp springs back; direct interaction with empty hands reopens its entry");
            Grab();delay=.75;break;
        case 16:
            Check(book.IsHeld&&Marks==Vector4.one,"Reacquiring the book preserves all marks");
            Drop();delay=.5;break;
        case 17:
            Check(Vector3.Distance(plan.passport.Position,book.transform.position)<.037f&&!book.IsHeld,"Guide rests on its own desk");
            user.TeleportTo(plan.spawn.Position,plan.spawn.Rotation);
            break;
        }
        when=now+delay;stage++;return false;
    }
}
