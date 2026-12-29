// Runs ff6fx outside the game: a saved screenshot plus a made-up depth picture go in, the finished picture comes out.
// Also checks that every setting the game relies on is put back, and that a wrong target is refused instead of crashing.
#include <d3d11.h>
#include <d3dcompiler.h>
#include <stdio.h>
#include <vector>
int main(int n, char** a)
{
    int w = 1920, h = 1080; HMODULE m = LoadLibraryA(a[1]); if (!m) { printf("FAIL load %lu\n", GetLastError()); return 1; }
    auto ev = ((void* (*)())GetProcAddress(m, "FxEvent"))(); auto set = (void (*)(void*, int, int, const float*))GetProcAddress(m, "FxSet"); auto st = (void (*)(char*, int, int*, int*, float*))GetProcAddress(m, "FxStatus");
    ID3D11Device* d; ID3D11DeviceContext* c; D3D_FEATURE_LEVEL fl = D3D_FEATURE_LEVEL_11_0; HRESULT hr = D3D11CreateDevice(0, D3D_DRIVER_TYPE_HARDWARE, 0, D3D11_CREATE_DEVICE_DEBUG, &fl, 1, D3D11_SDK_VERSION, &d, 0, &c); bool dbg = SUCCEEDED(hr);
    if (!dbg) hr = D3D11CreateDevice(0, D3D_DRIVER_TYPE_HARDWARE, 0, 0, &fl, 1, D3D11_SDK_VERSION, &d, 0, &c); printf("device 0x%08X debug layer %d\n", (unsigned)hr, dbg); if (FAILED(hr)) return 1;
    std::vector<unsigned char> px(w * h * 4); FILE* f = fopen(a[2], "rb"); fread(px.data(), 1, px.size(), f); fclose(f);
    D3D11_TEXTURE2D_DESC t = { (UINT)w, (UINT)h, 1, 1, DXGI_FORMAT_R8G8B8A8_TYPELESS, { 1, 0 }, D3D11_USAGE_DEFAULT, D3D11_BIND_RENDER_TARGET | D3D11_BIND_SHADER_RESOURCE, 0, 0 }; D3D11_SUBRESOURCE_DATA sd = { px.data(), (UINT)w * 4, 0 };
    ID3D11Texture2D *col, *dep; d->CreateTexture2D(&t, &sd, &col); t.Format = DXGI_FORMAT_R24G8_TYPELESS; t.BindFlags = D3D11_BIND_DEPTH_STENCIL; d->CreateTexture2D(&t, 0, &dep);
    D3D11_RENDER_TARGET_VIEW_DESC rv = { DXGI_FORMAT_R8G8B8A8_UNORM, D3D11_RTV_DIMENSION_TEXTURE2D }; ID3D11RenderTargetView* rt; d->CreateRenderTargetView(col, &rv, &rt); D3D11_DEPTH_STENCIL_VIEW_DESC dv = { DXGI_FORMAT_D24_UNORM_S8_UINT, D3D11_DSV_DIMENSION_TEXTURE2D }; ID3D11DepthStencilView* ds; d->CreateDepthStencilView(dep, &dv, &ds);
    const char* src = "void vs(uint i:SV_VertexID,out float4 p:SV_Position,out float2 u:T){u=float2((i<<1)&2,i&2);p=float4(u*float2(2,-2)+float2(-1,1),0,1);}"
        "float ps(float4 p:SV_Position,float2 u:T):SV_Depth{float t=(1-2*u.y)*tan(radians(10)),z=443/(1-t),n=88.6,f=1772;return (n*f/z-n)/(f-n);}";       // a flat floor seen at 45 degrees
    ID3DBlob *bv, *bp, *e = 0; D3DCompile(src, strlen(src), 0, 0, 0, "vs", "vs_4_0", 0, 0, &bv, &e); D3DCompile(src, strlen(src), 0, 0, 0, "ps", "ps_4_0", 0, 0, &bp, &e); ID3D11VertexShader* vs; ID3D11PixelShader* ps; d->CreateVertexShader(bv->GetBufferPointer(), bv->GetBufferSize(), 0, &vs); d->CreatePixelShader(bp->GetBufferPointer(), bp->GetBufferSize(), 0, &ps);
    D3D11_DEPTH_STENCIL_DESC dd = {}; dd.DepthEnable = 1; dd.DepthWriteMask = D3D11_DEPTH_WRITE_MASK_ALL; dd.DepthFunc = D3D11_COMPARISON_ALWAYS; ID3D11DepthStencilState* dss; d->CreateDepthStencilState(&dd, &dss); c->OMSetDepthStencilState(dss, 7);
    D3D11_VIEWPORT vp = { 0, 0, (float)w, (float)h, 0, 1 }; c->RSSetViewports(1, &vp); c->OMSetRenderTargets(0, 0, ds); c->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST); c->VSSetShader(vs, 0, 0); c->PSSetShader(ps, 0, 0); c->Draw(3, 0);
    c->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLESTRIP); D3D11_VIEWPORT odd = { 3, 5, 700, 300, .1f, .9f }; c->RSSetViewports(1, &odd); float bf[4] = { .1f, .2f, .3f, .4f }; c->OMSetBlendState(0, bf, 0xF0F0);
    float p[24] = { 88.6f, 1772, 443, 24, 70, 9, 90, .55f, .16f, .22f, .36f, 0, .55f, .72f, .75f, .62f, .86f, .95f, 1.12f, 0, 0, 0, 0, 0 };
    char msg[512]; int runs, skips; float ms; auto go = [&](const char* what) { ((void(__stdcall*)(int))ev)(1); st(msg, 512, &runs, &skips, &ms); printf("%s: runs %d skips %d | %s\n", what, runs, skips, msg); };
    c->OMSetRenderTargets(1, &rt, 0); set(col, w, h, p); go("no depth bound"); int bad = runs != 0 || skips != 1;
    c->OMSetRenderTargets(1, &rt, ds); set(col, w / 2, h, p); go("wrong size"); bad |= runs != 0 || skips != 2; set(col, w, h, p);
    go("real"); bad |= runs != 1;
    ID3D11RenderTargetView* grt; ID3D11DepthStencilView* gds; c->OMGetRenderTargets(1, &grt, &gds); D3D11_VIEWPORT gv; UINT k = 1; c->RSGetViewports(&k, &gv); D3D11_PRIMITIVE_TOPOLOGY gt; c->IAGetPrimitiveTopology(&gt); ID3D11VertexShader* gvs; c->VSGetShader(&gvs, 0, 0); ID3D11PixelShader* gps; c->PSGetShader(&gps, 0, 0);
    ID3D11BlendState* gb; float gf[4]; UINT gm, gr; c->OMGetBlendState(&gb, gf, &gm); ID3D11DepthStencilState* gd; c->OMGetDepthStencilState(&gd, &gr); ID3D11ShaderResourceView* gs[3]; c->PSGetShaderResources(0, 3, gs);
    bool back = grt == rt && gds == ds && !memcmp(&gv, &odd, sizeof odd) && gt == D3D11_PRIMITIVE_TOPOLOGY_TRIANGLESTRIP && gvs == vs && gps == ps && !gb && !memcmp(gf, bf, 16) && gm == 0xF0F0 && gd == dss && gr == 7 && !gs[0] && !gs[1] && !gs[2]; printf("settings put back: %s\n", back ? "PASS" : "FAIL"); bad |= !back;
    t.Format = DXGI_FORMAT_R8G8B8A8_TYPELESS; t.Usage = D3D11_USAGE_STAGING; t.BindFlags = 0; t.CPUAccessFlags = D3D11_CPU_ACCESS_READ; ID3D11Texture2D* rd; d->CreateTexture2D(&t, 0, &rd); c->CopyResource(rd, col); D3D11_MAPPED_SUBRESOURCE mp; c->Map(rd, 0, D3D11_MAP_READ, 0, &mp);
    f = fopen(a[3], "wb"); for (int y = 0; y < h; y++) fwrite((char*)mp.pData + y * mp.RowPitch, 1, w * 4, f); fclose(f); c->Unmap(rd, 0);
    for (int i = 0; i < 400; i++) { ((void(__stdcall*)(int))ev)(1); c->Flush(); if (i % 20 == 0) Sleep(1); } st(msg, 512, &runs, &skips, &ms); printf("after 400 more: runs %d, %.2f ms of graphics card time each, device removed 0x%X\n", runs, ms, (unsigned)d->GetDeviceRemovedReason()); bad |= runs != 401;
    if (dbg) { ID3D11InfoQueue* q; d->QueryInterface(&q); UINT64 cnt = q->GetNumStoredMessages(), show = 0; for (UINT64 i = 0; i < cnt; i++) { SIZE_T l = 0; q->GetMessage(i, 0, &l); auto* M = (D3D11_MESSAGE*)malloc(l); q->GetMessage(i, M, &l); if (M->Severity <= D3D11_MESSAGE_SEVERITY_WARNING && show++ < 8) printf("  driver: %.300s\n", M->pDescription); } printf("driver complaints: %llu\n", show); }
    printf(bad ? "RESULT FAIL\n" : "RESULT PASS\n"); return bad;
}
