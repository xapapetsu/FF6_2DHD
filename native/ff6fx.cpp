// Runs the passes in fx.hlsl on the game's Direct3D 11 device. The game calls Event() on its drawing thread.
// It only uses the picture that is being drawn to at that moment, and puts every setting it touches back afterwards.
#define NOMINMAX
#include <d3d11.h>
#include <stdio.h>
#include <string.h>
#include "vs.h"
#include "bright.h"
#include "blurx.h"
#include "blury.h"
#include "final.h"
#define API extern "C" __declspec(dllexport)
template <class T> static void Drop(T*& p) { if (p) { p->Release(); p = nullptr; } }

struct Params { float v[28]; };
static SRWLOCK gLock = SRWLOCK_INIT; static Params gIn; static int gW, gH; static void* gExpect; static char gMsg[512] = "never called"; static int gRuns, gSkips; static float gMs = -1;
static ID3D11Device* dev; static ID3D11VertexShader* vs; static ID3D11PixelShader *psB, *psX, *psY, *psF; static ID3D11Buffer* cb; static ID3D11SamplerState *lin, *pt;
static ID3D11RasterizerState* rs; static ID3D11BlendState* bs; static ID3D11DepthStencilState* ds;
static ID3D11Texture2D *copyC, *copyD, *q1, *q2; static ID3D11ShaderResourceView *sC, *sD, *s1, *s2; static ID3D11RenderTargetView *r1, *r2, *rOut; static ID3D11Texture2D* outFor;
static D3D11_TEXTURE2D_DESC haveC, haveD; static ID3D11Query *qd, *qa, *qb; static bool timing;

static void Say(const char* f, ...) { va_list a; va_start(a, f); AcquireSRWLockExclusive(&gLock); vsnprintf(gMsg, sizeof gMsg, f, a); ReleaseSRWLockExclusive(&gLock); va_end(a); }
static DXGI_FORMAT ColorView(DXGI_FORMAT f)
{
    switch (f) { case DXGI_FORMAT_R8G8B8A8_TYPELESS: return DXGI_FORMAT_R8G8B8A8_UNORM; case DXGI_FORMAT_B8G8R8A8_TYPELESS: return DXGI_FORMAT_B8G8R8A8_UNORM;
        case DXGI_FORMAT_R16G16B16A16_TYPELESS: return DXGI_FORMAT_R16G16B16A16_FLOAT; case DXGI_FORMAT_R10G10B10A2_TYPELESS: return DXGI_FORMAT_R10G10B10A2_UNORM; default: return f; }
}
static bool DepthView(DXGI_FORMAT f, DXGI_FORMAT& typeless, DXGI_FORMAT& view)
{
    switch (f)
    {
        case DXGI_FORMAT_R24G8_TYPELESS: case DXGI_FORMAT_D24_UNORM_S8_UINT: typeless = DXGI_FORMAT_R24G8_TYPELESS; view = DXGI_FORMAT_R24_UNORM_X8_TYPELESS; return true;
        case DXGI_FORMAT_R32G8X24_TYPELESS: case DXGI_FORMAT_D32_FLOAT_S8X24_UINT: typeless = DXGI_FORMAT_R32G8X24_TYPELESS; view = DXGI_FORMAT_R32_FLOAT_X8X24_TYPELESS; return true;
        case DXGI_FORMAT_R32_TYPELESS: case DXGI_FORMAT_D32_FLOAT: typeless = DXGI_FORMAT_R32_TYPELESS; view = DXGI_FORMAT_R32_FLOAT; return true;
        case DXGI_FORMAT_R16_TYPELESS: case DXGI_FORMAT_D16_UNORM: typeless = DXGI_FORMAT_R16_TYPELESS; view = DXGI_FORMAT_R16_UNORM; return true;
        default: return false;
    }
}
static void DropSized() { Drop(sC); Drop(sD); Drop(s1); Drop(s2); Drop(r1); Drop(r2); Drop(rOut); Drop(copyC); Drop(copyD); Drop(q1); Drop(q2); outFor = nullptr; memset(&haveC, 0, sizeof haveC); memset(&haveD, 0, sizeof haveD); }
static void WorldGone();
static void DropAll() { WorldGone(); DropSized(); Drop(vs); Drop(psB); Drop(psX); Drop(psY); Drop(psF); Drop(cb); Drop(lin); Drop(pt); Drop(rs); Drop(bs); Drop(ds); Drop(qd); Drop(qa); Drop(qb); Drop(dev); timing = false; }

static bool Fixed(ID3D11Device* d)
{
    if (dev == d) return true;
    DropAll(); HRESULT h = 0; dev = d; dev->AddRef();
    h |= d->CreateVertexShader(g_vs, sizeof g_vs, 0, &vs); h |= d->CreatePixelShader(g_bright, sizeof g_bright, 0, &psB); h |= d->CreatePixelShader(g_blurx, sizeof g_blurx, 0, &psX);
    h |= d->CreatePixelShader(g_blury, sizeof g_blury, 0, &psY); h |= d->CreatePixelShader(g_final, sizeof g_final, 0, &psF);
    D3D11_BUFFER_DESC b = { sizeof(Params), D3D11_USAGE_DEFAULT, D3D11_BIND_CONSTANT_BUFFER, 0, 0, 0 }; h |= d->CreateBuffer(&b, 0, &cb);
    D3D11_SAMPLER_DESC s = {}; s.AddressU = s.AddressV = s.AddressW = D3D11_TEXTURE_ADDRESS_CLAMP; s.ComparisonFunc = D3D11_COMPARISON_NEVER; s.MaxLOD = D3D11_FLOAT32_MAX;
    s.Filter = D3D11_FILTER_MIN_MAG_MIP_LINEAR; h |= d->CreateSamplerState(&s, &lin); s.Filter = D3D11_FILTER_MIN_MAG_MIP_POINT; h |= d->CreateSamplerState(&s, &pt);
    D3D11_RASTERIZER_DESC r = {}; r.FillMode = D3D11_FILL_SOLID; r.CullMode = D3D11_CULL_NONE; r.DepthClipEnable = TRUE; h |= d->CreateRasterizerState(&r, &rs);
    D3D11_BLEND_DESC bl = {}; bl.RenderTarget[0].RenderTargetWriteMask = 7; bl.RenderTarget[0].SrcBlend = bl.RenderTarget[0].SrcBlendAlpha = D3D11_BLEND_ONE; bl.RenderTarget[0].DestBlend = bl.RenderTarget[0].DestBlendAlpha = D3D11_BLEND_ZERO;
    bl.RenderTarget[0].BlendOp = bl.RenderTarget[0].BlendOpAlpha = D3D11_BLEND_OP_ADD; h |= d->CreateBlendState(&bl, &bs);
    D3D11_DEPTH_STENCIL_DESC de = {}; de.DepthFunc = D3D11_COMPARISON_ALWAYS; h |= d->CreateDepthStencilState(&de, &ds);
    if (FAILED(h)) { Say("could not create shaders: 0x%08X", (unsigned)h); DropAll(); return false; }
    D3D11_QUERY_DESC q = { D3D11_QUERY_TIMESTAMP_DISJOINT, 0 }; d->CreateQuery(&q, &qd); q.Query = D3D11_QUERY_TIMESTAMP; d->CreateQuery(&q, &qa); d->CreateQuery(&q, &qb); return true;
}
static bool Sized(const D3D11_TEXTURE2D_DESC& c, const D3D11_TEXTURE2D_DESC& z, ID3D11Texture2D* target)
{
    bool same = haveC.Width == c.Width && haveC.Height == c.Height && haveC.Format == c.Format && haveD.Format == z.Format && haveD.Width == z.Width;
    if (!same)
    {
        DropSized(); DXGI_FORMAT tl, dv; if (!DepthView(z.Format, tl, dv)) { Say("unknown depth format %d", z.Format); return false; }
        HRESULT h = 0; D3D11_TEXTURE2D_DESC t = c; t.MipLevels = 1; t.ArraySize = 1; t.Usage = D3D11_USAGE_DEFAULT; t.CPUAccessFlags = 0; t.MiscFlags = 0; t.BindFlags = D3D11_BIND_SHADER_RESOURCE; h |= dev->CreateTexture2D(&t, 0, &copyC);
        D3D11_TEXTURE2D_DESC u = z; u.Format = tl; u.MipLevels = 1; u.ArraySize = 1; u.Usage = D3D11_USAGE_DEFAULT; u.CPUAccessFlags = 0; u.MiscFlags = 0; u.BindFlags = D3D11_BIND_SHADER_RESOURCE; h |= dev->CreateTexture2D(&u, 0, &copyD);
        t.Width = (c.Width + 3) / 4; t.Height = (c.Height + 3) / 4; t.Format = DXGI_FORMAT_R8G8B8A8_UNORM; t.BindFlags |= D3D11_BIND_RENDER_TARGET; h |= dev->CreateTexture2D(&t, 0, &q1); h |= dev->CreateTexture2D(&t, 0, &q2);
        if (FAILED(h)) { Say("could not create textures: 0x%08X", (unsigned)h); DropSized(); return false; }
        D3D11_SHADER_RESOURCE_VIEW_DESC v = {}; v.ViewDimension = D3D11_SRV_DIMENSION_TEXTURE2D; v.Texture2D.MipLevels = 1; v.Format = ColorView(c.Format); h |= dev->CreateShaderResourceView(copyC, &v, &sC); v.Format = dv; h |= dev->CreateShaderResourceView(copyD, &v, &sD);
        h |= dev->CreateShaderResourceView(q1, 0, &s1); h |= dev->CreateShaderResourceView(q2, 0, &s2); h |= dev->CreateRenderTargetView(q1, 0, &r1); h |= dev->CreateRenderTargetView(q2, 0, &r2);
        if (FAILED(h)) { Say("could not create views: 0x%08X", (unsigned)h); DropSized(); return false; }
        haveC = c; haveD = z;
    }
    return true;
}

static void WorldEvent(int id);
static void __stdcall Event(int id)
{
    if (id > 1) { WorldEvent(id); return; }
    AcquireSRWLockShared(&gLock); Params in = gIn; int w = gW, h = gH; void* expect = gExpect; ReleaseSRWLockShared(&gLock);
    static ID3D11DeviceContext* known; ID3D11DeviceContext* ctx = nullptr;
    // The device comes from the texture the game handed over the first time; after that it is remembered.
    if (!dev) { if (!expect) { Say("no picture handed over"); gSkips++; return; } ID3D11Device* d = nullptr; ((ID3D11Resource*)expect)->GetDevice(&d); bool ok = d && Fixed(d); if (d) d->Release(); if (!ok) { gSkips++; return; } }
    dev->GetImmediateContext(&ctx); (void)known;
    ID3D11RenderTargetView* rt[8] = {}; ID3D11DepthStencilView* dsv = nullptr; ctx->OMGetRenderTargets(8, rt, &dsv);
    ID3D11Texture2D *col = nullptr, *dep = nullptr; { ID3D11Resource* r = nullptr; if (rt[0]) { rt[0]->GetResource(&r); r->QueryInterface(&col); Drop(r); } if (dsv) { dsv->GetResource(&r); r->QueryInterface(&dep); Drop(r); } }
    D3D11_TEXTURE2D_DESC c = {}, z = {}; if (col) col->GetDesc(&c); if (dep) dep->GetDesc(&z);
    bool ok = col && dep && (int)c.Width == w && (int)c.Height == h && z.Width == c.Width && z.Height == c.Height && c.SampleDesc.Count == 1 && z.SampleDesc.Count == 1;
    if (!ok) { gSkips++; Say("wrong target: colour %ux%u format %d samples %u, depth %ux%u format %d samples %u, wanted %dx%d", c.Width, c.Height, c.Format, c.SampleDesc.Count, z.Width, z.Height, z.Format, z.SampleDesc.Count, w, h); }
    else if (!Sized(c, z, col)) gSkips++;
    else
    {
        // remember everything the passes change
        D3D11_VIEWPORT vp[16]; UINT nv = 16; ctx->RSGetViewports(&nv, vp); ID3D11RasterizerState* oRs; ctx->RSGetState(&oRs); ID3D11BlendState* oBs; float bf[4]; UINT sm; ctx->OMGetBlendState(&oBs, bf, &sm);
        ID3D11DepthStencilState* oDs; UINT sr; ctx->OMGetDepthStencilState(&oDs, &sr); ID3D11InputLayout* oIl; ctx->IAGetInputLayout(&oIl); D3D11_PRIMITIVE_TOPOLOGY oTp; ctx->IAGetPrimitiveTopology(&oTp);
        ID3D11VertexShader* oVs; ctx->VSGetShader(&oVs, 0, 0); ID3D11PixelShader* oPs; ctx->PSGetShader(&oPs, 0, 0); ID3D11GeometryShader* oGs; ctx->GSGetShader(&oGs, 0, 0); ID3D11HullShader* oHs; ctx->HSGetShader(&oHs, 0, 0); ID3D11DomainShader* oDo; ctx->DSGetShader(&oDo, 0, 0);
        ID3D11ShaderResourceView* oSr[3]; ctx->PSGetShaderResources(0, 3, oSr); ID3D11SamplerState* oSa[2]; ctx->PSGetSamplers(0, 2, oSa); ID3D11Buffer* oCb; ctx->PSGetConstantBuffers(0, 1, &oCb);

        bool time = qd && qa && qb && !timing; if (time) { ctx->Begin(qd); ctx->End(qa); }
        ID3D11ShaderResourceView* none[3] = {}; float zero[4] = {};
        in.v[0] = 1.f / w; in.v[1] = 1.f / h; in.v[2] = (float)w; in.v[3] = (float)h; ctx->UpdateSubresource(cb, 0, 0, &in, 0, 0);
        ctx->OMSetRenderTargets(0, 0, 0); ctx->CopySubresourceRegion(copyC, 0, 0, 0, 0, col, 0, 0); ctx->CopySubresourceRegion(copyD, 0, 0, 0, 0, dep, 0, 0);
        ctx->IASetInputLayout(0); ctx->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST); ctx->VSSetShader(vs, 0, 0); ctx->GSSetShader(0, 0, 0); ctx->HSSetShader(0, 0, 0); ctx->DSSetShader(0, 0, 0);
        ctx->RSSetState(rs); ctx->OMSetBlendState(bs, zero, ~0u); ctx->OMSetDepthStencilState(ds, 0); ID3D11SamplerState* sa[2] = { lin, pt }; ctx->PSSetSamplers(0, 2, sa); ctx->PSSetConstantBuffers(0, 1, &cb);
        auto pass = [&](ID3D11PixelShader* ps, ID3D11RenderTargetView* to, float pw, float ph, ID3D11ShaderResourceView* a, ID3D11ShaderResourceView* b, ID3D11ShaderResourceView* d)
        {
            ctx->PSSetShaderResources(0, 3, none); ctx->OMSetRenderTargets(1, &to, 0); D3D11_VIEWPORT v = { 0, 0, pw, ph, 0, 1 }; ctx->RSSetViewports(1, &v);
            ID3D11ShaderResourceView* s[3] = { a, b, d }; ctx->PSSetShaderResources(0, 3, s); ctx->PSSetShader(ps, 0, 0); ctx->Draw(3, 0);
        };
        float hw = (float)((w + 3) / 4), hh = (float)((h + 3) / 4);
        pass(psB, r1, hw, hh, sC, 0, 0); pass(psX, r2, hw, hh, s1, 0, 0); pass(psY, r1, hw, hh, s2, 0, 0); pass(psF, rt[0], (float)w, (float)h, sC, sD, s1);
        if (time) { ctx->End(qb); ctx->End(qd); timing = true; }
        else if (timing) { D3D11_QUERY_DATA_TIMESTAMP_DISJOINT dj; UINT64 a, b; if (ctx->GetData(qd, &dj, sizeof dj, D3D11_ASYNC_GETDATA_DONOTFLUSH) == S_OK && ctx->GetData(qa, &a, 8, 0) == S_OK && ctx->GetData(qb, &b, 8, 0) == S_OK) { if (!dj.Disjoint) gMs = (float)((b - a) * 1000.0 / dj.Frequency); timing = false; } }

        // put everything back
        ctx->PSSetShaderResources(0, 3, none); ctx->OMSetRenderTargets(8, rt, dsv); ctx->RSSetViewports(nv, vp); ctx->RSSetState(oRs); ctx->OMSetBlendState(oBs, bf, sm); ctx->OMSetDepthStencilState(oDs, sr); ctx->IASetInputLayout(oIl); ctx->IASetPrimitiveTopology(oTp);
        ctx->VSSetShader(oVs, 0, 0); ctx->PSSetShader(oPs, 0, 0); ctx->GSSetShader(oGs, 0, 0); ctx->HSSetShader(oHs, 0, 0); ctx->DSSetShader(oDo, 0, 0); ctx->PSSetShaderResources(0, 3, oSr); ctx->PSSetSamplers(0, 2, oSa); ctx->PSSetConstantBuffers(0, 1, &oCb);
        Drop(oRs); Drop(oBs); Drop(oDs); Drop(oIl); Drop(oVs); Drop(oPs); Drop(oGs); Drop(oHs); Drop(oDo); for (auto& s : oSr) Drop(s); for (auto& s : oSa) Drop(s); Drop(oCb);
        gRuns++; Say("running: colour %ux%u format %d, depth format %d bind %u, same picture as handed over: %s, device level 0x%X, removed 0x%X", c.Width, c.Height, c.Format, z.Format, z.BindFlags, (void*)col == expect ? "yes" : "no", dev->GetFeatureLevel(), (unsigned)dev->GetDeviceRemovedReason());
    }
    for (auto& r : rt) Drop(r); Drop(dsv); Drop(col); Drop(dep); Drop(ctx);
}

#include "world.h"

API void* FxEvent() { return (void*)Event; }
API void FxSet(void* picture, int w, int h, const float* p) { AcquireSRWLockExclusive(&gLock); gExpect = picture; gW = w; gH = h; memcpy(gIn.v + 4, p, 24 * 4); ReleaseSRWLockExclusive(&gLock); }
API void FxStatus(char* text, int size, int* runs, int* skips, float* ms) { AcquireSRWLockShared(&gLock); strncpy_s(text, size, gMsg, _TRUNCATE); *runs = gRuns; *skips = gSkips; *ms = gMs; ReleaseSRWLockShared(&gLock); }
