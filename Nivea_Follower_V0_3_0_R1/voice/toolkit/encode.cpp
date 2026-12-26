// Local test tool. Input: headerless S16LE mono 44100. Output: WMA2 packets + cumulative offsets.
#define NOMINMAX
#include <windows.h>
#include <mfapi.h>
#include <mfidl.h>
#include <mferror.h>
#include <wmcodecdsp.h>
#include <wrl/client.h>
#include <vector>
#include <cstdio>
#include <fstream>
#include <algorithm>
#include <cmath>
using Microsoft::WRL::ComPtr;
using Bytes=std::vector<BYTE>;
#define CHECK(e) do { auto res=(e); if(FAILED(res)){ fprintf(stderr,"line %d: %s HRESULT %08lX\n",__LINE__,#e,(unsigned long)res);throw res;} }while(0)

static void encode(const char* in, const char* out) {
    std::ifstream f(in,std::ios::binary);
    Bytes pcm((std::istreambuf_iterator<char>(f)),std::istreambuf_iterator<char>());
    if (pcm.empty() || pcm.size()%2) throw E_INVALIDARG;
    ComPtr<IMFTransform> enc;
    CHECK(CoCreateInstance(CLSID_CWMAEncMediaObject,nullptr,CLSCTX_INPROC_SERVER,IID_PPV_ARGS(&enc)));
    ComPtr<IMFMediaType> selected;
    for (DWORD i=0;;++i) {
        ComPtr<IMFMediaType> mt;
        HRESULT hr=enc->GetOutputAvailableType(0,i,&mt);
        if (hr==MF_E_NO_MORE_TYPES) break;
        CHECK(hr);
        auto rate=MFGetAttributeUINT32(mt.Get(),MF_MT_AUDIO_SAMPLES_PER_SECOND,0);
        auto ch=MFGetAttributeUINT32(mt.Get(),MF_MT_AUDIO_NUM_CHANNELS,0);
        auto avg=MFGetAttributeUINT32(mt.Get(),MF_MT_AUDIO_AVG_BYTES_PER_SECOND,0);
        GUID guid{};
        CHECK(mt->GetGUID(MF_MT_SUBTYPE,&guid));
        if(rate!=44100 || ch!=1 || guid!=MFAudioFormat_WMAudioV8) continue;
        auto block=MFGetAttributeUINT32(mt.Get(),MF_MT_AUDIO_BLOCK_ALIGNMENT,0);
        fprintf(stderr,"type %u: avg %u, block %u\n",i,avg,block);
        if(avg==6003 && block==2230) selected=mt;
    }
    if(!selected) throw E_FAIL;
    CHECK(enc->SetOutputType(0,selected.Get(),0));
    WAVEFORMATEX fmt{WAVE_FORMAT_PCM,1,44100,88200,2,16,0};
    ComPtr<IMFMediaType> input;
    CHECK(MFCreateMediaType(&input));
    CHECK(MFInitMediaTypeFromWaveFormatEx(input.Get(),&fmt,sizeof(fmt)));
    CHECK(enc->SetInputType(0,input.Get(),0));
    MFT_OUTPUT_STREAM_INFO oi{};
    CHECK(enc->GetOutputStreamInfo(0,&oi));
    CHECK(enc->ProcessMessage(MFT_MESSAGE_NOTIFY_BEGIN_STREAMING,0));
    CHECK(enc->ProcessMessage(MFT_MESSAGE_NOTIFY_START_OF_STREAM,0));
    std::ofstream w(out,std::ios::binary);
    auto pull=[&](){
        for(;;) {
            ComPtr<IMFSample> s;
            ComPtr<IMFMediaBuffer> b;
            CHECK(MFCreateSample(&s));
            CHECK(MFCreateMemoryBuffer(std::max(oi.cbSize,DWORD(2230)),&b));
            CHECK(s->AddBuffer(b.Get()));
            MFT_OUTPUT_DATA_BUFFER obs{};
            obs.pSample=s.Get();
            DWORD status=0;
            HRESULT hr=enc->ProcessOutput(0,1,&obs,&status);
            if(obs.pEvents) obs.pEvents->Release();
            if(hr==MF_E_TRANSFORM_NEED_MORE_INPUT) break;
            CHECK(hr);
            LONGLONG t=0,d=0;
            CHECK(s->GetSampleTime(&t));
            CHECK(s->GetSampleDuration(&d));
            BYTE* ptr=nullptr;
            DWORD len=0;
            CHECK(b->Lock(&ptr,nullptr,&len));
            w.write(reinterpret_cast<const char*>(ptr),len);
            CHECK(b->Unlock());
            printf("%lu %lld %lld\n",len,t,d);
        }
    };
    for(DWORD off=0;off<pcm.size();) {
        DWORD n=std::min(DWORD(pcm.size()-off),DWORD(4096));
        ComPtr<IMFSample> s;
        ComPtr<IMFMediaBuffer> b;
        CHECK(MFCreateSample(&s));
        CHECK(MFCreateMemoryBuffer(n,&b));
        BYTE* ptr=nullptr;
        CHECK(b->Lock(&ptr,nullptr,nullptr));
        memcpy(ptr,pcm.data()+off,n);
        CHECK(b->Unlock());
        CHECK(b->SetCurrentLength(n));
        CHECK(s->AddBuffer(b.Get()));
        auto time=[](DWORD pos){return 10000000LL*pos/88200;};
        CHECK(s->SetSampleTime(time(off)));
        CHECK(s->SetSampleDuration(time(off+n)-time(off)));
        CHECK(enc->ProcessInput(0,s.Get(),0));
        pull();
        off+=n;
    }
    CHECK(enc->ProcessMessage(MFT_MESSAGE_NOTIFY_END_OF_STREAM,0));
    CHECK(enc->ProcessMessage(MFT_MESSAGE_COMMAND_DRAIN,0));
    pull();
    CHECK(enc->ProcessMessage(MFT_MESSAGE_NOTIFY_END_STREAMING,0));
}
int main(int argc,char**argv) {
    if(argc!=3) return 2;
    try {
        CHECK(CoInitializeEx(nullptr,COINIT_MULTITHREADED));
        CHECK(MFStartup(MF_VERSION));
        encode(argv[1],argv[2]);
        MFShutdown();
        CoUninitialize();
        return 0;
    }catch(...) {return 1;}
}
