using UdonSharp;
using UnityEngine;

[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiClock : UdonSharpBehaviour
{
    public Transform hour;
    public Transform minute;
    public Transform second;
    public Transform portHour, portMinute, portSecond;

    void Start(){Tick();}
    public void Tick()
    {
        System.DateTime now=System.DateTime.Now;
        float m=now.Minute+now.Second/60f;
        // Both clocks use a single timestamp and timer. The station is
        // mounted on the east face, the harbour clock faces south.
        float h=-(now.Hour%12+m/60f)*30f;
        float s=-now.Second*6f;
        hour.localRotation=Quaternion.Euler(0,-90,h);
        minute.localRotation=Quaternion.Euler(0,-90,-m*6f);
        second.localRotation=Quaternion.Euler(0,-90,s);
        if(portHour!=null && portMinute!=null && portSecond!=null){
            portHour.localRotation=Quaternion.Euler(0,0,h);
            portMinute.localRotation=Quaternion.Euler(0,0,-m*6f);
            portSecond.localRotation=Quaternion.Euler(0,0,s);
        }
        SendCustomEventDelayedSeconds(nameof(Tick),1f);
    }
}
