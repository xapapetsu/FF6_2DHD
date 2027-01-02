// Second half of ff6fx: draws a whole rebuilt map on the game's device. Included by ff6fx.cpp.
// Event 2 runs before the game draws its people: lit cave into our own picture, its depth into the game's, so people pass behind rocks correctly.
// Event 3 runs after them: lights the people, adds haze, glow, lens blur and dust, and writes the finished picture back.
#include "w_vsWorld.h"
#include "w_vsShadow.h"
#include "w_vsFull.h"
#include "w_psWorld.h"
#include "w_psNothing.h"
#include "w_psJoin.h"
#include "w_psHot.h"
#include "w_psDown.h"
#include "w_psBlurX.h"
#include "w_psBlurY.h"
#include "w_psLast.h"
#include "w_psHalf.h"
#include "w_vsDepth.h"
#include "w_vsRing.h"
#include "w_psRing.h"
#include "w_psRingDepth.h"
#include "w_vsIce.h"
#include "w_psIceSkin.h"
#include "w_psIceDeep.h"
#include "w_psFrozen.h"
#include "d_vsWorld.h"
#include "d_vsShadow.h"
#include "d_vsDepth.h"
#include "d_psWorld.h"
#include "d_psJoin.h"
#include "d_psLast.h"
#include "b_psWorld.h"
#include "b_psJoin.h"
#include "b_psLast.h"
#include "r_vsWorld.h"
#include "r_psWorld.h"
#include "r_psJoin.h"
#include "r_psLast.h"
#include "p_psWorld.h"
#include "p_psThin.h"
#include "p_psFront.h"
#include "p_psJoin.h"
#include "p_psLast.h"
#include "p_psIceSkin.h"
#include "p_psFrozen.h"
#include <algorithm>
#include <vector>
#include <math.h>
#include <stddef.h>
struct V3 { float x, y, z; };
struct WorldCb { float vp[16], inv[16], eye[4], size[4], count[4], shaftA[4], shaftB[4], lamp[24][4], who[32][4], look[32][4], dust[46][4], live[24][4], moonVp[16], moon[4], skyVp[12][16], sky[12][4], pane[2][4], paneH[4], more[4], lens[4], haze[4], mov[48][4], mood[8], save[2][4], puff[16][4]; };
struct Cell { int from, count; float lo[3], hi[3]; bool sand; };                  // a piece of the map, so that pieces outside the picture can be left out
struct WorldFile { std::vector<unsigned char> verts; std::vector<Cell> cells; int count = 0, ice = 0, lamps = 0; float lamp[24][4] = {}, shaft[8] = {}, moon[4] = {}, skyPower = 0, panes[12] = {}; bool home = false, globe = false; float fight[12] = {}; int cold = 0; float clear = 0, bare = 0, smoke[46][4] = {}, fire[48][4] = {}; ID3D11Buffer* vb = nullptr; ~WorldFile() { if (vb) vb->Release(); } };      // vb: the triangles, if they could already be handed to the graphics card while reading.  fight: see F6W4 below, the first number is 0 for a map; bare: 1 = there are crystals, but no rime on the stones
static WorldFile* wNext[2]; static bool wDrop[2]; static WorldCb wIn[8]; static int wW[8], wH[8], wHide[2] = { 0x5554, 0 }; static float wMove[48][4], wMood[8], wSave[2][4], wPuff[16][4]; static bool wStill[16]; static char wTimes[100] = ""; static volatile int wNews = 0;      // wNews: 1 until a new map was drawn for the first time.  Written by the game's main thread, under gLock
// Two places can be loaded at the same time: the map (0) and the battlefield (1). The map waits while a fight goes on.
struct Place { std::vector<Cell> cells; int count = 0, ice = 0, lamps = 0, hidden = -1; unsigned stale = ~0u; bool moving = false; int live = 0; float mov[48][4] = {}, slid[6] = {}; int step = 0; float lamp[24][4] = {}, shaft[8] = {}, moon[4] = {}, skyPower = 0, panes[12] = {}, fight[12] = {}; int cold = 0; float clear = 0, bare = 0, smoke[46][4] = {}, fire[48][4] = {}; bool home = false, shade = false, globe = false; float mid[4] = {}; ID3D11Texture2D *moonT = nullptr, *skyT = nullptr, *cube = nullptr; ID3D11Texture2D *moonT2 = nullptr, *skyT2 = nullptr; ID3D11ShaderResourceView *moonS = nullptr, *skyS = nullptr, *cubeS = nullptr, *moonS2 = nullptr, *skyS2 = nullptr; ID3D11Buffer* vb = nullptr; float moonVp[16] = {}, skyVp[12][16] = {}, sky[12][4] = {}; };
static Place wPlace[2], *at = wPlace; static bool Port() { return at->skyPower > 0 && at->bare > 2.0005f; }      // a harbour town, see port_scene.py
static int Dry() { return at->skyPower <= 0 ? 0 : at->fight[0] > 0 ? at->fight[2] < 0 ? 2 : 0 : at->panes[3] < -1.5f ? 3 : at->panes[3] < -.5f; } static int Look() { return Port() ? 4 : Dry(); }      // 1: a desert, see castle_scene.py, 2: dunes as a battlefield, see battle_dunes.py, 3: an open desert that goes on for ever, see ride_scene.py
static WorldCb wc; static bool wReady, wDrawn;   // drawing thread only
static ID3D11Buffer *wCb, *wCb2; static ID3D11InputLayout* wIl; static ID3D11VertexShader *wvW[5], *wvS[2], *wvF, *wvD[2], *wvI, *wvR; static ID3D11PixelShader *wpTh, *wpFr, *wpI[2], *wpT, *wpZ[2], *wpW[5], *wpN, *wpJ[5], *wpH, *wpD, *wpX, *wpY, *wpL[5], *wpM, *wpR, *wpRd;      // more than one of a kind: the second one is for the desert, the third for its battlefield, the fourth for the ride through it, the fifth for a harbour, see Look()
static ID3D11SamplerState* wCmp; static ID3D11RasterizerState *wRs, *wRsPart, *wRsShade; static ID3D11DepthStencilState *wFar, *wNear, *wSame, *wFree; static ID3D11BlendState *wBs, *wBsSum, *wBsOver;
struct Pic { ID3D11Texture2D* t = nullptr; ID3D11ShaderResourceView* s = nullptr; ID3D11RenderTargetView* r = nullptr; int w = 0, h = 0; void Free() { Drop(t); Drop(s); Drop(r); } };
static Pic pMs, pFront, pHdr, pJoin, pA, pA2, pB, pB2, pSpr, pDep, pHalf, pIceM[2], pIce[3], pThick; static ID3D11Texture2D* wMsD; static ID3D11DepthStencilView* wMsDv; static int wSw, wSh; static DXGI_FORMAT wCf, wDf;

struct Keep                                                             // remembers the game's settings, and puts them back when it goes out of scope
{
    ID3D11DeviceContext* c; ID3D11RenderTargetView* rt[8]; ID3D11DepthStencilView* dv; D3D11_VIEWPORT vp[16]; UINT nv = 16; D3D11_RECT cut[16]; UINT nc = 16; ID3D11RasterizerState* rs_; ID3D11BlendState* bs_; float bf[4]; UINT sm; ID3D11DepthStencilState* ds_; UINT sr; ID3D11InputLayout* il; D3D11_PRIMITIVE_TOPOLOGY tp;
    ID3D11VertexShader* v; ID3D11PixelShader* p; ID3D11GeometryShader* g; ID3D11HullShader* h; ID3D11DomainShader* d; ID3D11ShaderResourceView* sv[9]; ID3D11SamplerState* sa[3]; ID3D11Buffer *cp[2], *cv[2], *vb; UINT st, of;
    Keep(ID3D11DeviceContext* x) : c(x)
    {
        c->OMGetRenderTargets(8, rt, &dv); c->RSGetViewports(&nv, vp); c->RSGetScissorRects(&nc, cut); c->RSGetState(&rs_); c->OMGetBlendState(&bs_, bf, &sm); c->OMGetDepthStencilState(&ds_, &sr); c->IAGetInputLayout(&il); c->IAGetPrimitiveTopology(&tp); c->VSGetShader(&v, 0, 0); c->PSGetShader(&p, 0, 0); c->GSGetShader(&g, 0, 0); c->HSGetShader(&h, 0, 0); c->DSGetShader(&d, 0, 0);
        c->PSGetShaderResources(0, 9, sv); c->PSGetSamplers(0, 3, sa); c->PSGetConstantBuffers(0, 2, cp); c->VSGetConstantBuffers(0, 2, cv); c->IAGetVertexBuffers(0, 1, &vb, &st, &of);
    }
    ~Keep()
    {
        ID3D11ShaderResourceView* none[9] = {}; c->PSSetShaderResources(0, 9, none); c->OMSetRenderTargets(8, rt, dv); c->RSSetViewports(nv, vp); c->RSSetScissorRects(nc, cut); c->RSSetState(rs_); c->OMSetBlendState(bs_, bf, sm); c->OMSetDepthStencilState(ds_, sr); c->IASetInputLayout(il); c->IASetPrimitiveTopology(tp); c->VSSetShader(v, 0, 0); c->PSSetShader(p, 0, 0); c->GSSetShader(g, 0, 0); c->HSSetShader(h, 0, 0); c->DSSetShader(d, 0, 0);
        c->PSSetShaderResources(0, 9, sv); c->PSSetSamplers(0, 3, sa); c->PSSetConstantBuffers(0, 2, cp); c->VSSetConstantBuffers(0, 2, cv); c->IASetVertexBuffers(0, 1, &vb, &st, &of);
        for (auto& x : rt) Drop(x); Drop(dv); Drop(rs_); Drop(bs_); Drop(ds_); Drop(il); Drop(v); Drop(p); Drop(g); Drop(h); Drop(d); for (auto& x : sv) Drop(x); for (auto& x : sa) Drop(x); for (auto& x : cp) Drop(x); for (auto& x : cv) Drop(x); Drop(vb);
    }
};

static HRESULT Make(Pic& p, int w, int h, DXGI_FORMAT f, DXGI_FORMAT view, bool target, UINT samples = 1)
{
    p.Free(); p.w = w; p.h = h; D3D11_TEXTURE2D_DESC t = { (UINT)w, (UINT)h, 1, 1, f, { samples, 0 }, D3D11_USAGE_DEFAULT, (UINT)(samples > 1 ? 0 : D3D11_BIND_SHADER_RESOURCE) | (target ? D3D11_BIND_RENDER_TARGET : 0), 0, 0 }; HRESULT r = dev->CreateTexture2D(&t, 0, &p.t); if (FAILED(r)) return r;
    if (samples == 1) { D3D11_SHADER_RESOURCE_VIEW_DESC v = {}; v.Format = view; v.ViewDimension = D3D11_SRV_DIMENSION_TEXTURE2D; v.Texture2D.MipLevels = 1; r |= dev->CreateShaderResourceView(p.t, &v, &p.s); }
    if (target) r |= dev->CreateRenderTargetView(p.t, 0, &p.r); return r;
}
static void WorldSmall() { for (Pic* p : { &pMs, &pFront, &pHdr, &pJoin, &pA, &pA2, &pB, &pB2, &pSpr, &pDep, &pHalf, &pIceM[0], &pIceM[1], &pIce[0], &pIce[1], &pIce[2], &pThick }) p->Free(); Drop(wMsD); Drop(wMsDv); wSw = wSh = 0; }
static void Empty(Place& p) { p.stale = ~0u; p.moving = false; p.step = 0; memset(p.slid, 0, sizeof p.slid); memset(p.mov, 0, sizeof p.mov); Drop(p.moonT2); Drop(p.moonS2); Drop(p.skyT2); Drop(p.skyS2); Drop(p.vb); Drop(p.moonT); Drop(p.moonS); Drop(p.skyT); Drop(p.skyS); Drop(p.cube); Drop(p.cubeS); p.count = 0; p.shade = false; }
static void SnowGone(); static void WorldGone() { SnowGone(); WorldSmall(); for (auto& p : wPlace) Empty(p); Drop(wCb); Drop(wCb2); Drop(wIl); for (int i = 0; i < 2; i++) { Drop(wvS[i]); Drop(wvD[i]); Drop(wpI[i]); Drop(wpZ[i]); } for (int i = 0; i < 5; i++) { Drop(wvW[i]); Drop(wpW[i]); Drop(wpJ[i]); Drop(wpL[i]); } Drop(wvF); Drop(wvI); Drop(wvR); for (auto p : { &wpR, &wpRd, &wpT, &wpN, &wpH, &wpD, &wpX, &wpY, &wpM, &wpTh, &wpFr }) Drop(*p); Drop(wCmp); Drop(wRs); Drop(wRsPart); Drop(wRsShade); Drop(wFar); Drop(wNear); Drop(wSame); Drop(wFree); Drop(wBs); Drop(wBsSum); Drop(wBsOver); wReady = wDrawn = false; }

static bool WorldFixed()
{
    if (wReady) return true; HRESULT h = 0;
    #define VS(n, to) h |= dev->CreateVertexShader(n, sizeof n, 0, &to)
    VS(w_vsWorld, wvW[0]); VS(w_vsShadow, wvS[0]); VS(w_vsDepth, wvD[0]); VS(d_vsWorld, wvW[1]); VS(d_vsWorld, wvW[2]); VS(r_vsWorld, wvW[3]); VS(w_vsWorld, wvW[4]); VS(d_vsShadow, wvS[1]); VS(d_vsDepth, wvD[1]); h |= dev->CreateVertexShader(w_vsFull, sizeof w_vsFull, 0, &wvF); h |= dev->CreateVertexShader(w_vsIce, sizeof w_vsIce, 0, &wvI); h |= dev->CreateVertexShader(w_vsRing, sizeof w_vsRing, 0, &wvR);
#define PS(n, to) h |= dev->CreatePixelShader(n, sizeof n, 0, &to)
    PS(d_psWorld, wpW[1]); PS(d_psJoin, wpJ[1]); PS(d_psLast, wpL[1]); PS(b_psWorld, wpW[2]); PS(b_psJoin, wpJ[2]); PS(b_psLast, wpL[2]); PS(r_psWorld, wpW[3]); PS(r_psJoin, wpJ[3]); PS(r_psLast, wpL[3]); PS(p_psWorld, wpW[4]); PS(p_psThin, wpTh); PS(p_psFront, wpFr); PS(p_psJoin, wpJ[4]); PS(p_psLast, wpL[4]); PS(p_psIceSkin, wpI[1]); PS(p_psFrozen, wpZ[1]); PS(w_psWorld, wpW[0]); PS(w_psNothing, wpN); PS(w_psJoin, wpJ[0]); PS(w_psHot, wpH); PS(w_psDown, wpD); PS(w_psBlurX, wpX); PS(w_psBlurY, wpY); PS(w_psLast, wpL[0]); PS(w_psHalf, wpM); PS(w_psIceSkin, wpI[0]); PS(w_psIceDeep, wpT); PS(w_psFrozen, wpZ[0]); PS(w_psRing, wpR); PS(w_psRingDepth, wpRd);
    D3D11_INPUT_ELEMENT_DESC e[3] = { { "POSITION", 0, DXGI_FORMAT_R32G32B32_FLOAT, 0, 0 }, { "NORMAL", 0, DXGI_FORMAT_R8G8B8A8_SNORM, 0, 12 }, { "COLOR", 0, DXGI_FORMAT_R8G8B8A8_UNORM, 0, 16 } }; h |= dev->CreateInputLayout(e, 3, w_vsWorld, sizeof w_vsWorld, &wIl);
    D3D11_BUFFER_DESC b = { sizeof(WorldCb), D3D11_USAGE_DEFAULT, D3D11_BIND_CONSTANT_BUFFER, 0, 0, 0 }; h |= dev->CreateBuffer(&b, 0, &wCb); b.ByteWidth = 64; h |= dev->CreateBuffer(&b, 0, &wCb2);
    D3D11_SAMPLER_DESC s = {}; s.AddressU = s.AddressV = s.AddressW = D3D11_TEXTURE_ADDRESS_CLAMP; s.Filter = D3D11_FILTER_COMPARISON_MIN_MAG_LINEAR_MIP_POINT; s.ComparisonFunc = D3D11_COMPARISON_LESS_EQUAL; s.MaxLOD = D3D11_FLOAT32_MAX; h |= dev->CreateSamplerState(&s, &wCmp);
    D3D11_RASTERIZER_DESC r = {}; r.FillMode = D3D11_FILL_SOLID; r.CullMode = D3D11_CULL_NONE; r.DepthClipEnable = TRUE; r.MultisampleEnable = TRUE; h |= dev->CreateRasterizerState(&r, &wRs); r.ScissorEnable = TRUE; h |= dev->CreateRasterizerState(&r, &wRsPart); r.ScissorEnable = FALSE; r.DepthBias = 8; r.SlopeScaledDepthBias = 1.5f; h |= dev->CreateRasterizerState(&r, &wRsShade);
    D3D11_DEPTH_STENCIL_DESC d = {}; d.DepthEnable = TRUE; d.DepthWriteMask = D3D11_DEPTH_WRITE_MASK_ALL; d.DepthFunc = D3D11_COMPARISON_GREATER_EQUAL; h |= dev->CreateDepthStencilState(&d, &wFar); d.DepthFunc = D3D11_COMPARISON_LESS_EQUAL; h |= dev->CreateDepthStencilState(&d, &wNear); d.DepthFunc = D3D11_COMPARISON_EQUAL; d.DepthWriteMask = D3D11_DEPTH_WRITE_MASK_ZERO; h |= dev->CreateDepthStencilState(&d, &wSame); d.DepthEnable = FALSE; h |= dev->CreateDepthStencilState(&d, &wFree);
    D3D11_BLEND_DESC bl = {}; bl.RenderTarget[0].RenderTargetWriteMask = 15; bl.RenderTarget[0].SrcBlend = bl.RenderTarget[0].SrcBlendAlpha = D3D11_BLEND_ONE; bl.RenderTarget[0].DestBlend = bl.RenderTarget[0].DestBlendAlpha = D3D11_BLEND_ZERO; bl.RenderTarget[0].BlendOp = bl.RenderTarget[0].BlendOpAlpha = D3D11_BLEND_OP_ADD; h |= dev->CreateBlendState(&bl, &wBs); bl.RenderTarget[0].BlendEnable = TRUE; bl.RenderTarget[0].DestBlend = bl.RenderTarget[0].DestBlendAlpha = D3D11_BLEND_ONE; h |= dev->CreateBlendState(&bl, &wBsSum); bl.RenderTarget[0].DestBlend = bl.RenderTarget[0].DestBlendAlpha = D3D11_BLEND_INV_SRC_ALPHA; h |= dev->CreateBlendState(&bl, &wBsOver);
    if (FAILED(h)) { Say("world: could not create shaders 0x%08X", (unsigned)h); WorldGone(); return false; } return wReady = true;
}
static bool WorldSized(const D3D11_TEXTURE2D_DESC& c, const D3D11_TEXTURE2D_DESC& z)
{
    if (wSw == (int)c.Width && wSh == (int)c.Height && wCf == c.Format && wDf == z.Format) return true;
    WorldSmall(); int w = c.Width, h = c.Height; DXGI_FORMAT tl, dv; if (!DepthView(z.Format, tl, dv)) { Say("world: unknown depth format %d", z.Format); return false; } const DXGI_FORMAT F = DXGI_FORMAT_R16G16B16A16_FLOAT; HRESULT r = 0;
    r |= Make(pMs, w, h, F, F, true, 4); r |= Make(pHdr, w, h, F, F, true); r |= Make(pJoin, w, h, F, F, true); r |= Make(pHalf, w / 2, h / 2, F, F, true); r |= Make(pA, w / 4, h / 4, F, F, true); r |= Make(pA2, w / 4, h / 4, F, F, true); r |= Make(pB, w / 16, h / 16, F, F, true); r |= Make(pB2, w / 16, h / 16, F, F, true);
    r |= Make(pSpr, w, h, c.Format, ColorView(c.Format), false); r |= Make(pDep, w, h, tl, dv, false); D3D11_TEXTURE2D_DESC t = { (UINT)w, (UINT)h, 1, 1, DXGI_FORMAT_D32_FLOAT, { 4, 0 }, D3D11_USAGE_DEFAULT, D3D11_BIND_DEPTH_STENCIL, 0, 0 }; r |= dev->CreateTexture2D(&t, 0, &wMsD); if (wMsD) r |= dev->CreateDepthStencilView(wMsD, 0, &wMsDv);
    if (FAILED(r)) { Say("world: could not create pictures 0x%08X", (unsigned)r); WorldSmall(); return false; } wSw = w; wSh = h; wCf = c.Format; wDf = z.Format; return true;
}

// Ice is drawn after the people: its skin and how it bends what is behind it (with smooth edges), its thickness (all faces added up), then both over the picture in pJoin. The result goes to pHdr, which nobody needs any more by then.
static bool Ice(ID3D11DeviceContext* x, int w, int h)
{
    const DXGI_FORMAT F = DXGI_FORMAT_R16G16B16A16_FLOAT; if (!pThick.t) { HRESULT r = Make(pThick, w, h, DXGI_FORMAT_R32_FLOAT, DXGI_FORMAT_R32_FLOAT, true); for (auto& p : pIceM) r |= Make(p, w, h, F, F, true, 4); for (auto& p : pIce) r |= Make(p, w, h, F, F, true); if (FAILED(r)) { Say("world: no memory for ice 0x%08X", (unsigned)r); pThick.Free(); return false; } }
    ID3D11ShaderResourceView *none[9] = {}, *s[9] = { pDep.s, pJoin.s, nullptr, pSpr.s, nullptr, nullptr, at->cubeS, at->moonS, at->skyS }; float zero[4] = {}; D3D11_VIEWPORT v = { 0, 0, (float)w, (float)h, 0, 1 }; UINT st = 20, of = 0; ID3D11RenderTargetView* to[3] = { pMs.r, pIceM[0].r, pIceM[1].r };
    x->PSSetShaderResources(0, 9, none); x->RSSetViewports(1, &v); x->RSSetState(wRs); x->OMSetDepthStencilState(wFar, 0); x->OMSetRenderTargets(3, to, wMsDv); for (auto t : to) x->ClearRenderTargetView(t, zero); x->ClearDepthStencilView(wMsDv, D3D11_CLEAR_DEPTH, 0, 0); x->PSSetShaderResources(0, 9, s);
    x->IASetInputLayout(wIl); x->IASetVertexBuffers(0, 1, &at->vb, &st, &of); x->VSSetShader(wvI, 0, 0); x->VSSetConstantBuffers(0, 1, &wCb); x->PSSetShader(nullptr, 0, 0); x->OMSetRenderTargets(0, nullptr, wMsDv); x->Draw(at->ice, at->count - at->ice);      // first only where its front lies, so that ice behind ice is never worked out
    x->OMSetDepthStencilState(wSame, 0); x->OMSetRenderTargets(3, to, wMsDv); x->PSSetShader(wpI[Port()], 0, 0); x->Draw(at->ice, at->count - at->ice);
    x->OMSetDepthStencilState(wFree, 0); x->OMSetBlendState(wBsSum, zero, ~0u); x->OMSetRenderTargets(1, &pThick.r, 0); x->ClearRenderTargetView(pThick.r, zero); x->PSSetShader(wpT, 0, 0); x->Draw(at->ice, at->count - at->ice);
    x->OMSetRenderTargets(0, 0, 0); x->ResolveSubresource(pIce[0].t, 0, pMs.t, 0, F); for (int i = 0; i < 2; i++) x->ResolveSubresource(pIce[i + 1].t, 0, pIceM[i].t, 0, F);
    x->OMSetBlendState(wBs, zero, ~0u); x->OMSetDepthStencilState(ds, 0); x->RSSetState(rs); x->IASetInputLayout(0); x->VSSetShader(wvF, 0, 0); return true;
}
static void Mesh(ID3D11DeviceContext* x, ID3D11VertexShader* v, ID3D11PixelShader* p) { UINT st = 20, of = 0; x->IASetInputLayout(wIl); x->IASetVertexBuffers(0, 1, &at->vb, &st, &of); x->VSSetShader(v, 0, 0); x->PSSetShader(p, 0, 0); }
static void Pieces(ID3D11DeviceContext* x, const float* vp, const float* from_, float reach, bool sand = true, int close = 0)      // close: 1 = only the pieces near whoever the camera follows, 2 = only the others.   draws the pieces that can be in the picture, or that a lamp can reach.  sand: with the dunes of an open desert, which throw no shadow of their own (theirs are part of the map file)
{
    int from = 0, count = 0; const float* s = at->slid;                    // s: how far whole pieces of the map have been moved away from where the file has them
    for (auto& c : at->cells)
    {
        bool out = c.sand && !sand; if (close) { bool here = false; for (int k = 0; k < (int)wc.count[1] && !here; k++) here = wc.look[k][3] > 8 && c.lo[0] < wc.who[k][0] + 50 && c.hi[0] > wc.who[k][0] - 50 && c.lo[1] < wc.who[k][1] + 10 && c.hi[1] > wc.who[k][1] - 170; out = here != (close == 1); } if (out) continue; if (vp) { int miss[6] = {}; for (int i = 0; i < 8; i++) { float p[3] = { i & 1 ? c.hi[0] + s[3] : c.lo[0] + s[0], i & 2 ? c.hi[1] + s[4] : c.lo[1] + s[1], i & 4 ? c.hi[2] + s[5] : c.lo[2] + s[2] }, q[4]; for (int r = 0; r < 4; r++) q[r] = vp[r] * p[0] + vp[4 + r] * p[1] + vp[8 + r] * p[2] + vp[12 + r]; miss[0] += q[0] < -q[3]; miss[1] += q[0] > q[3]; miss[2] += q[1] < -q[3]; miss[3] += q[1] > q[3]; miss[4] += q[2] < 0; miss[5] += q[2] > q[3]; } for (int m : miss) out |= m == 8; }
        else { float d2 = 0; for (int i = 0; i < 3; i++) { float g = std::max(std::max(c.lo[i] - from_[i], from_[i] - c.hi[i]), 0.f); d2 += g * g; } out = d2 > reach * reach; }
        if (out) continue; if (from + count == c.from) count += c.count; else { if (count) x->Draw(count, from); from = c.from; count = c.count; }
    }
    if (count) x->Draw(count, from);
}
static bool Shades(ID3D11DeviceContext* x)                             // the rocks never move, so each lamp's shadows are worked out once, and again only when something near the lamp turned, slid, came or went
{
    if (at->shade) return true; const int N = 512; bool begin = !at->cube; if (begin) at->stale = ~0u; int left = wNews && at == wPlace ? 6 : 99; D3D11_TEXTURE2D_DESC t = { N, N, 1, (UINT)at->lamps * 6, DXGI_FORMAT_R16_TYPELESS, { 1, 0 }, D3D11_USAGE_DEFAULT, D3D11_BIND_DEPTH_STENCIL | D3D11_BIND_SHADER_RESOURCE, 0, D3D11_RESOURCE_MISC_TEXTURECUBE };      // a new map is still behind a black picture: so it can take its time, and no picture comes late
    HRESULT h = at->cube ? S_OK : dev->CreateTexture2D(&t, 0, &at->cube); if (FAILED(h)) { Say("world: no memory for shadows 0x%08X", (unsigned)h); return false; }
    D3D11_SHADER_RESOURCE_VIEW_DESC s = {}; s.Format = DXGI_FORMAT_R16_UNORM; s.ViewDimension = D3D11_SRV_DIMENSION_TEXTURECUBEARRAY; s.TextureCubeArray.MipLevels = 1; s.TextureCubeArray.NumCubes = at->lamps; if (!at->cubeS) dev->CreateShaderResourceView(at->cube, &s, &at->cubeS);
    static const V3 F[6] = { { 1,0,0 }, { -1,0,0 }, { 0,1,0 }, { 0,-1,0 }, { 0,0,1 }, { 0,0,-1 } }, U[6] = { { 0,1,0 }, { 0,1,0 }, { 0,0,-1 }, { 0,0,1 }, { 0,1,0 }, { 0,1,0 } }; const float n = at->skyPower > 0 ? 4.6f : 1.6f, f = 320;                                    // outdoors a lantern's own cap and bars throw no shadow
    D3D11_VIEWPORT vp = { 0, 0, (float)N, (float)N, 0, 1 }; x->RSSetViewports(1, &vp); x->RSSetState(wRsShade); x->OMSetDepthStencilState(wNear, 0); x->VSSetConstantBuffers(1, 1, &wCb2);
    for (int i = 0; i < at->lamps && left > 0; i++) if (at->stale >> i & 1) { left--; at->stale &= ~(1u << i); for (int k = 0; k < 6; k++)
    {
        V3 a = F[k], u = U[k], r = { u.y * a.z - u.z * a.y, u.z * a.x - u.x * a.z, u.x * a.y - u.y * a.x }, p = { at->lamp[i][0], at->lamp[i][1], at->lamp[i][2] }; auto dot = [&](V3 q) { return -(q.x * p.x + q.y * p.y + q.z * p.z); }; float q = f / (f - n);
        float m[16] = { r.x, u.x, a.x * q, a.x, r.y, u.y, a.y * q, a.y, r.z, u.z, a.z * q, a.z, dot(r), dot(u), dot(a) * q - n * q, dot(a) }; x->UpdateSubresource(wCb2, 0, 0, m, 0, 0);
        D3D11_DEPTH_STENCIL_VIEW_DESC d = {}; d.Format = DXGI_FORMAT_D16_UNORM; d.ViewDimension = D3D11_DSV_DIMENSION_TEXTURE2DARRAY; d.Texture2DArray.FirstArraySlice = i * 6 + k; d.Texture2DArray.ArraySize = 1; ID3D11DepthStencilView* v = nullptr; dev->CreateDepthStencilView(at->cube, &d, &v);
        x->OMSetRenderTargets(0, 0, v); x->ClearDepthStencilView(v, D3D11_CLEAR_DEPTH, 1, 0); Mesh(x, wvS[Dry() > 0], nullptr); Pieces(x, nullptr, at->lamp[i], at->fight[0] > 0 ? 325.f : 200.f); Drop(v);
    } }
    x->OMSetRenderTargets(0, 0, 0); if (at->lamps < 32) at->stale &= (1u << at->lamps) - 1; return at->shade = !at->stale;
}
// The movable parts have a new place: the lamps near them throw other shadows at once, the sun and the sky once everything has come to rest.  still: a door or a wheel, whose shadow stays as it is.
static void Move(const float (*to)[4], const bool* still)
{
    bool any = false; for (int m = 0; m < 16; m++)
    {
        if (!memcmp(at->mov + m * 3, to + m * 3, 48)) continue; const float* q = to[m * 3 + 2]; bool first = at->mov[m * 3][3] == 0 && (at->step == 0 || (to[m * 3 + 1][3] == 0 && q[0] == 0 && q[1] == 0 && q[2] == 0)); memcpy(at->mov + m * 3, to + m * 3, 48); if (still[m] || first) continue; any = true;
        const float* p = to[m * 3]; if (p[3] > 0 && at->panes[3] > -.5f) for (int i = 0; i < at->lamps; i++) { float a = p[0] - at->lamp[i][0], b = p[1] - at->lamp[i][1], c = p[2] - at->lamp[i][2]; if (a * a + b * b + c * c < 230 * 230) { at->stale |= 1u << i; at->shade = false; } }
    }
    if (any) { memset(at->slid, 0, sizeof at->slid); for (int m = 0; m < 16; m++) { const float *p = to[m * 3], *q = to[m * 3 + 2]; if (p[3] < 1 || p[3] > 98 || p[3] != floorf(p[3])) continue; for (int i = 0; i < 3; i++) { at->slid[i] = std::min(at->slid[i], q[i]); at->slid[3 + i] = std::max(at->slid[3 + i], q[i]); } } }
    if (any) { at->moving = true; if (at->globe) at->live = 13; } else if (at->moving) { at->moving = false; at->step = 0; }
}
// Outdoors: one sharp shadow picture from the moon and twelve coarse ones from all over the sky. They are worked out once, a few in every picture, and again when something has moved; until the new ones are complete the old ones stay.
// Where a whole castle moves (panes[3] < 0) the shadows follow at once: the sun in every picture (one picture later the roofs would already lie in their own shadow), the sky one direction after the other, all of them into the pictures that are in use.
static bool Ride(ID3D11DeviceContext* x); static bool Globe(ID3D11DeviceContext* x);
static bool Open(ID3D11DeviceContext* x)
{
    if (Dry() == 3) return Ride(x); if (at->globe) return Globe(x);
    const bool ready = at->moving && at->panes[3] < -.5f && at->moonT; if (at->step >= 13 && !ready) return true; float lo[3] = { 1e9f, 1e9f, 1e9f }, hi[3] = { -1e9f, -1e9f, -1e9f }; for (auto& c : at->cells) for (int i = 0; i < 3; i++) { lo[i] = std::min(lo[i], c.lo[i]); hi[i] = std::max(hi[i], c.hi[i]); }
    if (at->panes[6] < 0) for (int i = 0; i < 3; i++) { lo[i] = at->shaft[4 + i] + at->panes[6]; hi[i] = at->shaft[4 + i] - at->panes[6]; }                    // a city goes on to the horizon: there only the place in the middle gets shadows
    float C[3], R = 0; for (int i = 0; i < 3; i++) { C[i] = (lo[i] + hi[i]) / 2; R += (hi[i] - lo[i]) * (hi[i] - lo[i]) / 4; } R = sqrtf(R) + 2;
    auto look = [&](const float* to, float* m) { V3 a = { -to[0], -to[1], -to[2] }, u = { 0, 1, 0 }; V3 r = { u.y * a.z - u.z * a.y, u.z * a.x - u.x * a.z, u.x * a.y - u.y * a.x }; float l = sqrtf(r.x * r.x + r.y * r.y + r.z * r.z); r = { r.x / l, r.y / l, r.z / l }; u = { a.y * r.z - a.z * r.y, a.z * r.x - a.x * r.z, a.x * r.y - a.y * r.x };
        auto dot = [&](V3 q) { return -(q.x * C[0] + q.y * C[1] + q.z * C[2]); }; float v[16] = { r.x / R, u.x / R, a.x / 2 / R, 0, r.y / R, u.y / R, a.y / 2 / R, 0, r.z / R, u.z / R, a.z / 2 / R, 0, dot(r) / R, dot(u) / R, dot(a) / 2 / R + .5f, 1 }; memcpy(m, v, 64); };
    static float vp[13][16], sky[12][4]; float sum = 0; if (ready) at->live++; look(at->moon, vp[0]);
    for (int i = 0; i < 12; i++) { float z = .22f + .74f * (i + .5f) / 12, a = i * 2.39996f, q = sqrtf(1 - z * z); sky[i][0] = cosf(a) * q; sky[i][1] = sinf(a) * q; sky[i][2] = z; sum += z; look(sky[i], vp[i + 1]); } for (auto& s : sky) s[3] = at->skyPower / sum;
    auto draw = [&](int i, ID3D11Texture2D* to)                         // i: -1 = the sun, otherwise a direction of the sky
    {
        int n = i < 0 ? 4096 : 1024; D3D11_VIEWPORT v = { 0, 0, (float)n, (float)n, 0, 1 }; x->RSSetViewports(1, &v); x->UpdateSubresource(wCb2, 0, 0, vp[i + 1], 0, 0); D3D11_DEPTH_STENCIL_VIEW_DESC d = {}; d.Format = DXGI_FORMAT_D16_UNORM; d.ViewDimension = D3D11_DSV_DIMENSION_TEXTURE2DARRAY; d.Texture2DArray.FirstArraySlice = std::max(i, 0); d.Texture2DArray.ArraySize = 1; ID3D11DepthStencilView* z = nullptr; dev->CreateDepthStencilView(to, &d, &z);
        x->OMSetRenderTargets(0, 0, z); x->ClearDepthStencilView(z, D3D11_CLEAR_DEPTH, 1, 0); Mesh(x, wvS[Dry() > 0], nullptr); x->Draw(at->count - (Port() ? at->ice : 0), 0); Drop(z);
    };
    x->RSSetState(wRsShade); x->OMSetDepthStencilState(wNear, 0); x->VSSetConstantBuffers(1, 1, &wCb2);
    if (ready) { draw(-1, at->moonT); draw(at->live % 12, at->skyT); x->OMSetRenderTargets(0, 0, 0); return true; }
    if (at->step == 0) for (int k = 0; k < 2; k++)
    {
        int n = k ? 1024 : 4096, cnt = k ? 12 : 1; D3D11_TEXTURE2D_DESC t = { (UINT)n, (UINT)n, 1, (UINT)cnt, DXGI_FORMAT_R16_TYPELESS, { 1, 0 }, D3D11_USAGE_DEFAULT, D3D11_BIND_DEPTH_STENCIL | D3D11_BIND_SHADER_RESOURCE, 0, 0 }; ID3D11Texture2D*& tx = k ? at->skyT2 : at->moonT2; ID3D11ShaderResourceView*& sv = k ? at->skyS2 : at->moonS2; Drop(tx); Drop(sv); HRESULT h = dev->CreateTexture2D(&t, 0, &tx); if (FAILED(h)) { Say("world: no memory for moonlight 0x%08X", (unsigned)h); return false; }
        D3D11_SHADER_RESOURCE_VIEW_DESC s = {}; s.Format = DXGI_FORMAT_R16_UNORM; if (k) { s.ViewDimension = D3D11_SRV_DIMENSION_TEXTURE2DARRAY; s.Texture2DArray.MipLevels = 1; s.Texture2DArray.ArraySize = 12; } else { s.ViewDimension = D3D11_SRV_DIMENSION_TEXTURE2D; s.Texture2D.MipLevels = 1; } dev->CreateShaderResourceView(tx, &s, &sv);
    }
    for (int left = at == wPlace ? std::max(1, 14000000 / std::max(1, at->count / 3)) : 13; left > 0 && at->step < 13; left--, at->step++) draw(at->step - 1, at->step ? at->skyT2 : at->moonT2);
    x->OMSetRenderTargets(0, 0, 0); if (at->step < 13) return at->moonT != nullptr;
    Drop(at->moonS); Drop(at->moonT); Drop(at->skyS); Drop(at->skyT); at->moonT = at->moonT2; at->moonS = at->moonS2; at->skyT = at->skyT2; at->skyS = at->skyS2; at->moonT2 = at->skyT2 = nullptr; at->moonS2 = at->skyS2 = nullptr;
    memcpy(at->moonVp, vp[0], 64); memcpy(at->skyVp, vp[1], 12 * 64); memcpy(at->sky, sky, sizeof sky); return true;
}

// The map of the world is far too large for one set of these pictures, so they travel: they show the country around whoever walks there. When the camera has gone far enough, a second set is drawn for the new place, one picture of
// shadows with every picture of the game, and takes over when it is complete. Both sets are moved by whole points only, or the edges of the shadows would jump.
static bool Globe(ID3D11DeviceContext* x)
{
    const float R = 780, T = 110, now[3] = { wc.eye[0], wc.eye[1] + 1.7f * wc.eye[2], 30 }; const float away = at->moonT ? std::max(fabsf(now[0] - at->mid[0]), fabsf(now[1] - at->mid[1])) : 1e9f;
    auto make = [&](bool all, ID3D11Texture2D*& tx, ID3D11ShaderResourceView*& sv)
    {
        int n = all ? 1024 : 4096, cnt = all ? 12 : 1; D3D11_TEXTURE2D_DESC t = { (UINT)n, (UINT)n, 1, (UINT)cnt, DXGI_FORMAT_R16_TYPELESS, { 1, 0 }, D3D11_USAGE_DEFAULT, D3D11_BIND_DEPTH_STENCIL | D3D11_BIND_SHADER_RESOURCE, 0, 0 }; if (FAILED(dev->CreateTexture2D(&t, 0, &tx))) { Say("world: no memory for sunlight"); return false; }
        D3D11_SHADER_RESOURCE_VIEW_DESC s = {}; s.Format = DXGI_FORMAT_R16_UNORM; if (all) { s.ViewDimension = D3D11_SRV_DIMENSION_TEXTURE2DARRAY; s.Texture2DArray.MipLevels = 1; s.Texture2DArray.ArraySize = 12; } else { s.ViewDimension = D3D11_SRV_DIMENSION_TEXTURE2D; s.Texture2D.MipLevels = 1; } return SUCCEEDED(dev->CreateShaderResourceView(tx, &s, &sv));
    };
    const bool first = !at->moonT; if (first && !(make(false, at->moonT, at->moonS) && make(true, at->skyT, at->skyS) && make(false, at->moonT2, at->moonS2) && make(true, at->skyT2, at->skyS2))) return false;
    static float vp[13][16], sky[12][4]; const bool jump = first || away > 420;
    if (at->live > 0 && !jump)                                          // the castle dives, comes up or has just gone: its shadow follows at once, in the pictures that are in use. A set that was begun for another place is begun anew afterwards
    {
        if (at->step < 13) at->step = 0; at->live--; x->RSSetState(wRsShade); x->OMSetDepthStencilState(wNear, 0); x->VSSetConstantBuffers(1, 1, &wCb2);
        for (int i : { 0, 1 + at->live % 12 })
        {
            const int n = i ? 1024 : 4096; const float* m = i ? at->skyVp[i - 1] : at->moonVp; D3D11_VIEWPORT v = { 0, 0, (float)n, (float)n, 0, 1 }; x->RSSetViewports(1, &v); x->UpdateSubresource(wCb2, 0, 0, m, 0, 0); D3D11_DEPTH_STENCIL_VIEW_DESC d = {}; d.Format = DXGI_FORMAT_D16_UNORM; d.ViewDimension = D3D11_DSV_DIMENSION_TEXTURE2DARRAY; d.Texture2DArray.FirstArraySlice = std::max(i - 1, 0); d.Texture2DArray.ArraySize = 1;
            ID3D11DepthStencilView* z = nullptr; dev->CreateDepthStencilView(i ? at->skyT : at->moonT, &d, &z); x->OMSetRenderTargets(0, 0, z); x->ClearDepthStencilView(z, D3D11_CLEAR_DEPTH, 1, 0); Mesh(x, wvS[0], nullptr); Pieces(x, m, nullptr, 0); Drop(z);
        }
        x->OMSetRenderTargets(0, 0, 0); return true;
    }
    if (at->step >= 13 && away < T) return true;
    if (at->step >= 13 || at->step == 0 || jump)                        // a new set begins
    {
        at->step = 0; at->mid[2] = now[0]; at->mid[3] = now[1]; float sum = 0; for (int i = 0; i < 12; i++) { float z = .22f + .74f * (i + .5f) / 12, a = i * 2.39996f, q = sqrtf(1 - z * z); sky[i][0] = cosf(a) * q; sky[i][1] = sinf(a) * q; sky[i][2] = z; sum += z; } for (auto& s : sky) s[3] = at->skyPower / sum;
        for (int i = 0; i < 13; i++)
        {
            const float* to = i ? sky[i - 1] : at->moon; const V3 a = { -to[0], -to[1], -to[2] }; V3 r = { a.z, 0, -a.x }; const float l = sqrtf(r.x * r.x + r.z * r.z); r = { r.x / l, 0, r.z / l }; const V3 u = { a.y * r.z, a.z * r.x - a.x * r.z, -a.y * r.x };
            auto dot = [&](const V3& q) { return q.x * now[0] + q.y * now[1] + q.z * now[2]; }; const float step = 2 * R / (i ? 1024 : 4096), cr = roundf(dot(r) / step) * step, cu = roundf(dot(u) / step) * step, ca = roundf(dot(a) / 64) * 64;
            const float v[16] = { r.x / R, u.x / R, a.x / 2 / R, 0, r.y / R, u.y / R, a.y / 2 / R, 0, r.z / R, u.z / R, a.z / 2 / R, 0, -cr / R, -cu / R, -ca / 2 / R + .5f, 1 }; memcpy(vp[i], v, 64);
        }
    }
    x->RSSetState(wRsShade); x->OMSetDepthStencilState(wNear, 0); x->VSSetConstantBuffers(1, 1, &wCb2);
    for (int left = jump ? 13 : 1; left > 0; left--, at->step++)
    {
        const int i = at->step, n = i ? 1024 : 4096; D3D11_VIEWPORT v = { 0, 0, (float)n, (float)n, 0, 1 }; x->RSSetViewports(1, &v); x->UpdateSubresource(wCb2, 0, 0, vp[i], 0, 0); D3D11_DEPTH_STENCIL_VIEW_DESC d = {}; d.Format = DXGI_FORMAT_D16_UNORM; d.ViewDimension = D3D11_DSV_DIMENSION_TEXTURE2DARRAY; d.Texture2DArray.FirstArraySlice = std::max(i - 1, 0); d.Texture2DArray.ArraySize = 1;
        ID3D11DepthStencilView* z = nullptr; dev->CreateDepthStencilView(i ? at->skyT2 : at->moonT2, &d, &z); x->OMSetRenderTargets(0, 0, z); x->ClearDepthStencilView(z, D3D11_CLEAR_DEPTH, 1, 0); Mesh(x, wvS[0], nullptr); Pieces(x, vp[i], nullptr, 0); Drop(z);
    }
    x->OMSetRenderTargets(0, 0, 0); if (at->step < 13) return true;
    std::swap(at->moonT, at->moonT2); std::swap(at->moonS, at->moonS2); std::swap(at->skyT, at->skyT2); std::swap(at->skyS, at->skyS2); memcpy(at->moonVp, vp[0], 64); memcpy(at->skyVp, vp[1], 12 * 64); memcpy(at->sky, sky, sizeof sky); at->mid[0] = at->mid[2]; at->mid[1] = at->mid[3]; return true;
}

// An open desert that goes on for ever: the map file holds one round of it, and it is drawn where the camera is right now.
static void Shift(WorldCb& w) { if (Dry() != 3) return; const float round = at->shaft[0], s = floorf(w.eye[0] / round) * round; w.paneH[0] = s; at->slid[0] = at->slid[3] = s; }
// Its sun goes along with the camera: in every picture what stands near the riders throws its shadow.  The picture of the shadows only ever moves by whole points, or their edges would crawl.
static bool Ride(ID3D11DeviceContext* x)
{
    const int N = 4096; const float R = -at->panes[6], D = 2600, C[3] = { wc.eye[0] + at->shaft[4], at->shaft[5], at->shaft[6] };
    if (!at->moonT)
    {
        D3D11_TEXTURE2D_DESC t = { (UINT)N, (UINT)N, 1, 1, DXGI_FORMAT_R16_TYPELESS, { 1, 0 }, D3D11_USAGE_DEFAULT, D3D11_BIND_DEPTH_STENCIL | D3D11_BIND_SHADER_RESOURCE, 0, 0 }; HRESULT h = dev->CreateTexture2D(&t, 0, &at->moonT); if (FAILED(h)) { Say("world: no memory for sunlight 0x%08X", (unsigned)h); return false; }
        D3D11_SHADER_RESOURCE_VIEW_DESC s = {}; s.Format = DXGI_FORMAT_R16_UNORM; s.ViewDimension = D3D11_SRV_DIMENSION_TEXTURE2D; s.Texture2D.MipLevels = 1; dev->CreateShaderResourceView(at->moonT, &s, &at->moonS);
        float sum = 0; for (int i = 0; i < 12; i++) { float z = .22f + .74f * (i + .5f) / 12, a = i * 2.39996f, q = sqrtf(1 - z * z); at->sky[i][0] = cosf(a) * q; at->sky[i][1] = sinf(a) * q; at->sky[i][2] = z; sum += z; } for (auto& s1 : at->sky) s1[3] = at->skyPower / sum;
    }
    const V3 a = { -at->moon[0], -at->moon[1], -at->moon[2] }; V3 r = { a.z, 0, -a.x }; const float l = sqrtf(r.x * r.x + r.z * r.z); r = { r.x / l, 0, r.z / l }; const V3 u = { a.y * r.z, a.z * r.x - a.x * r.z, -a.y * r.x };
    auto dot = [&](const V3& q) { return q.x * C[0] + q.y * C[1] + q.z * C[2]; }; const float step = 2 * R / N, cr = roundf(dot(r) / step) * step, cu = roundf(dot(u) / step) * step;
    const float v[16] = { r.x / R, u.x / R, a.x / 2 / D, 0, r.y / R, u.y / R, a.y / 2 / D, 0, r.z / R, u.z / R, a.z / 2 / D, 0, -cr / R, -cu / R, -dot(a) / 2 / D + .5f, 1 }; memcpy(at->moonVp, v, 64);
    D3D11_VIEWPORT vp = { 0, 0, (float)N, (float)N, 0, 1 }; x->RSSetViewports(1, &vp); x->RSSetState(wRsShade); x->OMSetDepthStencilState(wNear, 0); x->VSSetConstantBuffers(1, 1, &wCb2); x->UpdateSubresource(wCb2, 0, 0, v, 0, 0);
    D3D11_DEPTH_STENCIL_VIEW_DESC d = {}; d.Format = DXGI_FORMAT_D16_UNORM; d.ViewDimension = D3D11_DSV_DIMENSION_TEXTURE2D; ID3D11DepthStencilView* z = nullptr; dev->CreateDepthStencilView(at->moonT, &d, &z); x->OMSetRenderTargets(0, 0, z); x->ClearDepthStencilView(z, D3D11_CLEAR_DEPTH, 1, 0); Mesh(x, wvS[1], nullptr); Pieces(x, v, nullptr, 0, false); Drop(z); x->OMSetRenderTargets(0, 0, 0); return true;
}

// Every lamp breathes a little. An open fire, marked in the map file by a power below zero, is livelier: it swells, licks and now and then sinks for a moment.
static float Noise(float t, int seed) { auto g = [&](int i) { float v = sinf(i * 127.1f + seed * 311.7f) * 43758.547f; return (v - floorf(v)) * 2 - 1; }; int i = (int)floorf(t); float f = t - i, u = f * f * f * (f * (f * 6 - 15) + 10); return g(i) * f * (1 - u) + g(i + 1) * (f - 1) * u; }
static void Breathe()
{
    for (int i = 0; i < at->lamps; i++)
    {
        bool fire = at->lamp[i][3] < 0; float t = wc.eye[3], v = 1 + .11f * Noise(t * 1.7f, i) + .055f * Noise(t * 5.3f, i + 40);
        if (fire) { float low = std::min(1.f, std::max(0.f, (Noise(t * .8f, i + 160) - .16f) / .2f)); v = 1 + .50f * Noise(t * 1.6f, i) + .52f * Noise(t * 5.2f, i + 40) + .24f * Noise(t * 11.f, i + 80) - .20f * low * low * (3 - 2 * low); }
        if (at->panes[3] < -.5f && at->mov[45][3] > 98) v *= std::max(0.f, 1 - at->mov[45][0] / 16);      // the lights of a castle that dives go down with it
        wc.lamp[i][3] = fabsf(at->lamp[i][3]) * v; wc.live[i][0] = v; wc.live[i][1] = fire; wc.live[i][2] = i >= at->lamps - at->cold; wc.live[i][3] = at->clear;
    }
    wc.live[2][3] = at->bare > 3.9f ? 4.f : at->bare > 2.9f ? 3.f : at->bare > 1.5f ? 2.f : 0; wc.live[3][3] = at->bare > 4.0005f ? (at->bare - 4) * 1000 - 100 : at->bare > 2.0005f && at->bare < 2.9f ? (at->bare - 2) * 1000 - 100 : -999.f;      // a cave in brown rock, and how high the water of its spring stands
    wc.live[1][3] = at->bare < 0 ? -1.f : at->ice > 0 && at->bare == 0;                                        // how much rime lies on the stones
}
#include "snow.h"

static bool wTimed; static void WorldTimeStart(ID3D11DeviceContext* x)
{
    if (timing) { D3D11_QUERY_DATA_TIMESTAMP_DISJOINT dj; UINT64 a, b; if (x->GetData(qd, &dj, sizeof dj, D3D11_ASYNC_GETDATA_DONOTFLUSH) == S_OK && x->GetData(qa, &a, 8, 0) == S_OK && x->GetData(qb, &b, 8, 0) == S_OK) { if (!dj.Disjoint) gMs = (float)((b - a) * 1000.0 / dj.Frequency); timing = false; } }
    wTimed = !timing && qd && qa && qb; if (wTimed) { x->Begin(qd); x->End(qa); }
}

static HRESULT Card(WorldFile& w, ID3D11Buffer** to) { D3D11_BUFFER_DESC b = { (UINT)w.verts.size(), D3D11_USAGE_IMMUTABLE, D3D11_BIND_VERTEX_BUFFER, 0, 0, 0 }; D3D11_SUBRESOURCE_DATA s = { w.verts.data(), 0, 0 }; return dev->CreateBuffer(&b, &s, to); }      // hands the triangles to the graphics card
/// On the world map: the trees in front of somebody, alone in a picture of their own (pFront), so that they can be laid over the finished one like tinted glass. Only the part of the picture around that person is worked out.
static void Glass(ID3D11DeviceContext* x, int w, int h, const D3D11_VIEWPORT& full, ID3D11ShaderResourceView* const* none)
{
    const DXGI_FORMAT F = DXGI_FORMAT_R16G16B16A16_FLOAT; float zero[4] = {}; if (!pFront.t && FAILED(Make(pFront, w, h, F, F, true))) { pFront.Free(); return; }
    float lo[2] = { 1e9f, 1e9f }, hi[2] = { -1e9f, -1e9f }; for (int k = 0; k < (int)wc.count[1]; k++) if (wc.look[k][3] >= 8) for (int i = 0; i < 4; i++)
    {
        float p[3] = { wc.who[k][0] + (i & 1 ? 34.f : -34.f), wc.who[k][1], wc.who[k][2] + 11 + (i & 2 ? 34.f : -34.f) }, q[4]; for (int r = 0; r < 4; r++) q[r] = wc.vp[r] * p[0] + wc.vp[4 + r] * p[1] + wc.vp[8 + r] * p[2] + wc.vp[12 + r];
        if (q[3] <= 0) continue; float s[2] = { (q[0] / q[3] * .5f + .5f) * w, (.5f - q[1] / q[3] * .5f) * h }; for (int j = 0; j < 2; j++) { lo[j] = std::min(lo[j], s[j]); hi[j] = std::max(hi[j], s[j]); }
    }
    D3D11_RECT part = { (LONG)std::max(lo[0], 0.f), (LONG)std::max(lo[1], 0.f), (LONG)std::min(hi[0] + 1, (float)w), (LONG)std::min(hi[1] + 1, (float)h) }; x->ClearRenderTargetView(pMs.r, zero);
    if (part.right > part.left && part.bottom > part.top)
    {
        x->OMSetRenderTargets(1, &pMs.r, wMsDv); x->RSSetState(wRsPart); x->RSSetScissorRects(1, &part); x->RSSetViewports(1, &full); x->OMSetDepthStencilState(wFar, 0); Mesh(x, wvW[4], nullptr); Pieces(x, wc.vp, nullptr, 0, true, 1);
        x->OMSetDepthStencilState(wSame, 0); ID3D11ShaderResourceView* s[3] = { at->cubeS, at->moonS, at->skyS }; x->PSSetShaderResources(6, 3, s); Mesh(x, wvW[4], wpFr); Pieces(x, wc.vp, nullptr, 0, true, 1); x->PSSetShaderResources(0, 9, none); x->RSSetState(wRs); x->OMSetDepthStencilState(wFar, 0);
    }
    x->OMSetRenderTargets(0, nullptr, nullptr); x->ResolveSubresource(pFront.t, 0, pMs.t, 0, F);
}
static void WorldEvent(int code)                                       // code = event + 256 * slot: the drawing thread runs behind, so each frame has its own slot
{
    int id = code & 255, slot = (code >> 8) & 7, place = id > 3; if (place) id -= 2;
    AcquireSRWLockExclusive(&gLock); WorldFile* fresh = wNext[place]; wNext[place] = nullptr; bool drop = wDrop[place]; wDrop[place] = false; WorldCb in = wIn[slot]; int w = wW[slot], h = wH[slot], hide = wHide[place]; float moves[48][4] = {}; bool still[16] = {}; if (!place) { memcpy(moves, wMove, sizeof moves); memcpy(still, wStill, sizeof still); memcpy(in.mood, wMood, sizeof in.mood); memcpy(in.puff, wPuff, sizeof in.puff); memcpy(in.save, wSave, sizeof in.save); } void* expect = gExpect; ReleaseSRWLockExclusive(&gLock);
    if (!dev) { if (!expect) { gSkips++; Say("world: no picture handed over"); delete fresh; return; } ID3D11Device* d = nullptr; ((ID3D11Resource*)expect)->GetDevice(&d); bool ok = d && Fixed(d); if (d) d->Release(); if (!ok) { gSkips++; delete fresh; return; } }
    at = &wPlace[place]; if (drop || fresh) { Empty(*at); wDrawn = false; if (!place) SnowForget(); }
    if (fresh)
    {
        HRESULT r = S_OK; if (fresh->vb) { at->vb = fresh->vb; fresh->vb = nullptr; } else r = Card(*fresh, &at->vb);
        if (SUCCEEDED(r)) { at->count = fresh->count; at->ice = fresh->ice; at->cells.swap(fresh->cells); at->lamps = fresh->lamps; memcpy(at->lamp, fresh->lamp, sizeof at->lamp); memcpy(at->shaft, fresh->shaft, sizeof at->shaft); memcpy(at->moon, fresh->moon, 16); at->skyPower = fresh->skyPower; memcpy(at->panes, fresh->panes, sizeof at->panes); at->home = fresh->home; at->globe = fresh->globe; at->cold = fresh->cold; at->clear = fresh->clear; at->bare = fresh->bare; memcpy(at->smoke, fresh->smoke, sizeof at->smoke); memcpy(at->fire, fresh->fire, sizeof at->fire); memcpy(at->fight, fresh->fight, sizeof at->fight); } else Say("world: no memory for the map 0x%08X", (unsigned)r); delete fresh;
    }
    if (!at->count) { gSkips++; return; }
    ID3D11DeviceContext* x; dev->GetImmediateContext(&x);
    {
        Keep k(x); ID3D11Texture2D *col = nullptr, *dep = nullptr; { ID3D11Resource* r = nullptr; if (k.rt[0]) { k.rt[0]->GetResource(&r); r->QueryInterface(&col); Drop(r); } if (k.dv) { k.dv->GetResource(&r); r->QueryInterface(&dep); Drop(r); } }
        D3D11_TEXTURE2D_DESC c = {}, z = {}; if (col) col->GetDesc(&c); if (dep) dep->GetDesc(&z);
        bool ok = col && dep && (int)c.Width == w && (int)c.Height == h && z.Width == c.Width && z.Height == c.Height && c.SampleDesc.Count == 1 && z.SampleDesc.Count == 1;
        if (!ok) { gSkips++; Say("world %d: wrong target: colour %ux%u format %d samples %u, depth %ux%u format %d samples %u, wanted %dx%d", id, c.Width, c.Height, c.Format, c.SampleDesc.Count, z.Width, z.Height, z.Format, z.SampleDesc.Count, w, h); }
        else if (!WorldFixed() || !WorldSized(c, z)) gSkips++;
        else
        {
            ID3D11ShaderResourceView* none[9] = {}; float zero[4] = {}; D3D11_VIEWPORT full = { 0, 0, (float)w, (float)h, 0, 1 }; ID3D11SamplerState* sa[3] = { wCmp, lin, pt };
            x->PSSetShaderResources(0, 9, none); x->GSSetShader(0, 0, 0); x->HSSetShader(0, 0, 0); x->DSSetShader(0, 0, 0); x->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST); x->OMSetBlendState(wBs, zero, ~0u); x->PSSetSamplers(0, 3, sa); x->VSSetConstantBuffers(0, 1, &wCb); x->PSSetConstantBuffers(0, 1, &wCb);
            if (id == 2)
            {
                if (place || !wNews) WorldTimeStart(x); wc = in; wc.count[3] = at->home ? 2.f : at->skyPower > 0; memcpy(wc.moon, at->moon, 16); memcpy(wc.pane, at->panes, sizeof at->panes); wc.more[0] = (float)hide; memcpy(wc.more + 1, at->fight, 12); memcpy(wc.lens, at->fight + 3, 32); if (at->fight[0] == 0) { wc.lens[0] = 0; for (int i = 0; i < (int)wc.count[1]; i++) wc.lens[0] += wc.look[i][3] < -2.5f; } if (hide != at->hidden) { if (at->globe && at->hidden >= 0) at->live = 13; at->hidden = hide; at->shade = false; at->stale = ~0u; } Move(moves, still); memcpy(wc.mov, at->fight[0] > 0 ? at->fire : at->mov, sizeof wc.mov); if (Dry()) memcpy(wc.dust, at->smoke, sizeof at->smoke); Shift(wc); x->UpdateSubresource(wCb, 0, 0, &wc, 0, 0);       // a lid that opened throws another shadow
                wc.size[0] = 1.f / w; wc.size[1] = 1.f / h; wc.size[2] = (float)w; wc.size[3] = (float)h; wc.count[0] = (float)at->lamps; memcpy(wc.lamp, at->lamp, sizeof at->lamp); memcpy(wc.shaftA, at->shaft, 32);
                Breathe(); if (at->skyPower > 0 && at->fight[0] == 0) wc.pane[1][0] = Snow(x, wc) ? 1.f : 0.f;
                for (int j = 0; j < 46; j++)                            // dust drifts slowly and never repeats in step
                {
                    auto rnd = [&](int s) { float v = sinf(j * 127.1f + s * 311.7f) * 43758.547f; return v - floorf(v); }; float a = rnd(1), b = rnd(2), e = rnd(3), t = wc.eye[3], u = a + sinf(t * .11f + j) * .02f + t * .004f * (a - .5f), v = b + t * .006f * (.4f + e); wc.dust[j][0] = u - floorf(u); wc.dust[j][1] = v - floorf(v);
                    wc.dust[j][2] = j < 5 ? 10 : 1.2f + e; wc.dust[j][3] = (j < 5 ? .03f : .10f) * (.6f + .4f * sinf(t * .7f + j * 3));
                    if (at->fight[0] > 0 && at->fire[0][3] > 0) { u = a + t * (.018f + .03f * e) + .012f * sinf(t * (1 + b) + j); v = b - t * (.055f + .075f * e); wc.dust[j][0] = u - floorf(u); wc.dust[j][1] = v - floorf(v); wc.dust[j][2] = .9f + .8f * e; wc.dust[j][3] = .10f + .22f * std::max(0.f, sinf(t * (2 + 3 * a) + j * 5)); }      // sparks fly up where it burns
                }
                if (at->skyPower > 0 && at->panes[6] < 0) { memset(wc.dust, 0, sizeof wc.dust); memcpy(wc.dust, at->smoke, sizeof at->smoke); } Clouds(wc);
                if (Shades(x) && (at->skyPower <= 0 || Open(x)))
                {
                    memcpy(wc.moonVp, at->moonVp, 64); memcpy(wc.skyVp, at->skyVp, sizeof wc.skyVp); memcpy(wc.sky, at->sky, sizeof wc.sky);
                    x->UpdateSubresource(wCb, 0, 0, &wc, 0, 0); x->RSSetState(wRs); x->RSSetViewports(1, &full); x->OMSetDepthStencilState(wFar, 0); x->OMSetRenderTargets(1, &pMs.r, wMsDv); x->ClearRenderTargetView(pMs.r, zero); x->ClearDepthStencilView(wMsDv, D3D11_CLEAR_DEPTH, 0, 0); Mesh(x, wvD[Dry() > 0], nullptr); Pieces(x, wc.vp, nullptr, 0, true, at->globe ? 2 : 0); if (at->globe) { Mesh(x, wvW[4], wpTh); Pieces(x, wc.vp, nullptr, 0, true, 1); }      // first only the distances, so that hidden stones are never coloured
                    x->OMSetDepthStencilState(wSame, 0); { ID3D11ShaderResourceView* s[3] = { at->cubeS, at->moonS, at->skyS }; x->PSSetShaderResources(6, 3, s); if (wc.pane[1][0] > 0 && wSnowS) x->PSSetShaderResources(5, 1, &wSnowS); } Mesh(x, wvW[Look()], wpW[Look()]); Pieces(x, wc.vp, nullptr, 0); x->OMSetDepthStencilState(wFar, 0);
                    auto rings = [&](ID3D11PixelShader* p, ID3D11BlendState* b) { int n = wc.save[0][3] > 0 ? wc.save[1][3] > 0 ? 2 : 1 : 0; if (!n || at->fight[0] > 0) return; x->IASetInputLayout(0); x->VSSetShader(wvR, 0, 0); x->PSSetShader(p, 0, 0); x->OMSetBlendState(b, zero, ~0u); x->DrawInstanced(224 * 22 * 6, n, 0, 0); x->OMSetBlendState(wBs, zero, ~0u); }; rings(wpR, wBsOver);      // the edge of a save point: water that lifts up
                    x->PSSetShaderResources(0, 9, none); x->OMSetRenderTargets(1, k.rt, k.dv); x->ResolveSubresource(pHdr.t, 0, pMs.t, 0, DXGI_FORMAT_R16G16B16A16_FLOAT); if (at->globe) Glass(x, w, h, full, none); x->OMSetRenderTargets(1, k.rt, k.dv); x->ClearRenderTargetView(k.rt[0], zero); x->ClearDepthStencilView(k.dv, D3D11_CLEAR_DEPTH, 0, 0); Mesh(x, wvD[Dry() > 0], wpN); Pieces(x, wc.vp, nullptr, 0, true, at->globe ? 2 : 0); if (at->globe) { Mesh(x, wvW[4], wpTh); Pieces(x, wc.vp, nullptr, 0, true, 1); } rings(wpRd, wBs); wDrawn = true; if (!place) wNews = 0;
                }
            }
            else if (!wDrawn) { if (place || !wNews) { gSkips++; Say("world: finish came without a start"); } }      // a new map is not complete yet: its shadows are being worked out
            else
            {
                wDrawn = false; x->OMSetRenderTargets(0, 0, 0); x->CopySubresourceRegion(pSpr.t, 0, 0, 0, 0, col, 0, 0); x->CopySubresourceRegion(pDep.t, 0, 0, 0, 0, dep, 0, 0); x->RSSetState(rs); x->OMSetDepthStencilState(ds, 0); x->IASetInputLayout(0); x->VSSetShader(wvF, 0, 0);
                auto pass = [&](ID3D11PixelShader* p, ID3D11RenderTargetView* to, int pw, int ph, ID3D11ShaderResourceView* t1, ID3D11ShaderResourceView* t2 = nullptr, ID3D11ShaderResourceView* t3 = nullptr, ID3D11ShaderResourceView* t4 = nullptr, ID3D11ShaderResourceView* t5 = nullptr)
                { x->PSSetShaderResources(0, 9, none); x->OMSetRenderTargets(1, &to, 0); D3D11_VIEWPORT v = { 0, 0, (float)pw, (float)ph, 0, 1 }; x->RSSetViewports(1, &v); ID3D11ShaderResourceView* s[9] = { pDep.s, t1, t2, t3, t4, t5, at->cubeS, at->moonS, at->skyS }; x->PSSetShaderResources(0, 9, s); x->PSSetShader(p, 0, 0); x->Draw(3, 0); };
                pass(wpJ[Look()], pJoin.r, w, h, pHdr.s, at->globe ? pFront.s : nullptr, pSpr.s); ID3D11ShaderResourceView* done = pJoin.s; if (at->ice && Ice(x, w, h)) { pass(wpZ[Port()], pHdr.r, w, h, pJoin.s, pIce[0].s, pThick.s, pIce[1].s, pIce[2].s); done = pHdr.s; }
                pass(wpM, pHalf.r, pHalf.w, pHalf.h, done); pass(wpH, pA.r, pA.w, pA.h, done); pass(wpX, pA2.r, pA.w, pA.h, pA.s); pass(wpY, pA.r, pA.w, pA.h, pA2.s);
                pass(wpD, pB.r, pB.w, pB.h, pA.s); pass(wpX, pB2.r, pB.w, pB.h, pB.s); pass(wpY, pB.r, pB.w, pB.h, pB2.s); pass(wpL[Look()], k.rt[0], w, h, done, pHalf.s, nullptr, pA.s, pB.s);
                if (wTimed) { x->End(qb); x->End(qd); timing = true; wTimed = false; } gRuns++;
                Say("world running: %d triangles, %d lamps, %.0f people, picture %ux%u format %d, depth format %d, removed 0x%X; %s", at->count / 3, at->lamps, wc.count[1], c.Width, c.Height, c.Format, z.Format, (unsigned)dev->GetDeviceRemovedReason(), wTimes);
            }
        }
        Drop(col); Drop(dep);
    }
    x->Release();
}

/// The same place by day: a low sun in the west, as town_scene.py writes it for the cliffs. Nobody burns oil now: the lamps are out, and lanterns and windows are dark glass. Only open fires burn on, such as the furnaces. One lamp has to stay, if need be without light.
/// gloom: a dull day instead. The sun is only a brighter spot behind thick clouds, so nearly all light comes from the whole sky and nothing has a sharp shadow; the shader adds the fog.
static void Daylight(WorldFile& w, bool gloom)
{
    const float x = gloom ? -.40f : -.74f, y = gloom ? -.50f : -.42f, z = gloom ? .77f : .46f, s = sqrtf(x * x + y * y + z * z); w.moon[0] = x / s; w.moon[1] = y / s; w.moon[2] = z / s; w.moon[3] = gloom ? .028f : .27f; w.skyPower = gloom ? .175f : .20f; w.panes[3] = gloom ? 2.f : 1.f;
    int left = 0; for (int i = 0; i < w.lamps; i++) if (w.lamp[i][3] < 0) memcpy(w.lamp[left++], w.lamp[i], 16); if (!left) w.lamp[left++][3] = 0; w.lamps = left;
    for (int i = 0; i < w.count; i++) { unsigned char* v = &w.verts[(size_t)i * 20]; if ((v[15] & 15) == 4 && !(v[18] > 127 && v[17] < 26)) { v[16] = 26; v[17] = 128; v[18] = 77; } }
}
/// The castle in the desert after the end of the world: no sun gets through, all light comes from clouds the colour of rust; the shader adds sand in the air. What burns there goes on burning.
static void Ruin(WorldFile& w) { const float x = -.38f, y = -.42f, z = .82f, s = sqrtf(x * x + y * y + z * z); w.moon[0] = x / s; w.moon[1] = y / s; w.moon[2] = z / s; w.moon[3] = .08f; w.skyPower = .45f; w.panes[10] = 1; }
/// A room of the castle while it is stuck under the sand: no light from outside, and the air runs out, so every flame burns low and unsteadily.
static void Buried(WorldFile& w) { w.moon[3] = 0; w.panes[10] = -1; for (int i = 0; i < w.lamps; i++) w.lamp[i][3] = -.45f * fabsf(w.lamp[i][3]); }
/// F6W4 is a battlefield, under the open sky if the brightness of the sky is above 0. After that number follow 11 more: 1 + how many of the last lamps shine white like the moon, how many of the first lamps are warm (those between are cold light from crystals), brightness of the light all around,
///     how far before and behind the sharp part the blur begins and how far it takes to grow, where the haze begins and how deep it is, colour of the haze, height at which the rock fades into the dark.
///     Is the brightness of the light all around below 0, then it lies in the desert (battle_dunes.py), and the number says how far around the foot of the "hole above" the sun throws shadows.
/// F6W5 is a battlefield that burns. Its fires follow after those 11: how many (at most 24), then for each the middle of its foot, half its width, its height, a number of its own and two unused ones, the furthest first.
/// F6W3 is a room in a house, with the direction and brightness of the moon and two windows (middle, half width; then both half heights, 1 if it is day or 2 if it is a dull day, and an unused number).
/// In a cave, and outdoors where the sixth of the eight numbers in the head of the file says so, material 15 is ice. It throws no shadows and is drawn after the people, see Ice().
/// F6W1 is a cave; the sixth of the eight numbers after the size says how many of the last lamps are cold blue light, the seventh how much of the haze in the light shaft is left out (0 to 1), the eighth is 1 where no rime grows although there is ice, 4 in the same rock where people live (plus the height of its water + 100, as thousandths), 3 in the caves of Mount Kolts, 2 in a cave of brown rock, where material 15 is water (plus the height of the water + 100, as thousandths), and below 0 in a hall of iron (see hall_scene.py), where the cold lamps are red. F6W2 is a place under the open sky (is that sixth number -1, then it is green there and not snowed in; below -1.5 it is a harbour town, where material 14 is water: -2 minus the height of the water + 100, as thousandths) and also holds the direction and brightness of the moon, and the brightness of the sky.
/// place: 0 = the map, 1 = the battlefield; 2 more shows a place under the open sky or a house by day, although its file was built for the night; 4 more shows it on a dull and foggy day, the desert castle under the clouds of the world of ruin; 6 more: a room deep under the sand.
/// Reads a .world file on the calling thread; the drawing thread picks it up at the next event. Returns the number of triangles, or 0 if the file is no good. head gets: width, height of the map, centre x and y, camera pitch, field of view, picture height in map units.
API int WorldLoadAt(int place, const wchar_t* path, float* head)
{
    LARGE_INTEGER hz, c0, c1, c2, c3; QueryPerformanceFrequency(&hz); QueryPerformanceCounter(&c0); FILE* f = nullptr; if (_wfopen_s(&f, path, L"rb") || !f) return 0; char id[4]; int n[4]; float g[8]; auto* w = new WorldFile; bool ok = fread(id, 1, 4, f) == 4 && (!memcmp(id, "F6W1", 4) || !memcmp(id, "F6W2", 4) || !memcmp(id, "F6W3", 4) || !memcmp(id, "F6W4", 4) || !memcmp(id, "F6W5", 4)) && fread(n, 4, 4, f) == 4 && fread(g, 4, 8, f) == 8 && n[0] > 0 && n[0] < 30000000 && n[1] > 0 && n[1] <= 24; const bool burns = ok && id[3] == '5'; int fires = 0; if (burns) id[3] = '4';
    if (ok) { w->count = n[0]; w->lamps = n[1]; w->verts.resize((size_t)n[0] * 20); ok = fread(w->lamp, 16, n[1], f) == (size_t)n[1] && fread(w->shaft, 4, 8, f) == 8 && (id[3] == '1' || (fread(w->moon, 4, 4, f) == 4 && (id[3] == '3' ? fread(w->panes, 4, 12, f) == 12 : fread(&w->skyPower, 4, 1, f) == 1) && (id[3] != '4' || (fread(w->fight, 4, 11, f) == 11 && (!burns || (fread(&fires, 4, 1, f) == 1 && fires > 0 && fires <= 24 && fread(w->fire, 32, fires, f) == (size_t)fires)))) && (id[3] != '2' || g[7] >= 0 || (fread(w->smoke, 16, 14, f) == 14 && (g[6] > -.5f || fread(w->smoke + 14, 16, 32, f) == 32))))) && fread(w->verts.data(), 20, n[0], f) == (size_t)n[0]; w->home = id[3] == '3'; if (id[3] == '4') { memcpy(w->panes, g + 5, 12); if (w->fight[2] < 0) w->panes[6] = w->fight[2]; } if (id[3] == '2') w->panes[3] = g[6], w->panes[6] = g[7];      // a battlefield has no windows: their place holds the colour of the sun, black if it is the moon; on a map under the open sky the fourth number says how far it is from night (0) to a late afternoon (1); 2 is a dull and foggy day.  The last of the eight numbers in the head is for a wide plain in a snowstorm, see march_scene.py: how deep the air is.  Below 0 it is a city of iron at sunset, see vector_scene.py: minus how far from the foot of the "hole above" the shadows reach; the sixth number then says how many of the last lamps are red, and 14 chimneys follow (where the smoke begins, how wide it is).  If the seventh number is below 0 it is a desert with a castle, see castle_scene.py: then 28 fans (the middle, how fast each turns) and four boxes follow that are the outline of the castle seen from above.  Below -1.5 it is an open desert that repeats, see ride_scene.py: the first of the numbers of the "hole above" then says after how many units
         w->cold = id[3] == '1' || (id[3] == '2' && g[7] < 0) ? (int)g[5] : 0; w->clear = id[3] == '1' ? g[6] : 0; w->bare = id[3] == '1' ? g[7] : id[3] == '2' && g[7] >= 0 && g[5] < -.5f ? g[5] < -1.5f ? -g[5] : 2.f : 0; } fclose(f);
    if (!ok) { delete w; return 0; } QueryPerformanceCounter(&c1);
    if (id[3] == '2' && w->panes[3] > -.5f && ((place & 4) || ((place & 2) && w->panes[3] == 0))) { Daylight(*w, (place & 4) != 0); if (w->bare > 1.5f) w->moon[3] *= 2.3f, w->skyPower *= 2.1f; }      // snow throws back much more light than grass and brown rock
    if ((place & 6) == 4 && id[3] == '2' && g[6] == -1) Ruin(*w); if ((place & 6) == 6 && id[3] == '3') Buried(*w); else if ((place & 6) && id[3] == '3') w->panes[10] = place & 4 ? 2.f : 1.f;      // in a house the windows then let in the sun, or the grey light of a dull day, instead of the moon
    const bool wide = id[3] == '2' && g[6] < -1.5f; w->globe = id[3] == '2' && w->bare > 2.0005f && n[2] >= 4096; const float SQ = wide ? 192.f : w->globe ? 128.f : 48.f;      // an open desert or a whole world is so large that it needs larger squares, and the sand has squares of its own
    // The triangles are sorted into squares of 48 units, ice comes last. Counting first how many each square gets takes one pass; a real sort of the town's two million triangles would take most of the loading time.
    struct Tri { unsigned char b[60]; }; const Tri* t0 = (const Tri*)w->verts.data(); int num = w->count / 3, low = INT_MAX, high = INT_MIN; std::vector<int> square(num); const int ICE = INT_MAX; const bool port = id[3] == '2' && w->bare > 2.0005f, icy = port || id[3] == '1' || (id[3] == '2' && g[5] > .5f && g[7] >= 0); const int clearOne = port ? 14 : 15;
    for (int i = 0; i < num; i++) { const float* p = (const float*)t0[i].b; if (icy && (t0[i].b[15] & 15) == clearOne) { square[i] = ICE; w->ice += 3; continue; } int s = (int)floorf((p[1] + 4096) / SQ) * 1024 + (int)floorf((p[0] + (wide ? 8192 : 4096)) / SQ); if (wide && t0[i].b[15] == 5) s += 1 << 20; square[i] = s; low = std::min(low, s); high = std::max(high, s); }
    const long long span = high < low ? 0 : (long long)high - low + 1; if (span > 1 << 24) { delete w; return 0; }
    std::vector<int> many((size_t)span, 0), next((size_t)span, 0), cell((size_t)span, -1); for (int i = 0; i < num; i++) if (square[i] != ICE) many[square[i] - low]++;
    int from = 0; for (size_t s = 0; s < (size_t)span; s++) { next[s] = from; if (!many[s]) continue; cell[s] = (int)w->cells.size(); w->cells.push_back({ from * 3, many[s] * 3, { 1e9f, 1e9f, 1e9f }, { -1e9f, -1e9f, -1e9f }, wide && (long long)s + low >= 1 << 20 }); from += many[s]; }
    std::vector<unsigned char> sorted(w->verts.size()); Tri* t1 = (Tri*)sorted.data();
    for (int i = 0; i < num; i++)
    {
        if (square[i] == ICE) { t1[from++] = t0[i]; continue; } const int s = square[i] - low; t1[next[s]++] = t0[i]; Cell& c = w->cells[cell[s]];
        for (int k = 0; k < 3; k++) { const float* p = (const float*)(t0[i].b + k * 20); for (int j = 0; j < 3; j++) { c.lo[j] = std::min(c.lo[j], p[j]); c.hi[j] = std::max(c.hi[j], p[j]); } }
    }
    w->verts.swap(sorted); head[0] = (float)n[2]; head[1] = (float)n[3]; head[2] = g[0]; head[3] = g[1]; head[4] = g[2]; head[5] = g[3]; head[6] = g[4]; int t = n[0] / 3;
    QueryPerformanceCounter(&c2); ID3D11Device* now = dev; if (now && !(now->GetCreationFlags() & D3D11_CREATE_DEVICE_SINGLETHREADED) && SUCCEEDED(Card(*w, &w->vb))) { std::vector<unsigned char>().swap(w->verts); }      // the town has 330 megabytes: handed over here, in the background, no picture has to wait for it
    QueryPerformanceCounter(&c3); { double q = 1. / hz.QuadPart; sprintf_s(wTimes, "read in %.2f s, sorted in %.2f, handed over in %.2f", (c1.QuadPart - c0.QuadPart) * q, (c2.QuadPart - c1.QuadPart) * q, (c3.QuadPart - c2.QuadPart) * q); }
    AcquireSRWLockExclusive(&gLock); place &= 1; if (!place) wNews = 1; delete wNext[place]; wNext[place] = w; wDrop[place] = false; wHide[place] = place ? 0 : 0x5554; if (!place) { memset(wMove, 0, sizeof wMove); memset(wStill, 0, sizeof wStill); memset(wMood, 0, sizeof wMood); memset(wPuff, 0, sizeof wPuff); memset(wSave, 0, sizeof wSave); } ReleaseSRWLockExclusive(&gLock); return t;
}
/// Movable parts, for example the lids of chests: bit k set = part k is not there. A map starts with the even parts (the open lids) hidden.
API int WorldLoad(const wchar_t* path, float* head) { return WorldLoadAt(0, path, head); }
API void WorldParts(int hide) { AcquireSRWLockExclusive(&gLock); wHide[0] = hide & 0xFFFE; ReleaseSRWLockExclusive(&gLock); }
/// Something on the map moves, for example a lever. i: 0 to 15, one for each thing. v: a point on the axis (as in the map file), the number of the part plus a thousandth of its reach (what is further from that point does not move; 0 = all of the part), the axis (length 1) and the angle, how far it slides, and 1 if its shadow stays as it is. Part 0: nothing.
API void WorldMove(int i, const float* v) { if (i < 0 || i > 15) return; AcquireSRWLockExclusive(&gLock); float (*m)[4] = wMove + i * 3; memcpy(m, v, 48); wStill[i] = v[11] > .5f; m[1][3] = cosf(v[7]); m[2][3] = sinf(v[7]); ReleaseSRWLockExclusive(&gLock); }
/// A foot of a walking machine has just come down on the snow. v: where (as in the map file), which way it points (length 1), how many times 6.7 units it is wide, and 1 for a left foot, -1 for a right one.  Whoever is told about in this way has more than 24.6 as the last number in WorldSet, and leaves no other prints.
API void WorldStep(const float* v) { AcquireSRWLockExclusive(&gLock); if (wSteps.size() < 64) wSteps.push_back({ v[0], v[1], v[2], v[3], v[4], 0, 1, v[5], v[6], 0, 0, 1 }); ReleaseSRWLockExclusive(&gLock); }
/// 1 as long as a new map was not drawn yet: it is still being handed over, or its shadows are being worked out.
API int WorldBusy() { return wNews; }
/// Where the game's smoke leaves the chimneys: four numbers for each, the place and how far it reaches.
API void WorldSave(const float* v, int n) { AcquireSRWLockExclusive(&gLock); memset(wSave, 0, sizeof wSave); if (n > 0) memcpy(wSave, v, (n < 2 ? n : 2) * 16); ReleaseSRWLockExclusive(&gLock); }      // save points: x, y, z and the radius of the circle
API void WorldSmoke(const float* v, int n) { AcquireSRWLockExclusive(&gLock); memset(wPuff, 0, sizeof wPuff); if (n > 0) memcpy(wPuff, v, (n < 16 ? n : 16) * 16); ReleaseSRWLockExclusive(&gLock); }
/// The look of a memory over the finished map, see Mood in world.hlsl. The last of the eight numbers is its strength, 0 = none.
API void WorldMood(const float* v) { AcquireSRWLockExclusive(&gLock); memcpy(wMood, v, sizeof wMood); ReleaseSRWLockExclusive(&gLock); }
/// Footprints: how many seconds they stay before the snow fills them in, 0 = none.
API void WorldPrints(float seconds) { AcquireSRWLockExclusive(&gLock); wStay = seconds; ReleaseSRWLockExclusive(&gLock); }
/// What the prints have cost since the last time somebody asked: pictures, milliseconds of the processor in all and at most for one picture, and how many prints there are now.
API void WorldPrintTime(float* v) { v[0] = (float)wPrintRuns; v[1] = (float)wPrintSum; v[2] = (float)wPrintMost; v[3] = (float)wDents.size(); wPrintRuns = 0; wPrintSum = wPrintMost = 0; }
API void WorldUnloadAt(int place) { place &= 1; AcquireSRWLockExclusive(&gLock); if (!place) wNews = 0; delete wNext[place]; wNext[place] = nullptr; wDrop[place] = true; ReleaseSRWLockExclusive(&gLock); }
API void WorldUnload() { WorldUnloadAt(0); }
/// vp and inv are column by column, as Unity keeps them. people: feet x, y, z, half width of the body, height of the drawing, lean (tangent), half width of the drawing, height of the body.
API void WorldSet(int slot, void* picture, int w, int h, const float* vp, const float* inv, const float* eye, float seconds, float focus, int people, const float* who)
{
    AcquireSRWLockExclusive(&gLock); WorldCb& wIn = ::wIn[slot & 7]; gExpect = picture; wW[slot & 7] = w; wH[slot & 7] = h; memcpy(wIn.vp, vp, 64); memcpy(wIn.inv, inv, 64); memcpy(wIn.eye, eye, 12); wIn.eye[3] = seconds; if (people > 32) people = 32; wIn.count[1] = (float)people; wIn.count[2] = focus;
    for (int i = 0; i < people; i++) { memcpy(wIn.who[i], who + i * 8, 16); memcpy(wIn.look[i], who + i * 8 + 4, 16); } ReleaseSRWLockExclusive(&gLock);
}
