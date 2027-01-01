// Footprints in the snow. Everyone who walks leaves them; they are pressed into a picture of the ground seen from above, which the shader reads as small hollows.
// Each point of that picture: how deep the snow is trodden down, and how high the walker stood (a bridge must not leave its prints on the ground below it).
struct Foot { float x, y, z, walked, seen; bool left; float went, seen0; };      // went: when it last moved; seen0: the picture before this one
struct Dent { float x, y, z, dx, dy, born, deep, big, side, drag, seed, full; bool bird; };      // big: 1 = a boot, from 1.25 on = the foot of a walking machine, which is so many times 6.7 units wide; side: 1 left, -1 right; drag: how far the toe scraped through the snow; full: how deep it was when it was new; bird: three long toes
struct Cloud { float x, y, z, born, seed, full; };                     // sand that a foot has thrown up
static std::vector<Foot> wFeet; static std::vector<Dent> wDents; static size_t wTurn; static unsigned wDice; static bool wBlank; static float wStay = 90;      // wStay: seconds until the wind begins to fill them in. Drawing thread only, apart from this number
static ID3D11Texture2D* wSnowT; static ID3D11ShaderResourceView* wSnowS; static ID3D11RenderTargetView* wSnowR;
const int TROD = 4096, FINE = 4;                                       // the picture repeats every 1024 units, more than can be seen at once; 4 points to a unit
const float STRIDE = 7.6f, STANCE = 2.1f, FILL = 20.f, HEAVY = 1.3f; const size_t MOST = 1600;
static std::vector<Cloud> wClouds; const float DRIFT = 1.25f;              // DRIFT: seconds until such a cloud has blown away
static std::vector<Dent> wSteps;                                       // feet that somebody else has seen coming down, see WorldStep()
const int CELL = 92, ROW = 4; struct Patch { int x, y, size; }; static ID3D11Texture2D *wSheetT, *wEmptyT; static std::vector<Patch> wPatches; static unsigned char wSheet[ROW * ROW][CELL * CELL * 2];
static void SnowForget() { wPatches.clear(); wFeet.clear(); wDents.clear(); wClouds.clear(); wTurn = 0; wDice = 7; wBlank = true; }
static void SnowGone() { Drop(wSheetT); Drop(wEmptyT); Drop(wSnowT); Drop(wSnowS); Drop(wSnowR); SnowForget(); }

static float Roll(float a, float b) { wDice = wDice * 1664525u + 1013904223u; return a + (b - a) * ((wDice >> 8) & 0xFFFF) / 65535.f; }      // no two steps are the same
static float Plate(float u, float v, const Dent& q)                    // the iron foot of an armour: a broad plate, three claws in front of it, a short one behind, and the ribs it stands on
{
    float turn = .05f * q.side + .05f * sinf(q.seed * 4.3f), u0 = u; u += v * turn; v -= u0 * turn;      // no foot points exactly ahead
    auto box = [](float x, float y, float w, float h, float r) { float a = std::max(fabsf(x) - w + r, 0.f), b = std::max(fabsf(y) - h + r, 0.f); return std::min(std::max(fabsf(x) - w, fabsf(y) - h), 0.f) + sqrtf(a * a + b * b) - r; };
    float d = box(u, v + .55f, 2.75f, 1.85f, .7f); for (int i = -1; i <= 1; i++) { float x = u - i * 1.95f - i * .16f * std::max(0.f, v - 1.2f), long_ = i ? 1.55f : 1.95f; d = std::min(d, box(x, v - 1.1f - long_ * .5f, .74f - .10f * std::max(0.f, v - 1.6f), long_, .30f)); } d = std::min(d, box(u - q.side * .35f, v + 2.75f, .95f, .75f, .4f));
    d += .13f * sinf(u * 1.6f + q.seed) * sinf(v * 1.3f + q.seed * 1.7f) + .04f * sinf(u * 3.7f - v * 3.1f + q.seed * 2.3f); float s = std::min(1.f, std::max(0.f, (.16f - d) / .55f)), rib = 1 - .20f * std::max(0.f, 1 - fabsf(fabsf(v + .55f) - .75f) / .42f) * std::min(1.f, std::max(0.f, -d * 2)); return s * s * (3 - 2 * s) * rib;
}
static float Claw(float u, float v, const Dent& q)                     // the foot of a chocobo: three long toes that spread, a short one behind, and a pad where they meet.  Running they push off with the toes, so those sink in deepest
{
    auto toe = [&](float x0, float y0, float x1, float y1, float w0, float w1) { float a = x1 - x0, b = y1 - y0, t = std::min(1.f, std::max(0.f, ((u - x0) * a + (v - y0) * b) / (a * a + b * b))), x = u - x0 - a * t, y = v - y0 - b * t; return sqrtf(x * x + y * y) - w0 - (w1 - w0) * t; };
    float j = .25f * sinf(q.seed * 2.7f), d = std::min(toe(0, -.6f, j, 4.6f, 1.25f, .62f), std::min(toe(-.2f, -.5f, -2.9f + j * .5f, 3.1f, 1.10f, .56f), std::min(toe(.2f, -.5f, 2.9f + j * .5f, 3.1f, 1.10f, .56f), toe(0, -.8f, -q.side * .5f, -2.9f, .9f, .46f)))); d += .10f * sinf(u * 2.3f + q.seed) * sinf(v * 1.9f + q.seed * 1.7f);
    const float s = std::min(1.f, std::max(0.f, (.24f - d) / .62f)); return s * s * (3 - 2 * s) * (.80f + .20f * std::min(1.f, std::max(0.f, v * .3f)));
}
static float Sole(float u, float v, const Dent& q)                     // a boot seen from above: the ball of the foot, the waist and the heel; 1 = trodden flat
{
    if (q.bird) return Claw(u, v, q); if (q.big > 1.24f) return Plate(u, v, q); float scrape = 0; if (q.drag > 0 && v > 0) { float t = (v - 2.2f) / q.drag; if (t < 1) scrape = .42f * (1 - std::max(t, 0.f)) * std::max(0.f, 1 - fabsf(u + q.side * .2f) / .95f); }      // where the toe left the snow
    float crumb = .13f * sinf(u * 1.1f + q.seed) * sinf(v * .9f + q.seed * 1.7f) + .03f * sinf(u * 2.3f - v * 1.9f + q.seed * 2.3f), loose = .42f + .16f * sinf(q.seed * 5.1f);      // the edge has crumbled a little, in loose snow more than in firm snow
    u /= 1.32f; v /= 1.32f; u += q.side * .16f * std::max(0.f, v + .4f); float ball = sqrtf(u * u / 1.44f + (v - .80f) * (v - .80f) / 1.96f), heel = sqrtf(u * u / 1.0f + (v + 1.35f) * (v + 1.35f) / 1.0f), waist = fabsf(v + .4f) < 1 ? fabsf(u) / .80f : 9; float d = std::min(ball, std::min(heel, waist)), s = std::min(1.f, std::max(0.f, (1.15f + crumb - d) / loose)); return std::max(scrape, s * s * (3 - 2 * s) * (1 + .13f * std::max(-1.f, std::min(1.f, v * .7f)) * sinf(q.seed * 3.3f)) * .88f);
}
const float REACH = 5.4773f;                                            // how far a print reaches from its middle, times how big it is
// New prints do not go into the big picture one by one: now and then the driver lets such a call wait until the graphics card has nothing left to do, and the game stands still for three pictures. They are collected
// in a small sheet that is handed over once, and the graphics card copies them from there to their places. What is wiped is copied from a sheet with nothing on it.
static void SnowCopy(ID3D11DeviceContext* x, ID3D11Texture2D* from, int fx, int fy, const Patch& p)      // where the picture ends it goes on at the other side
{
    const int u = ((p.x % TROD) + TROD) % TROD, v = ((p.y % TROD) + TROD) % TROD, S = p.size;
    for (int b = 0; b < 2; b++) for (int a = 0; a < 2; a++)
    {
        int i0 = a ? TROD - u : 0, i1 = a ? S : std::min(S, TROD - u), j0 = b ? TROD - v : 0, j1 = b ? S : std::min(S, TROD - v); if (i0 >= i1 || j0 >= j1) continue;
        D3D11_BOX box = { (UINT)(fx + i0), (UINT)(fy + j0), 0, (UINT)(fx + i1), (UINT)(fy + j1), 1 }; x->CopySubresourceRegion(wSnowT, 0, (u + i0) % TROD, (v + j0) % TROD, 0, from, 0, &box);
    }
}
static void SnowSend(ID3D11DeviceContext* x)                           // hands over what has been collected
{
    if (wPatches.empty()) return; D3D11_MAPPED_SUBRESOURCE m;
    if (SUCCEEDED(x->Map(wSheetT, 0, D3D11_MAP_WRITE_DISCARD, 0, &m)))
    {
        for (size_t n = 0; n < wPatches.size(); n++) for (int j = 0; j < wPatches[n].size; j++) memcpy((char*)m.pData + ((n / ROW) * CELL + j) * m.RowPitch + (n % ROW) * CELL * 2, wSheet[n] + j * wPatches[n].size * 2, wPatches[n].size * 2);
        x->Unmap(wSheetT, 0); for (size_t n = 0; n < wPatches.size(); n++) SnowCopy(x, wSheetT, (int)(n % ROW) * CELL, (int)(n / ROW) * CELL, wPatches[n]);
    }
    wPatches.clear();
}
static int SnowSize(float big) { return std::min(46, (int)ceilf(REACH * big * FINE) + 1); }
static void SnowWipe(ID3D11DeviceContext* x, float px, float py, float big)      // a print that nobody can see any more: no need to work out what lies around it
{
    const int R = SnowSize(big); SnowSend(x); SnowCopy(x, wEmptyT, 0, 0, { (int)floorf(px * FINE) - R, (int)floorf(py * FINE) - R, 2 * R });
}
static void SnowPress(ID3D11DeviceContext* x, float px, float py, float big)      // works out the small piece around one print again, from all the prints that reach into it
{
    const int R = SnowSize(big), S = 2 * R, X = (int)floorf(px * FINE) - R, Y = (int)floorf(py * FINE) - R; static float most[CELL * CELL], best[CELL * CELL], level[CELL * CELL];
    for (int i = 0; i < S * S; i++) { most[i] = 0; best[i] = 1e9f; level[i] = -256; }
    for (auto& d : wDents)
    {
        const float far_ = REACH * d.big; if (fabsf(d.x - px) > far_ + (R + 1.f) / FINE || fabsf(d.y - py) > far_ + (R + 1.f) / FINE) continue; const float round = 30 * d.big * d.big;      // a heap of prints is the usual case where many people walk, so each of them only looks at its own points
        const int i0 = std::max(0, (int)floorf((d.x - far_) * FINE) - X - 1), i1 = std::min(S, (int)ceilf((d.x + far_) * FINE) - X + 1), j0 = std::max(0, (int)floorf((d.y - far_) * FINE) - Y - 1), j1 = std::min(S, (int)ceilf((d.y + far_) * FINE) - Y + 1);
        for (int j = j0; j < j1; j++) for (int i = i0; i < i1; i++)
        {
            const float a = (X + i + .5f) / FINE - d.x, b = (Y + j + .5f) / FINE - d.y, r = a * a + b * b; if (r > round) continue; const int k = j * S + i; if (r < best[k]) { best[k] = r; level[k] = d.z; }
            if (most[k] >= d.deep) continue; const float u = (a * d.dy - b * d.dx) / d.big, v = (a * d.dx + b * d.dy) / d.big; if (!d.bird && d.big <= 1.24f && (fabsf(u) > 3 || v < -5)) continue; most[k] = std::max(most[k], Sole(u, v, d) * d.deep);      // a boot is narrow
        }
    }
    if (wPatches.size() == ROW * ROW) SnowSend(x); unsigned char* out = wSheet[wPatches.size()]; wPatches.push_back({ X, Y, S });
    for (int k = 0; k < S * S; k++) { out[k * 2] = (unsigned char)(most[k] * 255); out[k * 2 + 1] = (unsigned char)std::min(255.f, std::max(0.f, (level[k] + 256) / 2)); }
}
/// Hands the sand that is in the air to the shader, which draws it in the open desert.  Puff is then: where it was thrown up, and 1 + a number of its own + how old it is (0 to 1); Dust: how much of it there is.
static void Clouds(WorldCb& w)
{
    if (Dry() != 3) return; const float t = w.eye[3]; int n = 0; memset(w.puff, 0, sizeof w.puff); for (size_t i = 0; i < wClouds.size();) if (t - wClouds[i].born >= DRIFT || wClouds[i].born > t) wClouds.erase(wClouds.begin() + i); else i++;
    for (auto& c : wClouds) if (n < 16) { float* p = w.puff[n]; p[0] = c.x; p[1] = c.y; p[2] = c.z; p[3] = 1 + floorf(c.seed) + std::min(.999f, (t - c.born) / DRIFT); w.dust[n++][0] = c.full; }
}
static double wPrintSum, wPrintMost; static long long wPrintRuns;       // how long the processor needs for the prints, see WorldPrintTime()
struct Watch { LARGE_INTEGER a; Watch() { QueryPerformanceCounter(&a); } ~Watch() { LARGE_INTEGER b, f; QueryPerformanceCounter(&b); QueryPerformanceFrequency(&f); double ms = (b.QuadPart - a.QuadPart) * 1000. / f.QuadPart; wPrintSum += ms; wPrintRuns++; if (ms > wPrintMost) wPrintMost = ms; } };
static bool SnowSheets()
{
    static const unsigned char none[CELL * CELL * 2] = {}; D3D11_SUBRESOURCE_DATA from = { none, CELL * 2, 0 }; D3D11_TEXTURE2D_DESC d = { (UINT)CELL, (UINT)CELL, 1, 1, DXGI_FORMAT_R8G8_UNORM, { 1, 0 }, D3D11_USAGE_IMMUTABLE, D3D11_BIND_SHADER_RESOURCE, 0, 0 };
    if (FAILED(dev->CreateTexture2D(&d, &from, &wEmptyT))) return false; d.Width = d.Height = ROW * CELL; d.Usage = D3D11_USAGE_DYNAMIC; d.CPUAccessFlags = D3D11_CPU_ACCESS_WRITE; return SUCCEEDED(dev->CreateTexture2D(&d, 0, &wSheetT));
}
static bool Snow(ID3D11DeviceContext* x, const WorldCb& w)             // once per picture. True if there are prints to be seen
{
    Watch watch;
    float t = w.eye[3]; if (wStay <= 0) { if (!wDents.empty()) SnowForget(); return false; }
    if (!wSnowT)
    {
        D3D11_TEXTURE2D_DESC d = { (UINT)TROD, (UINT)TROD, 1, 1, DXGI_FORMAT_R8G8_UNORM, { 1, 0 }, D3D11_USAGE_DEFAULT, D3D11_BIND_SHADER_RESOURCE | D3D11_BIND_RENDER_TARGET, 0, 0 };
        if (FAILED(dev->CreateTexture2D(&d, 0, &wSnowT)) || FAILED(dev->CreateShaderResourceView(wSnowT, 0, &wSnowS)) || FAILED(dev->CreateRenderTargetView(wSnowT, 0, &wSnowR)) || !SnowSheets()) { SnowGone(); wStay = 0; return false; } wBlank = true;
    }
    if (wBlank) { float none[4] = {}; x->ClearRenderTargetView(wSnowR, none); wBlank = false; }
    AcquireSRWLockExclusive(&gLock); std::vector<Dent> steps; steps.swap(wSteps); ReleaseSRWLockExclusive(&gLock); for (auto& d : steps) { d.born = t; d.seed = Roll(0, 6.28f); wDents.push_back(d); SnowPress(x, d.x, d.y, d.big); }
    size_t known = wFeet.size(); std::vector<char> used(known);
    for (int i = 0; i < (int)w.count[1]; i++)
    {
        if (w.look[i][3] < .5f || w.look[i][3] > 24.6f) continue; const float* p = w.who[i]; int k = -1; float best = 24 * 24;      // whoever was nearest to this place a moment ago; further away than that they were moved by the story and did not walk
        for (size_t f = 0; f < known; f++) if (!used[f]) { float a = p[0] - wFeet[f].x, b = p[1] - wFeet[f].y, r = a * a + b * b; if (r < best) { best = r; k = (int)f; } }
        if (k < 0) { wFeet.push_back({ p[0], p[1], p[2], STRIDE / 2, t, false, -9, t }); continue; }
        used[k] = 1; Foot& f = wFeet[k]; float a = p[0] - f.x, b = p[1] - f.y, len = sqrtf(a * a + b * b); f.seen0 = f.seen; f.seen = t; if (len < .01f) continue; f.went = t; a /= len; b /= len; f.x = p[0]; f.y = p[1]; f.z = p[2]; f.walked += len;
        const float big = w.look[i][3] > 24.2f ? HEAVY : 1, wild = big > 1 ? .35f : 1, fast = len / std::max(t - f.seen0, .004f); const bool bird = big == 1 && w.look[i][3] > 24.05f; const float stride = bird ? 11 + 15 * std::min(1.f, fast / 95) : big > 1 ? 10.4f : STRIDE;      // March.cs and TestRig.cs mark the machines that way, and the birds too.  Birds take longer strides the faster they run
        while (f.walked >= stride)
        {
            f.walked -= stride; f.left = !f.left; float side = f.left ? 1.f : -1.f, s = side * STANCE * (big > 1 ? 2.0f : bird ? .8f : 1) + (Roll(-.75f, .75f) + .55f * sinf(wDents.size() * .47f)) * wild, on = f.walked + Roll(-2.1f, 2.1f) * wild, turn = (side * .14f + Roll(-.24f, .24f)) * wild, c = cosf(turn), e = sinf(turn), deep = 1 - Roll(0, .5f) * wild;      // toes point outwards a little, one step is longer than the next, one foot sinks in deeper
            wDents.push_back({ p[0] - a * on - b * s, p[1] - b * on + a * s - .5f, p[2], a * c - b * e, b * c + a * e, t, deep, big * (1 + Roll(-.12f, .07f) * wild), side, big > 1 || bird ? 0 : std::max(0.f, Roll(-1.6f, 2.8f)), Roll(0, 6.28f), deep, bird }); SnowPress(x, wDents.back().x, wDents.back().y, wDents.back().big);
            if (Dry() == 3 && fast > 18) { const Dent& d = wDents.back(); wClouds.push_back({ d.x - a * 3, d.y - .5f, d.z, t, Roll(0, 30), std::min(1.f, (fast - 18) / 80) * (bird ? 1 : big > 1 ? .8f : .35f) }); if (wClouds.size() > 16) wClouds.erase(wClouds.begin()); }
        }
    }
    for (size_t f = 0; f < wFeet.size();) if (t - wFeet[f].seen > 1 || wFeet[f].seen > t) wFeet.erase(wFeet.begin() + f); else f++;
    if (Dry() == 3 || w.pane[1][2] > 0)                                 // on a ride or a long march the picture repeats: what has gone out of sight is wiped at once, or it would lie in front of everybody, where nobody has been yet
    {
        const bool ride = Dry() == 3; size_t keep = 0; for (size_t i = 0; i < wDents.size(); i++) { const Dent d = wDents[i]; if (d.y < w.eye[1] - 24 || (ride && fabsf(d.x - w.eye[0]) > 420)) SnowWipe(x, d.x, d.y, d.big); else wDents[keep++] = d; } wDents.resize(keep);
    }
    for (int n = 0; n < 40 && !wDents.empty(); n++)                    // the wind fills them in, a few looked at in every picture
    {
        if (wTurn >= wDents.size()) wTurn = 0; Dent& d = wDents[wTurn]; if (d.born > t) d.born = t; if (wDents.size() > MOST && wTurn < wDents.size() - MOST && t - d.born < wStay) d.born = t - wStay; float left = 1 - (t - d.born - wStay) / FILL;
        for (auto& f : wFeet) if (t - f.went < .5f) { float a = d.x - f.x, b = d.y - f.y, ka = roundf(a / 1024), kb = roundf(b / 1024); if ((ka || kb) && fabsf(a - ka * 1024) < 120 && fabsf(b - kb * 1024) < 120) left = 0; }      // on a long march the picture begins to repeat: an old print is gone before somebody steps on its place again
        if (left <= 0) { float px = d.x, py = d.y, big = d.big; wDents.erase(wDents.begin() + wTurn); SnowPress(x, px, py, big); continue; } if (left * d.full < d.deep - .05f) { d.deep = left * d.full; SnowPress(x, d.x, d.y, d.big); } wTurn++;
    }
    SnowSend(x); return !wDents.empty();
}
