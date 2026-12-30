using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;
using VRC.SDK3.Components;
using VRC.SDK3.Components.Video;
using VRC.SDK3.Video.Components.AVPro;

[UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
public class NagiCinema : UdonSharpBehaviour
{
    public VRCAVProVideoPlayer player;
    public VRCUrlInputField address;
    public AudioSource speaker;
    public GameObject controls, screen, plaque;
    public BoxCollider pictureHit;
    public Text status, timeLabel, playLabel, volumeLabel, muteLabel, entry;
    public NagiRemote remote;
    public NagiSwitch music;
    [UdonSynced] private VRCUrl link=VRCUrl.Empty;
    [UdonSynced] private int edition;
    [UdonSynced] private int atTime;
    [UdonSynced] private float position;
    [UdonSynced] private bool paused;
    [UdonSynced] private bool activeFilm;
    [HideInInspector] public bool watching;
    private bool ready,loading,failed,queued,muted,polling;
    private int loadedEdition=-1;
    private float earliest,timeout,noticeUntil,correctAt;
    private int gain=60;
    private bool playingLocal;
    private int opening=-1;

    void Start(){
        screen.SetActive(false);
        controls.SetActive(false);
        plaque.SetActive(true);
        UpdateEntry();
        UpdateGain();
    }
    private void UpdateEntry(){
        entry.text=watching?"收起画面":activeFilm?"加入放映":"一起看";
    }
    public override void Interact(){
        if(watching){CloseScreen();return;}
        if(remote.roomMirror.activeSelf){remote.roomMirror.SetActive(false);remote.Refresh();}
        watching=true;pictureHit.enabled=false;
        controls.SetActive(true);
        UpdateEntry();
        ApplyState();
        if(!polling){polling=true;Poll();}
    }
    public void CloseScreen(){
        watching=false;pictureHit.enabled=true;
        controls.SetActive(false);
        StopLocal();
        UpdateEntry();
    }
    private void StopLocal(){
        bool wasActive=ready||loading;
        ready=false;loading=false;queued=false;failed=false;
        playingLocal=false;
        loadedEdition=-1;
        screen.SetActive(false);
        if(wasActive)player.Stop();
        music.CinemaSound(false);
        noticeUntil=0f;
    }
    private bool Own(){
        if(!Networking.IsOwner(gameObject))Networking.SetOwner(Networking.LocalPlayer,gameObject);
        if(Networking.IsOwner(gameObject))return true;
        Notice("暂时无法接管，请重试");
        return false;
    }
    private void Notice(string message){
        status.text=message;noticeUntil=Time.time+3.5f;
    }
    private void Publish(){
        RequestSerialization();ApplyState();
    }
    public void LoadFilm(){
        if(!watching)return;
        VRCUrl candidate=address.GetUrl();
        string raw=candidate==null?"":candidate.Get();
        if(string.IsNullOrEmpty(raw)||raw.Length<10||!raw.StartsWith("https://")||raw.Contains(" ")){
            Notice("请粘贴完整的 HTTPS 视频链接");return;
        }
        if(!Own())return;
        link=candidate;
        edition++;opening=edition;
        activeFilm=true;paused=false;
        position=0f;atTime=Networking.GetServerTimeInMilliseconds();
        address.SetUrl(VRCUrl.Empty);
        Publish();
    }
    private float Clock(){
        int ms=Networking.GetServerTimeInMilliseconds()-atTime;
        return position+(paused?0f:Mathf.Max(0f,ms*.001f));
    }
    private float Duration(){
        if(!ready)return 0f;
        float d=player.GetDuration();
        return d>0f&&d<864000f?d:0f;
    }
    public void TogglePlay(){
        if(!watching||!activeFilm||!ready){Notice("请先载入视频");return;}
        if(Duration()<=0f){Notice("直播跟随实时画面");return;}
        if(!Own())return;
        position=Clock();atTime=Networking.GetServerTimeInMilliseconds();
        paused=!paused;Publish();
    }
    public void BackTen(){Skip(-10f);}
    public void AheadTen(){Skip(10f);}
    private void Skip(float seconds){
        if(!watching||!activeFilm||!ready||Duration()<=0f){Notice("当前不能跳转");return;}
        if(!Own())return;
        position=Mathf.Clamp(Clock()+seconds,0f,Mathf.Max(0f,Duration()-.3f));
        atTime=Networking.GetServerTimeInMilliseconds();
        Publish();
    }
    public void StopFilm(){
        if(!watching||!activeFilm||!Own())return;
        ClearFilm();
    }
    private void ClearFilm(){
        activeFilm=false;paused=false;link=VRCUrl.Empty;edition++;position=0;
        Publish();
    }
    public void LocalDown(){gain=Mathf.Max(0,gain-10);muted=false;UpdateGain();}
    public void LocalUp(){gain=Mathf.Min(100,gain+10);muted=false;UpdateGain();}
    public void LocalMute(){muted=!muted;UpdateGain();}
    private void UpdateGain(){
        speaker.volume=muted?0f:gain*.01f;
        speaker.mute=muted;
        volumeLabel.text=gain.ToString()+"%";
        muteLabel.text=muted?"开声":"静音";
        music.CinemaSound(watching&&playingLocal&&!muted&&gain>0);
    }
    public void Resync(){
        if(!watching||!activeFilm)return;
        if(failed||(!loading&&!ready)){StopLocal();ApplyState();}
        else if(ready){Align(true);Notice("已对齐房间进度");}
    }
    public override void OnDeserialization(){ApplyState();}
    public override void OnOwnershipTransferred(VRCPlayerApi owner){
        if(owner.isLocal&&activeFilm&&watching&&ready)Align(false);
    }
    private void ApplyState(){
        UpdateEntry();
        if(!watching)return;
        if(!activeFilm){
            StopLocal();status.text="粘贴视频链接，开始一起看";
            timeLabel.text="--:--  /  --:--";playLabel.text="暂停";return;
        }
        playLabel.text=paused?"继续":"暂停";
        if(loadedEdition!=edition){
            StopLocal();queued=true;loadedEdition=edition;
            timeLabel.text="--:--  /  --:--";
        }
        if(queued)TryLoad();
        else if(ready)Align(true);
    }
    private void TryLoad(){
        if(!watching||!activeFilm||!queued)return;
        if(Time.time<earliest){status.text="等待载入…";return;}
        earliest=Time.time+5.5f;
        timeout=Time.time+35f;
        queued=false;loading=true;failed=false;
        status.text="正在连接…";
        player.LoadURL(link);
    }
    public override void OnVideoReady(){
        if(!watching||!loading||!activeFilm||loadedEdition!=edition)return;
        loading=false;ready=true;
        if(opening==edition&&Networking.IsOwner(gameObject)&&!paused&&position==0f){
            atTime=Networking.GetServerTimeInMilliseconds();RequestSerialization();
        }
        opening=-1;
        screen.SetActive(true);
        player.Play();
        Align(true);
        SendCustomEventDelayedFrames(nameof(LockFrame),3);
    }
    public override void OnVideoStart(){
        if(!watching||!activeFilm||!ready)return;
        SendCustomEventDelayedFrames(nameof(LockFrame),2);
    }
    public void LockFrame(){if(watching&&ready&&activeFilm)Align(true);}
    private void Align(bool force){
        if(!ready||!activeFilm||!watching)return;
        float seconds=Clock();
        float d=Duration();
        if(d>0&&seconds>=d){
            if(Networking.IsOwner(gameObject)){ClearFilm();return;}
            playingLocal=false;
            if(player.IsPlaying)player.Pause();
            music.CinemaSound(false);
            status.text="放映结束";return;
        }
        if(!paused&&!player.IsPlaying)player.Play();
        if(d>0&&(force||Mathf.Abs(player.GetTime()-seconds)>1.25f))player.SetTime(seconds);
        if(paused&&player.IsPlaying)player.Pause();
        playingLocal=!paused;
        UpdateGain();
        if(Time.time>=noticeUntil)status.text=paused?"同步暂停":d>0?"同步放映中":"直播中";
        correctAt=Time.time+2.5f;
    }
    public override void OnVideoEnd(){
        if(!activeFilm||!ready||!watching)return;
        if(Networking.IsOwner(gameObject)){ClearFilm();return;}
        StopLocal();failed=true;status.text="放映结束";
    }
    public override void OnVideoError(VideoError error){
        if(!watching||!activeFilm||(!ready&&!loading))return;
        StopLocal();
        failed=true;loadedEdition=edition;
        if(error==VideoError.RateLimited){queued=true;earliest=Time.time+6f;status.text="稍后自动重试";return;}
        if(error==VideoError.AccessDenied)status.text="链接受限，请更换可信来源";
        else if(error==VideoError.InvalidURL)status.text="链接无效，请更换视频";
        else status.text="播放失败，请按重连";
    }
    private string Stamp(float value){
        int s=(int)Mathf.Max(0,value);
        int m=s/60;
        return (m<10?"0":"")+m.ToString()+":"+(s%60<10?"0":"")+(s%60).ToString();
    }
    public void Poll(){
        if(!watching){polling=false;return;}
        if(remote.roomMirror.activeSelf){CloseScreen();polling=false;return;}
        if(queued)TryLoad();
        if(loading&&Time.time>timeout){
            StopLocal();failed=true;loadedEdition=edition;status.text="载入超时，请按重连";
        }
        if(ready&&activeFilm){
            if(Time.time>=correctAt)Align(false);
            if(ready)timeLabel.text=Duration()>0?Stamp(Clock())+"  /  "+Stamp(Duration()):"LIVE";
        }else if(!activeFilm&&Time.time>=noticeUntil)status.text="粘贴视频链接，开始一起看";
        SendCustomEventDelayedSeconds(nameof(Poll),.35f);
    }
}