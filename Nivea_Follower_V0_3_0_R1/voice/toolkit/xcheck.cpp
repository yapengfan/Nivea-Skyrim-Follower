// Local only. Validate generated clips in a muted XAudio2 instance.
#define NOMINMAX
#include <windows.h>
#include <xaudio2.h>
#include <vector>
#include <filesystem>
#include <cstdio>
#include <fstream>
#include <memory>
#include <algorithm>
#include <atomic>
using Bytes=std::vector<BYTE>;
namespace fs=std::filesystem;
#define CHECK(e) do { auto res=(e); if(FAILED(res)){ fprintf(stderr,"line %d: %s HRESULT %08lX\n",__LINE__,#e,(unsigned long)res);throw res;} }while(0)
struct Test : IXAudio2VoiceCallback {
    std::atomic<bool> ended=false;
    std::atomic<HRESULT> error=S_OK;
    UINT64 peak=0;
    void STDMETHODCALLTYPE OnVoiceProcessingPassStart(UINT32) override {}
    void STDMETHODCALLTYPE OnVoiceProcessingPassEnd() override {}
    void STDMETHODCALLTYPE OnStreamEnd() override {ended=true;}
    void STDMETHODCALLTYPE OnBufferStart(void*) override {}
    void STDMETHODCALLTYPE OnBufferEnd(void*) override {}
    void STDMETHODCALLTYPE OnLoopEnd(void*) override {}
    void STDMETHODCALLTYPE OnVoiceError(void*,HRESULT hr) override {error=hr;}
    Bytes data;
    std::vector<UINT32> dpds;
    IXAudio2SourceVoice* voice=nullptr;
    std::string name;
    WAVEFORMATEX fmt{};
    UINT32 u32(size_t offset) {
        if (offset+4>data.size()) throw E_INVALIDARG;
        UINT32 value;
        memcpy(&value,data.data()+offset,4);
        return value;
    }
    void load(IXAudio2* audio, fs::path path) {
        name=path.stem().string();
        std::ifstream file(path,std::ios::binary);
        data.assign(std::istreambuf_iterator<char>(file),std::istreambuf_iterator<char>());
        if(u32(0)!=0x455a5546||u32(4)!=1) throw E_INVALIDARG;
        size_t base=12u+u32(8);
        if(base+46>data.size()||u32(base)!=0x46464952||u32(base+8)!=0x414d5758||
           u32(base+16)!=sizeof(fmt)||u32(base+38)!=0x73647064) throw E_INVALIDARG;
        memcpy(&fmt,data.data()+base+20,sizeof(fmt));
        size_t bytes=u32(base+42);
        size_t off=base+46+bytes;
        if(!bytes||bytes%4||off+8>data.size()||u32(off+4)!=data.size()-off-8) throw E_INVALIDARG;
        dpds.resize(bytes/4);
        memcpy(dpds.data(),data.data()+base+46,bytes);
        CHECK(audio->CreateSourceVoice(&voice,&fmt,0,2.0f,this));
        CHECK(voice->SetVolume(0));
        XAUDIO2_BUFFER buf{};
        buf.AudioBytes=u32(off+4);
        buf.pAudioData=data.data()+off+8;
        buf.Flags=XAUDIO2_END_OF_STREAM;
        XAUDIO2_BUFFER_WMA wma{dpds.data(),UINT32(dpds.size())};
        CHECK(voice->SubmitSourceBuffer(&buf,&wma));
        CHECK(voice->Start());
    }
    ~Test() {if(voice) voice->DestroyVoice();}
};
static void run(IXAudio2* audio) {
    std::vector<std::unique_ptr<Test>> tests;
    for(auto& entry:fs::directory_iterator("assets")) {
        if(entry.path().extension()!=".fuz") continue;
        auto test=std::make_unique<Test>();
        test->load(audio,entry.path());
        tests.push_back(std::move(test));
    }
    if(tests.empty()) throw E_INVALIDARG;
    auto deadline=GetTickCount64()+25000;
    for(;;) {
        bool done=true;
        for(auto& test:tests) {
            XAUDIO2_VOICE_STATE state{};
            test->voice->GetState(&state);
            CHECK(test->error.load());
            test->peak=std::max(test->peak,state.SamplesPlayed);
            if(state.BuffersQueued!=0||!test->ended) done=false;
        }
        if(done) break;
        if(GetTickCount64()>deadline) throw E_FAIL;
        Sleep(5);
    }
    printf("LineID\tExpectedSamples\tPeakObservedBeforeStreamEnd\tBuffersQueued\tStreamEnd\tError\n");
    bool ok=true;
    for(auto& test:tests) {
        XAUDIO2_VOICE_STATE state{};
        test->voice->GetState(&state);
        printf("%s\t%u\t%llu\t%u\t%d\t%08lX\n",test->name.c_str(),test->dpds.back()/2,test->peak,state.BuffersQueued,int(test->ended.load()),test->error.load());
        if(state.BuffersQueued || test->peak+4096<test->dpds.back()/2 || !test->ended || FAILED(test->error.load())) ok=false;
    }
    if(!ok) throw E_FAIL;
}
int main() {
    try {
        CHECK(CoInitializeEx(nullptr,COINIT_MULTITHREADED));
        IXAudio2* audio=nullptr;
        CHECK(XAudio2Create(&audio));
        IXAudio2MasteringVoice* sink=nullptr;
        CHECK(audio->CreateMasteringVoice(&sink));
        CHECK(sink->SetVolume(0));
        run(audio);
        sink->DestroyVoice();
        audio->Release();
        CoUninitialize();
        return 0;
    } catch(...) {return 1;}
}
