#if UNITY_EDITOR
using System.Collections.Generic;
using UnityEngine;
// Added only to a disposable, unsaved copy of the open scene by NagiProfile.
[ExecuteAlways]
public sealed class NagiVisible : MonoBehaviour
{
    public static Camera lens;
    public static readonly HashSet<NagiVisible> seen=new HashSet<NagiVisible>();
    public int triangles;
    void OnWillRenderObject(){if(Camera.current==lens)seen.Add(this);}
}
#endif
