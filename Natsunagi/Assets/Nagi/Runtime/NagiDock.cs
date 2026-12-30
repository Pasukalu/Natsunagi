using UnityEngine;
using UdonSharp;

[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class NagiDock : UdonSharpBehaviour
{
    public NagiRemote remote;
    public AudioSource click;
    public bool bedroom;
    public override void Interact(){
        if(remote.pickup.IsHeld)return;
        remote.Recall(bedroom);
        click.Play();
    }
}
