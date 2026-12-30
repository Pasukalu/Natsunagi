using UnityEngine;
using UdonSharp;
using VRC.SDK3.Components;
using VRC.SDKBase;

// A personal controller, with no ObjectSync. Only the carry rail belongs
// to the pickup. Each key has its own interactive hit area.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiRemote : UdonSharpBehaviour
{
    public VRCPickup pickup;
    public Rigidbody body;
    public Transform grip;
    public GameObject lobbyMirror, roomMirror;
    public GameObject lobbyLabel, roomLabel, lamp;
    public Vector3 home, bedside;
    public Quaternion dock;
    public bool inRoom;
    public NagiCinema cinema;
    private bool polling;
    private float placeAfter;

    void Start(){
        if(grip!=null && Networking.LocalPlayer!=null && !Networking.LocalPlayer.IsUserInVR()){
            // Keep the whole face inside desktop FOV, leaving the rail reachable
            // after release. VR users hold the rail itself with either hand.
            grip.localPosition=new Vector3(.096f,-.116f,-.211f);
            grip.localRotation=Quaternion.Euler(-10f,0f,-90f);
        }
        lobbyMirror.SetActive(false);
        roomMirror.SetActive(false);
        Refresh();
    }

    public override void OnPickup(){
        // A long initial desktop grab also fires Use once at 0.5 seconds.
        placeAfter=Time.time+((Networking.LocalPlayer!=null&&!Networking.LocalPlayer.IsUserInVR()) ? .68f : 0f);
        if(!polling)Track();
    }
    public void Track(){
        Refresh();
        polling=pickup.IsHeld;
        if(polling)SendCustomEventDelayedSeconds(nameof(Track),.14f);
    }
    public override void OnPickupUseDown(){
        if(pickup.IsHeld&&Time.time>=placeAfter)pickup.Drop();
    }
    public override void OnDrop(){
        Refresh();
        SendCustomEventDelayedFrames(nameof(Refresh),2);
    }
    public void Refresh(){
        Vector3 p=transform.position;
        bool room=p.x< -4.08f&&p.x> -7.71f&&p.z< -1.08f&&p.z> -5.83f;
        if(room!=inRoom){
            // Carrying an active panel across the curtain closes the previous
            // reflection. The new room stays dark until explicitly requested.
            (inRoom?roomMirror:lobbyMirror).SetActive(false);
            inRoom=room;
        }
        lobbyLabel.SetActive(!room);
        roomLabel.SetActive(room);
        lamp.SetActive(room?roomMirror.activeSelf:lobbyMirror.activeSelf);
    }
    public void Mirror(){
        Refresh();
        if(inRoom&&cinema!=null&&cinema.watching)cinema.CloseScreen();
        var target=inRoom?roomMirror:lobbyMirror;
        target.SetActive(!target.activeSelf);
        lamp.SetActive(target.activeSelf);
    }
    public void Recall(bool bedroom){
        if(pickup.IsHeld)return;
        Vector3 p=bedroom?bedside:home;
        Quaternion q=bedroom?Quaternion.Euler(10f,0f,0f):dock;
        body.position=p;
        body.rotation=q;
        transform.SetPositionAndRotation(p,q);
        Refresh();
    }
}
