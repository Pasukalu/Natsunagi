#if UNITY_EDITOR && ENABLE_INPUT_SYSTEM
using UnityEngine;
[DefaultExecutionOrder(-30000)]
public sealed class NagiStrollInput : MonoBehaviour
{
    public System.Action feed;
    void Update()=>feed?.Invoke();
}
#endif
