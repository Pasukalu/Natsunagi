using UnityEngine;
public static class NagiFinishPier {
    public static void Run(){
        NagiReflections.Run();
        NagiOcclusion.Run();
        NagiCheck.Run();
        NagiMinami.Run();
    }
}
