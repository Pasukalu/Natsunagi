using UnityEditor;
using VRC.Core;
using System.IO;

[InitializeOnLoad]
static class NagiPublisherStatus {
    static NagiPublisherStatus() {
        if (UnityEngine.Application.isBatchMode || !File.Exists("../QA/ShowSdk.once")) return;
        File.Move("../QA/ShowSdk.once","../QA/ShowSdk.started");
        EditorApplication.delayCall += () => EditorApplication.ExecuteMenuItem("VRChat SDK/Show Control Panel");
        double end = EditorApplication.timeSinceStartup + 180;
        string last = "";
        void Check() {
            string status = APIUser.IsLoggedIn ? "Signed in, can publish worlds = " + APIUser.CurrentUser.canPublishWorlds : "Signed out";
            if (status != last) File.WriteAllText("../QA/PublisherStatus.txt",last = status);
            if(EditorApplication.timeSinceStartup > end) EditorApplication.update -= Check;
        }
        EditorApplication.update += Check;
    }
}
