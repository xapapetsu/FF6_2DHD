// Footprints in the snow. Everyone who walks leaves them; they are pressed into a picture of the ground seen from above, which the shader reads as small hollows.
// Each point of that picture: how deep the snow is trodden down, and how high the walker stood (a bridge must not leave its prints on the ground below it).
struct Foot { float x, y, z, walked, seen; bool left; float went; };      // went: when it last moved
struct Dent { float x, y, z, dx, dy, born, deep, big, side, drag, seed, full; };      // big: 1 = a boot, from 1.25 on = the foot of a walking machine, which is so many times 6.7 units wide; side: 1 left, -1 right; drag: how far the toe scraped through the snow; full: how deep it was when it was new
static std::vector<Foot> wFeet; static std::vector<Dent> wDents; static size_t wTurn; static unsigned wDice; static bool wBlank; static float wStay = 90;      // wStay: seconds until the wind begins to fill them in. Drawing thread only, apart from this number
static ID3D11Texture2D* wSnowT; static ID3D11ShaderResourceView* wSnowS; static ID3D11RenderTargetView* wSnowR;
const int TROD = 4096, FINE = 4;                                       // the picture repeats every 1024 units, more than can be seen at once; 4 points to a unit
const float STRIDE = 7.6f, STANCE = 2.1f, FILL = 20.f, HEAVY = 1.3f; const size_t MOST = 1600;
static std::vector<Dent> wSteps;                                       // feet that somebody else has seen coming down, see WorldStep()
static void SnowForget() { wFeet.clear(); wDents.clear(); wTurn = 0; wDice = 7; wBlank = true; }
static void SnowGone() { Drop(wSnowT); Drop(wSnowS); Drop(wSnowR); SnowForget(); }

static float Roll(float a, float b) { wDice = wDice * 1664525u + 1013904223u; return a + (b - a) * ((wDice >> 8) & 0xFFFF) / 65535.f; }      // no two steps are the same
static float Plate(float u, float v, const Dent& q)                    // the iron foot of an armour: a broad plate, three claws in front of it, a short one behind, and the ribs it stands on
{
    float turn = .05f * q.side + .05f * sinf(q.seed * 4.3f), u0 = u; u += v * turn; v -= u0 * turn;      // no foot points exactly ahead
    auto box = [](float x, float y, float w, float h, float r) { float a = std::max(fabsf(x) - w + r, 0.f), b = std::max(fabsf(y) - h + r, 0.f); return std::min(std::max(fabsf(x) - w, fabsf(y) - h), 0.f) + sqrtf(a * a + b * b) - r; };
    float d = box(u, v + .55f, 2.75f, 1.85f, .7f); for (int i = -1; i <= 1; i++) { float x = u - i * 1.95f - i * .16f * std::max(0.f, v - 1.2f), long_ = i ? 1.55f : 1.95f; d = std::min(d, box(x, v - 1.1f - long_ * .5f, .74f - .10f * std::max(0.f, v - 1.6f), long_, .30f)); } d = std::min(d, box(u - q.side * .35f, v + 2.75f, .95f, .75f, .4f));
    d += .13f * sinf(u * 1.6f + q.seed) * sinf(v * 1.3f + q.seed * 1.7f) + .04f * sinf(u * 3.7f - v * 3.1f + q.seed * 2.3f); float s = std::min(1.f, std::max(0.f, (.16f - d) / .55f)), rib = 1 - .20f * std::max(0.f, 1 - fabsf(fabsf(v + .55f) - .75f) / .42f) * std::min(1.f, std::max(0.f, -d * 2)); return s * s * (3 - 2 * s) * rib;
}
static float Sole(float u, float v, const Dent& q)                     // a boot seen from above: the ball of the foot, the waist and the heel; 1 = trodden flat
{
    if (q.big > 1.24f) return Plate(u, v, q); float scrape = 0; if (q.drag > 0 && v > 0) { float t = (v - 2.2f) / q.drag; if (t < 1) scrape = .42f * (1 - std::max(t, 0.f)) * std::max(0.f, 1 - fabsf(u + q.side * .2f) / .95f); }      // where the toe left the snow
    float crumb = .13f * sinf(u * 1.1f + q.seed) * sinf(v * .9f + q.seed * 1.7f) + .03f * sinf(u * 2.3f - v * 1.9f + q.seed * 2.3f), loose = .42f + .16f * sinf(q.seed * 5.1f);      // the edge has crumbled a little, in loose snow more than in firm snow
    u /= 1.32f; v /= 1.32f; u += q.side * .16f * std::max(0.f, v + .4f); float ball = sqrtf(u * u / 1.44f + (v - .80f) * (v - .80f) / 1.96f), heel = sqrtf(u * u / 1.0f + (v + 1.35f) * (v + 1.35f) / 1.0f), waist = fabsf(v + .4f) < 1 ? fabsf(u) / .80f : 9; float d = std::min(ball, std::min(heel, waist)), s = std::min(1.f, std::max(0.f, (1.15f + crumb - d) / loose)); return std::max(scrape, s * s * (3 - 2 * s) * (1 + .13f * std::max(-1.f, std::min(1.f, v * .7f)) * sinf(q.seed * 3.3f)) * .88f);
}
static void SnowPress(ID3D11DeviceContext* x, float px, float py, float big)      // works out the small piece around one print again, from all the prints that reach into it
{
    const int R = big > 1.24f ? 46 : 33, S = 2 * R; static unsigned char out[92 * 92 * 2]; int X = (int)floorf(px * FINE) - R, Y = (int)floorf(py * FINE) - R; std::vector<const Dent*> near_; for (auto& d : wDents) if (fabsf(d.x - px) < 22.5f && fabsf(d.y - py) < 22.5f) near_.push_back(&d);
    for (int j = 0; j < S; j++) for (int i = 0; i < S; i++)
    {
        float wx = (X + i + .5f) / FINE, wy = (Y + j + .5f) / FINE, most = 0, best = 1e9f, z = -256;
        for (auto d : near_) { float a = wx - d->x, b = wy - d->y, r = a * a + b * b; if (r > 30 * d->big * d->big) continue; most = std::max(most, Sole((a * d->dy - b * d->dx) / d->big, (a * d->dx + b * d->dy) / d->big, *d) * d->deep); if (r < best) { best = r; z = d->z; } }
        out[(j * S + i) * 2] = (unsigned char)(most * 255); out[(j * S + i) * 2 + 1] = (unsigned char)std::min(255.f, std::max(0.f, (z + 256) / 2));
    }
    int u = ((X % TROD) + TROD) % TROD, v = ((Y % TROD) + TROD) % TROD;
    for (int b = 0; b < 2; b++) for (int a = 0; a < 2; a++)            // where the picture ends it goes on at the other side
    {
        int i0 = a ? TROD - u : 0, i1 = a ? S : std::min(S, TROD - u), j0 = b ? TROD - v : 0, j1 = b ? S : std::min(S, TROD - v); if (i0 >= i1 || j0 >= j1) continue;
        D3D11_BOX box = { (UINT)((u + i0) % TROD), (UINT)((v + j0) % TROD), 0, 0, 0, 1 }; box.right = box.left + (i1 - i0); box.bottom = box.top + (j1 - j0); x->UpdateSubresource(wSnowT, 0, &box, out + (j0 * S + i0) * 2, S * 2, 0);
    }
}
static bool Snow(ID3D11DeviceContext* x, const WorldCb& w)             // once per picture. True if there are prints to be seen
{
    float t = w.eye[3]; if (wStay <= 0) { if (!wDents.empty()) SnowForget(); return false; }
    if (!wSnowT)
    {
        D3D11_TEXTURE2D_DESC d = { (UINT)TROD, (UINT)TROD, 1, 1, DXGI_FORMAT_R8G8_UNORM, { 1, 0 }, D3D11_USAGE_DEFAULT, D3D11_BIND_SHADER_RESOURCE | D3D11_BIND_RENDER_TARGET, 0, 0 };
        if (FAILED(dev->CreateTexture2D(&d, 0, &wSnowT)) || FAILED(dev->CreateShaderResourceView(wSnowT, 0, &wSnowS)) || FAILED(dev->CreateRenderTargetView(wSnowT, 0, &wSnowR))) { SnowGone(); wStay = 0; return false; } wBlank = true;
    }
    if (wBlank) { float none[4] = {}; x->ClearRenderTargetView(wSnowR, none); wBlank = false; }
    AcquireSRWLockExclusive(&gLock); std::vector<Dent> steps; steps.swap(wSteps); ReleaseSRWLockExclusive(&gLock); for (auto& d : steps) { d.born = t; d.seed = Roll(0, 6.28f); wDents.push_back(d); SnowPress(x, d.x, d.y, d.big); }
    size_t known = wFeet.size(); std::vector<char> used(known);
    for (int i = 0; i < (int)w.count[1]; i++)
    {
        if (w.look[i][3] < .5f || w.look[i][3] > 24.6f) continue; const float* p = w.who[i]; int k = -1; float best = 24 * 24;      // whoever was nearest to this place a moment ago; further away than that they were moved by the story and did not walk
        for (size_t f = 0; f < known; f++) if (!used[f]) { float a = p[0] - wFeet[f].x, b = p[1] - wFeet[f].y, r = a * a + b * b; if (r < best) { best = r; k = (int)f; } }
        if (k < 0) { wFeet.push_back({ p[0], p[1], p[2], STRIDE / 2, t, false, -9 }); continue; }
        used[k] = 1; Foot& f = wFeet[k]; float a = p[0] - f.x, b = p[1] - f.y, len = sqrtf(a * a + b * b); f.seen = t; if (len < .01f) continue; f.went = t; a /= len; b /= len; f.x = p[0]; f.y = p[1]; f.z = p[2]; f.walked += len;
        const float big = w.look[i][3] > 24.2f ? HEAVY : 1, stride = big > 1 ? 10.4f : STRIDE, wild = big > 1 ? .35f : 1;      // March.cs and TestRig.cs mark the machines that way
        while (f.walked >= stride)
        {
            f.walked -= stride; f.left = !f.left; float side = f.left ? 1.f : -1.f, s = side * STANCE * (big > 1 ? 2.0f : 1) + (Roll(-.75f, .75f) + .55f * sinf(wDents.size() * .47f)) * wild, on = f.walked + Roll(-2.1f, 2.1f) * wild, turn = (side * .14f + Roll(-.24f, .24f)) * wild, c = cosf(turn), e = sinf(turn), deep = 1 - Roll(0, .5f) * wild;      // toes point outwards a little, one step is longer than the next, one foot sinks in deeper
            wDents.push_back({ p[0] - a * on - b * s, p[1] - b * on + a * s - .5f, p[2], a * c - b * e, b * c + a * e, t, deep, big * (1 + Roll(-.12f, .07f) * wild), side, big > 1 ? 0 : std::max(0.f, Roll(-1.6f, 2.8f)), Roll(0, 6.28f), deep }); SnowPress(x, wDents.back().x, wDents.back().y, wDents.back().big);
        }
    }
    for (size_t f = 0; f < wFeet.size();) if (t - wFeet[f].seen > 1 || wFeet[f].seen > t) wFeet.erase(wFeet.begin() + f); else f++;
    for (int n = 0; n < 40 && !wDents.empty(); n++)                    // the wind fills them in, a few looked at in every picture
    {
        if (wTurn >= wDents.size()) wTurn = 0; Dent& d = wDents[wTurn]; if (d.born > t) d.born = t; if (wDents.size() > MOST && wTurn < wDents.size() - MOST && t - d.born < wStay) d.born = t - wStay; float left = 1 - (t - d.born - wStay) / FILL;
        for (auto& f : wFeet) if (t - f.went < .5f) { float a = d.x - f.x, b = d.y - f.y, ka = roundf(a / 1024), kb = roundf(b / 1024); if ((ka || kb) && fabsf(a - ka * 1024) < 120 && fabsf(b - kb * 1024) < 120) left = 0; }      // on a long march the picture begins to repeat: an old print is gone before somebody steps on its place again
        if (left <= 0) { float px = d.x, py = d.y, big = d.big; wDents.erase(wDents.begin() + wTurn); SnowPress(x, px, py, big); continue; } if (left * d.full < d.deep - .05f) { d.deep = left * d.full; SnowPress(x, d.x, d.y, d.big); } wTurn++;
    }
    return !wDents.empty();
}
