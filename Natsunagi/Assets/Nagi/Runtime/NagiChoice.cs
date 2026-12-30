using UdonSharp;
using UnityEngine;

[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiChoice : UdonSharpBehaviour
{
    public NagiDrink can;
    public NagiFan fan;
    public int speed;
    public override void Interact(){
        if(can!=null)can.Dispense();
        else if(speed<0)fan.Select((fan.setting+1)%4);
        else fan.Select(speed);
    }
}
