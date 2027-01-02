// Draws a rebuilt map with real lamps: every lamp lights the stones, throws shadows and flickers, and the people are lit where they stand.
// Units are original pixels, z is up.
#define LAMPS 24
#define PEOPLE 32
#define SKY 12
// What kind of place is drawn.  The desert has shaders of its own, built from the same file with DRY: so nothing else has to pay for it.  DRY=1 is the castle in the desert, DRY=2 the dunes as a battlefield (battle_dunes.py), DRY=3 the open desert that one rides through (ride_scene.py).
#ifdef DRY
#define DESERT true                                            // sand under a hot low sun, see castle_scene.py.  Dust then holds from 14 on the fans in its towers (the middle, how fast it turns) and in the last four the outline of the castle seen from above; Puff holds open fires: the foot and half the width.  The last of the sixteen movable things is none, but says how the castle dives: SUNK, DRIVE and so on
#define OUT true
#define HOME false
#if DRY == 2
#define FIGHT true
#else
#define FIGHT false
#endif
#define DUNES (DRY > 1)                                        // no castle: dunes up to the horizon, seen from low down
#define RIDE (DRY > 2)
#if DRY == 1
#define RUIN (PaneH.z)                                         // 1: the same desert after the end of the world: no sun, thick rusty clouds, and the wind never stops, see Ruin() in world.h
#else
#define RUIN 0.
#endif
#define WIDE 0.
#define FORGE false
#define HALL false
#define FIRES false
#define SUNNY 0.
#define MURK 0.
#define BURIED 0.
#define EARTH false
#define MOUNT false
#define LAIR false
#define MEADOW false
#define WATER -999.
#define EVE 0.
#define GLOOM 0.
#define REGAL false
#define COSY false
#define CABIN false
#define PORT false
#elif defined(HARBOUR)
#define PORT true                                              // a harbour town by day, see port_scene.py: a place under the open sky like the others, but with colours of its own, and material 14 is the water of its canals and of the sea
#define RUIN 0.
#define DESERT false
#define DUNES false
#define RIDE false
#define OUT true
#define HOME false
#define REGAL false
#define COSY false
#define CABIN false
#define FIGHT false
#define WIDE 0.
#define FORGE false
#define HALL false
#define EARTH false
#define MOUNT false
#define LAIR false
#define MEADOW true
#define WATER Live[3].w
#define WOODS (abs(WATER + 99) < .5)                            // the same country, but a clearing in the woods without any water, see lodge_scene.py: roofs of clay, and ShaftB says where a chimney smokes
#define FIRES false
#define SUNNY 0.
#define MURK 0.
#define BURIED 0.
#define EVE (saturate(Pane[0].w))
#define GLOOM (saturate(Pane[0].w - 1))
#else
#define PORT false
#define RUIN 0.
#define DESERT false
#define DUNES false
#define RIDE false
#define OUT (Count.w > .5 && Count.w < 1.5)                  // open sky instead of a cave
#define HOME (Count.w > 1.5)                                 // a room in a house
#define REGAL (HOME && PaneH.w > .5)                         // in the castle, see palace_kit.py
#define CABIN (COSY && PaneH.w > -2.5 && PaneH.w < -1.9)     // the cabin in the woods: stones of ochre, blue flowers
#define COSY (HOME && PaneH.w < -.5)                         // in a harbour town, see haven_kit.py: cream plaster, sandstone, brown bricks below.  How far below -1 says how much daylight fills the room, -3 is the old prison
#define FIGHT (More.y > .5)                                  // a battlefield: seen from low down and up close, brighter, with a lens of its own
#define WIDE (OUT && !FIGHT ? Pane[1].z : 0)                     // above 0: a wide plain in a snowstorm, and how deep the air is there
#define FORGE (OUT && !FIGHT && Pane[1].z < 0)                  // a city of iron at sunset, see vector_scene.py: burning sky, smog between the towers, metal that shines, sparks instead of snow.  Dust then holds the chimneys: where their smoke begins, and how wide it is
#define HALL (Count.w < .5 && !FIGHT && Live[1].w < 0)     // under a roof, but made of iron: a machine hall, see hall_scene.py
#define EARTH (Count.w < .5 && !FIGHT && Live[2].w > 1.5)    // a cave in warm brown rock where a spring rises, see south_kit.py.  What is ice elsewhere is water there
#define MOUNT (Count.w < .5 && !FIGHT && Live[2].w > 2.5)    // the caves of Mount Kolts: the same brown rock as outside, and trodden earth underfoot, see koltscave_parts.py
#define LAIR (Count.w < .5 && !FIGHT && Live[2].w > 3.5)     // the same rock where people live: slate underfoot, and wood that is drawn as finely as in the houses, see hide_parts.py
#define MEADOW (OUT && !FIGHT && Live[2].w > 1.5)         // a green hollow between brown cliffs instead of snow, see hollow_levels.py: material 5 is turf there, 15 is grass and leaves that move in the wind
#define WATER Live[3].w                                        // how high that water stands, far below everything where there is none
#define FIRES (FIGHT && Mov[0].w > 0)                        // a battlefield that burns.  Nothing moves there on its own, so Mov holds up to 24 fires, the furthest first, two rows each: the middle of the foot + half width, height + a number of its own
#define SUNNY (HOME ? saturate(PaneH.z) : 0)                   // in a house: 1 = it is day outside
#define MURK (HOME ? saturate(PaneH.z - 1) : 0)                // and 1 = that day is dull and foggy
#define BURIED (HOME ? saturate(-PaneH.z) : 0)                 // the castle is stuck under the sand: nothing comes in through the windows, and every flame is short of air
#define EVE (OUT && !FIGHT ? saturate(Pane[0].w) : 0)         // under the open sky: 0 = night, 1 = the sun is low, the day turns towards evening
#define GLOOM (OUT && !FIGHT ? saturate(Pane[0].w - 1) : 0)   // and 1 = thick clouds and fog instead of that sun
#endif
cbuffer W : register(b0)
{
    float4x4 VP, Inv; float4 Eye;                       // Eye.w = seconds
    float4 Size;                                        // 1/w, 1/h, w, h
    float4 Count;                                       // lamps, people, distance that is sharp, unused
    float4 ShaftA, ShaftB;                              // light from the hole above: position + power, foot + full angle
    float4 Lamp[LAMPS];                                 // position + power
    float4 Who[PEOPLE], Look[PEOPLE];                   // feet + half width of the body; height of the drawing, lean (tangent), half width of the drawing, height of the body (below 0: it is no person but a light of its own: -1 the spark of a save point, less the game's "!", -2 something that glows from inside and breathes, such as the frozen esper, -3 a pale light that wanders about and shines on everything near it, -4 a golden one; for those two the half width of the body is how strong they are)
    float4 Dust[46];                                    // where on the picture, size, brightness
    float4 Live[LAMPS];                                 // how bright each lamp burns right now (already part of its power), 1 for an open fire, 1 for cold light in a cave; the first one also says how much of the haze in the beam is left out
    float4x4 MoonVP; float4 Moon;                       // outdoors: direction to the moon, brightness
    float4x4 SkyVP[SKY]; float4 Sky[SKY];               // outdoors: soft light from all over the sky, direction and share
    float4 Pane[2], PaneH;                              // in a house: windows in walls that face us (middle, half width) and their half heights. The moon shines in through them
    float4 More;                                        // x: which movable parts are not there right now, one bit each (the open lid of a closed chest). On a battlefield y = 1 + how many of the last lamps shine white like the moon, z = how many lamps are warm (the others are cold light from crystals), w = brightness of the light all around
    float4 Lens, Haze;                                  // battlefield: how far from the sharp part the blur begins, how far it takes to grow, where the haze begins, how deep it is; colour of the haze, height at which the rock fades into the dark.  In a cave Lens.x = how many of the people are wandering lights
    float4 Mov[48];                                     // up to sixteen movable parts that turn or slide, three rows each: a point on the axis + number of the part (and a thousandth of its reach: what is further from that point stays where it is, so that all doors of a town can be one part), the axis + cosine, how far it slides + sine
    float4 Mood[2];                                     // a memory begins: how far the picture sways to the side, how many waves there are from top to bottom, where they are right now, how much brown there is; how much colour is left, how blurred it is, how dark it is towards the edges, how strong all of this is
    float4 Save[2];                                     // save points: the middle of the circle on the floor, and its radius (0 = none)
    float4 Puff[16];                                    // smoke that the game draws: where it leaves the chimney, how far it reaches (0 = no more of them)
};
cbuffer S : register(b1) { float4x4 LightVP; };
TextureCubeArray<float> Shade : register(t6); Texture2D Scene : register(t1); Texture2D<float> Depth : register(t0); Texture2D Sprites : register(t3); Texture2D GlowA : register(t4); Texture2D GlowB : register(t5); Texture2D Depth4 : register(t2); Texture2D<float> MoonS : register(t7); Texture2DArray<float> SkyS : register(t8);
SamplerComparisonState Cmp : register(s0); SamplerState Lin : register(s1); SamplerState Pt : register(s2);
static const float FAR = 320;
#define SUNK Mov[45].x                                         // how far it has gone down
#define DRIVE(east) ((east) ? Mov[47].x : Mov[45].y)            // how far a wing still has to go until it touches the core
#define PIT Mov[45].z                                          // how deep the sand lies around it
#define STIR Mov[46].x                                         // how much dust rises around the walls that go down
#define ROLL(east) ((east) ? Mov[47].y : Mov[46].y)             // and around a wing that drives
#define GONE Mov[46].z                                         // 1: there is no castle, only its hollow
#if defined(DRY) && DRY >= 2
#define DIVE false
#else
#define DIVE (Mov[45].w > 98)
#endif
#define BURNT(kind) (FIRES && (kind) > 23)                 // only there: on other battlefields 24 is the brass of a wheel that turns in the town
#define NEAR (OUT ? 4.6 : 1.6)

#define ATLAS (abs(WATER + 6.5) < .1)                          // the map of the world: whole countries in miniature, see target/atlas_land.py. It is told apart by the height of its sea
float hash(float3 p) { p = frac(p * float3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return frac((p.x + p.y) * p.z); }
float3 grad(float3 p) { p = frac(p * float3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return frac((p.xxy + p.yxx) * p.zyx) * 2 - 1; }
float perlin(float3 p)
{
    float3 i = floor(p), f = p - i, u = f * f * f * (f * (f * 6 - 15) + 10); float v[8]; [unroll] for (int k = 0; k < 8; k++) { float3 o = float3(k & 1, (k >> 1) & 1, k >> 2); v[k] = dot(grad(i + o), f - o); }
    return lerp(lerp(lerp(v[0], v[1], u.x), lerp(v[2], v[3], u.x), u.y), lerp(lerp(v[4], v[5], u.x), lerp(v[6], v[7], u.x), u.y), u.z);
}
float fbm(float3 p, int det) { float s = 0, a = 1, t = 0; [loop] for (int i = 0; i <= det; i++) { s += perlin(p) * a; t += a; a *= .5; p = p * 2 + 7.3; } return saturate(.5 + .62 * s / t); }

static const float3 RAMP[108] = {
    float3(.030,.022,.034), float3(.055,.040,.056), float3(.090,.064,.078), float3(.140,.098,.102), float3(.205,.145,.132), float3(.30,.215,.175),
    float3(.034,.035,.042), float3(.056,.057,.068), float3(.084,.085,.098), float3(.118,.118,.132), float3(.160,.160,.172), float3(.22,.22,.23),
    float3(.040,.022,.012), float3(.075,.042,.022), float3(.115,.066,.034), float3(.165,.098,.050), float3(.225,.140,.075), float3(.30,.20,.11),
    float3(.02,.02,.022), float3(.03,.03,.034), float3(.045,.046,.05), float3(.06,.06,.066), float3(.08,.08,.085), float3(.11,.11,.11),
    float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075),                                                   // 4 lit glass
    float3(.40,.47,.60), float3(.50,.57,.69), float3(.60,.67,.77), float3(.69,.75,.83), float3(.77,.82,.88), float3(.86,.89,.93),                                             // 5 snow
    float3(.020,.050,.060), float3(.034,.078,.090), float3(.052,.108,.120), float3(.074,.140,.152), float3(.104,.178,.186), float3(.150,.226,.230),                           // 6 slate
    float3(.110,.082,.056), float3(.155,.118,.080), float3(.200,.155,.106), float3(.245,.194,.134), float3(.290,.234,.166), float3(.340,.280,.205),                           // 7 plaster
    float3(.060,.036,.010), float3(.120,.074,.020), float3(.200,.126,.036), float3(.300,.196,.060), float3(.420,.290,.100), float3(.560,.420,.180),                           // 8 brass
    float3(.026,.030,.050), float3(.042,.048,.076), float3(.062,.070,.106), float3(.086,.096,.138), float3(.114,.126,.172), float3(.150,.162,.210),                           // 9 paving
    float3(.30,.21,.08), float3(.40,.29,.12), float3(.50,.37,.16), float3(.60,.45,.20), float3(.68,.52,.25), float3(.76,.60,.31),                                             // 10 painted sign board
    float3(.12,.15,.19), float3(.20,.24,.30), float3(.30,.36,.43), float3(.40,.47,.55), float3(.52,.59,.67), float3(.66,.73,.80),                                             // 11 steel
    float3(.070,.028,.018), float3(.125,.048,.028), float3(.185,.074,.042), float3(.250,.108,.060), float3(.320,.150,.085), float3(.400,.205,.125),                           // 12 brick
    float3(.060,.010,.014), float3(.115,.018,.022), float3(.175,.030,.032), float3(.240,.046,.042), float3(.310,.070,.056), float3(.390,.110,.080),                           // 13 red cloth
    float3(.300,.270,.230), float3(.390,.355,.305), float3(.480,.445,.390), float3(.570,.535,.475), float3(.660,.625,.560), float3(.740,.710,.650),                           // 14 linen
    float3(.012,.034,.022), float3(.022,.060,.038), float3(.036,.090,.056), float3(.054,.122,.076), float3(.080,.160,.100), float3(.120,.210,.135),                           // 15 green cloth
    float3(.010,.022,.085), float3(.018,.060,.190), float3(.030,.135,.330), float3(.070,.260,.480), float3(.190,.460,.640), float3(.480,.760,.860),                           // 16 crystal, only on battlefields
    float3(.012,.026,.018), float3(.026,.050,.034), float3(.048,.084,.055), float3(.080,.126,.074), float3(.132,.178,.078), float3(.215,.250,.088) };                         // 17 moss, only on battlefields: 17 on floor stones, 18 on rock, 19 leaves, 20 soft lumps
// The cave between Figaro and South Figaro: rock in violet and brown with ochre edges, slate underfoot, doorways of yellow sandstone
static const float3 EARTHEN[18] = {
    float3(.024,.017,.030), float3(.050,.032,.046), float3(.088,.054,.058), float3(.142,.087,.070), float3(.215,.134,.086), float3(.330,.205,.112),                           // 0 rock
    float3(.022,.025,.029), float3(.042,.048,.052), float3(.068,.077,.080), float3(.100,.111,.113), float3(.140,.153,.153), float3(.195,.208,.203),                           // 1 floor stones
    float3(.062,.038,.020), float3(.118,.076,.037), float3(.186,.122,.058), float3(.258,.174,.084), float3(.334,.232,.116), float3(.425,.306,.162) };                         // 9 cut sandstone
// Inside Mount Kolts: the rock of its cliffs, but it has never seen the sun, and the floor of earth
static const float3 CAVERN[12] = {
    float3(.026,.021,.017), float3(.054,.043,.031), float3(.098,.077,.051), float3(.158,.123,.078), float3(.238,.187,.117), float3(.350,.282,.180),                           // 0 rock
    float3(.034,.026,.017), float3(.060,.046,.028), float3(.092,.071,.042), float3(.128,.100,.059), float3(.170,.134,.080), float3(.226,.181,.110) };                         // 1 earth
// A green hollow by day
static const float3 MEAD[18] = {
    float3(.050,.034,.025), float3(.096,.064,.041), float3(.162,.110,.067), float3(.246,.172,.104), float3(.340,.250,.152), float3(.455,.350,.222),                           // 0 cliffs
    float3(.030,.052,.016), float3(.050,.084,.024), float3(.078,.124,.034), float3(.114,.172,.046), float3(.160,.228,.062), float3(.218,.288,.086),                           // 5 turf
    float3(.066,.044,.027), float3(.106,.072,.043), float3(.150,.105,.062), float3(.200,.143,.086), float3(.256,.188,.116), float3(.324,.246,.156) };                         // 5 where many feet have gone: earth
// Wood: the same small speckled pixels as on every stone, only drawn out along the trunk.  polish.py tells for every piece which way that is and where its middle lies, so dark year rings can run through it, and here and there a knot.
// Whole steps on a scale of six shades, 0 to 5, never anything in between
float grain(float3 p, float3 n, float4 st, out float3 tint)
{
    int a = (int)round(st.z * 255), b = (int)round(st.y * 255), way = a & 7; float worn = b >> 7; tint = 1; float3 o = floor(p * 2) * .5 + .25; if (!way) return floor((fbm(o * .42, 3) * .62 + fbm(o * .07 + 31, 2) * .34 + st.x * .20 + .065 - .44) / .085 + 1 + worn * .8);
    float3 d = way == 1 ? float3(1, 0, 0) : way == 2 ? float3(0, 1, 0) : way == 3 ? float3(0, 0, 1) : way == 4 ? float3(.7071, 0, .7071) : way == 5 ? float3(.7071, 0, -.7071) : way == 6 ? float3(0, .7071, .7071) : float3(0, .7071, -.7071);
    float3 e = way == 1 || way == 4 || way == 5 ? float3(0, 1, 0) : float3(1, 0, 0), f = cross(d, e), q = p - n * .12; float2 mid = float2(a >> 3, b & 31), c = floor(float2(dot(q, e), dot(q, f)) * 2) * .5 + .25, at = c - mid; at -= floor(at / 32 + .5) * 32;
    float l = floor(dot(q, d) * 2) * .5 + .25, id = hash(float3(mid, st.x * 255)), id2 = hash(float3(mid.yx + 41, st.x * 131 + 7)); float3 side = cross(n, d); float2 s = float2(dot(side, e), dot(side, f)); float across = length(s); s /= max(across, .01);
    bool laid = (COSY || LAIR) && n.z > .7 && abs(p.z - st.w * 255 + 120) < 2.5;                                            // a floor of boards: calmer pixels, and every board its own shade, as every slab of stone has
    float cell = floor(l / 54 + id * 7), luck = hash(float3(cell, id * 91, 3)); float2 k = float2(l - (cell + .25 + .5 * frac(luck * 17) - id * 7) * 54, dot(at, s) - (frac(luck * 53) - .5) * 4); float knot = luck > (laid ? .84 : .72) && across > .5 ? length(k * float2(.55, 1)) : 9;
    float ring = frac((length(at - float2(cos(id2 * 6.283), sin(id2 * 6.283)) * (3 + 8 * id) + 1.5 * perlin(float3(l * .04, id * 40, 1))) + l * (frac(id2 * 7) - .5) * .09 + 1.7 * exp(-knot * knot * .30)) / (1.7 + 1.1 * frac(id * 13)));
    float t = 3.8 + (laid ? .35 : 0) + (fbm(float3(l * .20, c * .46) + id * 23, 3) - .5) * (laid ? 5 : 7.3) + (fbm(float3(l * .05, c * .12) + id2 * 31, 2) - .5) * 4 + (st.x - .5) * 2.35 + (id - .5) * (laid ? 2.6 : .8) + worn * .8 - (ring > .62 ? .9 : 0);
    if (knot < 1.1) t -= 1.6; tint = lerp(float3(1.04, .985, .94), float3(.985, 1.00, 1.02), floor(id2 * 3) * .5); return floor(t);
}
float3 shade6(float3 a, float3 b, float t) { return lerp(a, b, t - floor(t)); }
#define SHADE(ramp, row, t) shade6(ramp[(row) * 6 + (int)clamp(t, 0, 4.98)], ramp[(row) * 6 + (int)clamp(t, 0, 4.98) + 1], clamp(t, 0, 4.98))
#ifdef HARBOUR
// South Figaro: brown stone, cream plaster between dark timber, slates as blue as the sea
static const float3 TOWN[72] = {
    float3(.052,.036,.028), float3(.088,.062,.046), float3(.130,.094,.069), float3(.178,.131,.096), float3(.232,.174,.128), float3(.300,.230,.172),                           // 0 the stones of the town wall
    float3(.115,.088,.060), float3(.175,.137,.095), float3(.245,.195,.138), float3(.320,.259,.186), float3(.400,.329,.240), float3(.490,.412,.308),                           // 1 copings, railings, kerbs
    float3(.040,.023,.013), float3(.068,.041,.023), float3(.102,.063,.036), float3(.143,.091,.053), float3(.192,.126,.075), float3(.255,.174,.107),                           // 2 timber
    float3(.018,.019,.022), float3(.030,.032,.036), float3(.046,.048,.053), float3(.066,.069,.075), float3(.092,.095,.102), float3(.130,.134,.140),                           // 3 iron
    float3(.020,.018,.018), float3(.028,.024,.023), float3(.037,.032,.030), float3(.048,.042,.039), float3(.062,.055,.050), float3(.080,.071,.065),                           // 12 joints and openings
    float3(.092,.054,.026), float3(.146,.090,.044), float3(.208,.132,.067), float3(.274,.180,.095), float3(.345,.234,.130), float3(.425,.300,.178),                           // 13 new wood: doors, crates, sign boards
    float3(.027,.046,.080), float3(.043,.074,.126), float3(.063,.107,.176), float3(.087,.144,.228), float3(.118,.188,.285), float3(.168,.248,.350),                           // 6 slates
    float3(.290,.232,.158), float3(.385,.318,.224), float3(.480,.408,.298), float3(.570,.494,.370), float3(.650,.576,.446), float3(.725,.656,.528),                           // 7 plaster
    float3(.066,.038,.013), float3(.122,.074,.024), float3(.192,.122,.040), float3(.272,.180,.062), float3(.360,.250,.096), float3(.470,.345,.155),                           // 8 brass
    float3(.060,.068,.078), float3(.094,.105,.117), float3(.132,.146,.159), float3(.174,.190,.202), float3(.220,.238,.248), float3(.278,.297,.304),                           // 9 slabs of the quays and of the wall
    float3(.034,.029,.031), float3(.058,.049,.050), float3(.086,.072,.070), float3(.118,.098,.092), float3(.155,.129,.117), float3(.202,.170,.151),                           // 10 cobbles
    float3(.040,.040,.038), float3(.068,.067,.062), float3(.102,.099,.090), float3(.140,.136,.122), float3(.184,.179,.160), float3(.240,.233,.208) };                         // 11 rough stone down to the water
static const float3 CLAY[6] = { float3(.090,.032,.016), float3(.150,.054,.022), float3(.225,.084,.031), float3(.310,.122,.043), float3(.405,.172,.062), float3(.520,.250,.100) };      // and roof tiles of burnt clay
float3 turf(float3 q, float worn);
static const float3 STEPPE[6] = { float3(.058,.078,.022), float3(.084,.110,.029), float3(.114,.147,.038), float3(.148,.187,.050), float3(.190,.230,.066), float3(.245,.285,.092) };
static const float3 DUNES_[6] = { float3(.200,.124,.056), float3(.255,.163,.074), float3(.310,.204,.096), float3(.365,.247,.121), float3(.425,.296,.152), float3(.500,.362,.196) };
static const float3 STRAND[6] = { float3(.145,.104,.060), float3(.195,.145,.087), float3(.250,.190,.117), float3(.310,.241,.152), float3(.375,.298,.195), float3(.450,.367,.250) };
float4 atlas(float3 p, float3 n, float4 st)      // st: how much steppe, how much desert, how much bare rock
{
    float3 q = floor(p * 2) * .5 + .25, c = 0; float wide = fbm(q * .012 + 40, 2), mid = fbm(q * .085 + 3, 2), fine = hash(q) - .5, soft = .46 * (mid - .5) + .16 * fine, v; int k;
    float sand = smoothstep(.42, .58, st.y + soft * .8), low = p.z + 2.2 * (mid - .5) + .8 * fine, beach = smoothstep(.1, -1.0, low), steep = smoothstep(.62, .86, 1.22 - n.z + .34 * (mid - .5) + .10 * fine), bare = saturate(st.z) * smoothstep(.20, .46, steep * .8 + st.z * .55 - .25 + .30 * (mid - .5)); bare = max(bare, step(.97, st.z));
    [branch] if (sand < .99 && beach < .99 && bare < .99)                                  // meadows and steppe, and bare earth here and there
    {
        v = fbm(q * .50, 2) * .42 + wide * .50 + fine * .10 + .02; k = v < .36 ? 0 : min(1 + (int)((v - .36) / .07), 5); c = lerp(MEAD[6 + k] * float3(.82, .86, .76), STEPPE[k], smoothstep(.34, .66, st.x + soft * 1.5));
        float earth = smoothstep(.60, .74, fbm(q * .030 + 77, 2) + .30 * (mid - .5) + .08 * fine); c = lerp(c, MEAD[13 + min(k, 4)], earth * .55);
    }
    [branch] if (sand > .01) { float w = .50 + .5 * sin(q.y * .62 + q.x * .16 + 7 * fbm(float3(q.xy * .022, 3), 2)), much = smoothstep(.36, .62, fbm(float3(q.xy * .017 + 40, 6), 2)); v = .44 + (wide - .5) * .8 + (w - .5) * .34 * much + (mid - .5) * .20 + fine * .10; k = clamp((int)(v * 6), 0, 5); c = lerp(c, DUNES_[k], sand); }      // the desert and its ripples
    [branch] if (beach > .01) { k = clamp((int)((.52 + (mid - .5) * .9 + fine * .2) * 6), 0, 5); float3 b = STRAND[k]; if (p.z < WATER + 1.6 + 1.4 * (mid - .5)) b *= .55; b *= lerp(float3(.06, .24, .30), 1, exp(min(p.z - WATER, 0) / 7)); c = lerp(c, b, beach); }      // beaches, wet where the waves have just been
    [branch] if (bare > .01)
    {
        float lay = fbm(float3(q.xy * .016, q.z * .16) + 5, 1), crack = fbm(float3(q.xy * .30, q.z * .045) + 3, 2); v = fbm(q * .42, 3) * .46 + crack * .24 + lay * .14 + (fbm(q * .035 + 21, 2) - .5) * .46 + .14 + fine * .05 + .0010 * max(p.z, 0) - .05 * steep; { float chip = perlin(q * .30 + 9); if (chip > .38) v -= .09; else if (chip < -.44) v += .07; }
        k = v < .40 ? 0 : min(1 + (int)((v - .40) / .070), 5); float3 r = MEAD[k] * .80 * lerp(float3(1.02, .99, .95), float3(.92, .97, 1.10), smoothstep(30, 110, p.z + 40 * (wide - .5))); c = lerp(c, r, bare);
    }
    [branch] if (p.z > 30) { float line_ = 86 + 34 * (fbm(q * .018 + 9, 2) - .5) * 2, snow = smoothstep(-5, 7, p.z - line_ + 26 * (n.z - .62) + 12 * (mid - .5) + 4 * fine) * smoothstep(.28, .44, n.z + .16 * (mid - .5)); c = lerp(c, float3(.66, .72, .82) * (.90 + .14 * hash(q + 3)), snow); }      // and snow on what is high
    return float4(c, 0);
}
float4 harbour(float3 p, float3 n, float4 st, int kind)      // w = how much it shines
{
    float paintOf = st.y; float3 q = floor(p * 2) * .5 + .25; kind = min(kind, 15);
    [branch] if (kind == 15)
    {
        if (st.z > .66) return float4((st.z > .85 ? float3(.80, .74, .66) : st.z > .75 ? float3(.72, .17, .20) : float3(.78, .40, .44)) * (.55 + .45 * st.y), 0);      // petals
        [branch] if (ATLAS && st.y > .0) { bool fir_ = st.z < .2, rust = st.x > .96 && !fir_; float t = saturate(st.x * .8 + .5 * fbm(q * .012 + 40, 1) - .2), b = saturate(st.y + .34 * (hash(q) - .5)); float3 a = fir_ ? float3(.008, .022, .013) : rust ? float3(.060, .022, .008) : lerp(float3(.012, .028, .009), float3(.026, .040, .011), t), d = fir_ ? float3(.042, .090, .040) : rust ? float3(.330, .140, .036) : lerp(float3(.070, .125, .026), float3(.165, .195, .046), t); int k = clamp((int)(b * 5), 0, 4); return float4(lerp(a, d, k / 4.), 0); }
        float t = saturate(st.x * .60 + fbm(q * .021 + 40, 2) * .55 - .14); if (st.z < .2) return float4(lerp(lerp(float3(.010, .028, .016), float3(.022, .050, .024), t), lerp(float3(.040, .088, .040), float3(.088, .150, .060), t), WOODS ? saturate(st.y + .9 * (hash(q) - .5) * (.25 + st.y)) : st.y), 0);      // firs; close by one sees their needles
        return float4(lerp(lerp(float3(.034, .072, .020), float3(.074, .132, .030), t), lerp(float3(.125, .215, .046), float3(.275, .360, .088), t), st.y) * lerp(.60, 1.15, st.y), 0);
    }
    if (kind == 5) { [branch] if (ATLAS) return atlas(p, n, st); return float4(turf(q, st.y), 0); }
    float wide = fbm(q * .055 + 31, 2), v; float3 tint = 1; [branch] if (kind == 2 || kind == 13) { v = .315 + .09 * grain(p, n, st, tint); st.y = st.y > .5; } else v = fbm(q * .42, 3) * .58 + wide * .30 + (st.x - .5) * .40 + .10 + st.y * .11 + (st.z - .5) * .10;
    if (kind == 7) v = .44 + (fbm(q * .16 + st.z * 9, 3) - .5) * .62 + (st.x - .5) * .22 + (hash(q) - .5) * .06 - .26 * smoothstep(.56, .74, fbm(float3((q.x + q.y) * .22, 5, q.z * .035), 2));      // limewash, with the marks the rain has left
    int k = v < .36 ? 0 : min(1 + (int)((v - .36) / .09), 5), row = kind == 12 ? 4 : kind == 13 ? 5 : kind; float3 c = TOWN[row * 6 + k] * tint; [branch] if (ATLAS) { if (kind == 1 && st.y > .95) c *= float3(.86, .68, .42); if (kind == 7 && st.y > .8) { float g = smoothstep(.36, .64, fbm(float3((q.x + q.y) * .30, 3, q.z * .09), 3)); c *= lerp(float3(.50, .48, .46), float3(.24, .22, .215), g); } if (kind == 0 && st.y > .6) c = lerp(c, dot(c, float3(.30, .59, .11)) * float3(1.02, .95, 1.04) * 1.55, .78); else if (kind == 3 && st.y > .6) { float r = smoothstep(.34, .66, fbm(float3(q.x * .35 + st.z * 9, q.y * .35, q.z * .12), 3) + .30 * (st.x - .5)); c = lerp(c * float3(.95, .84, .78), float3(.120, .052, .028) * (.55 + .22 * k), r * .85); } if (kind == 6 && st.z > .5) c = CLAY[k] * float3(.95, .78, .80) * lerp(.72, 1.05, st.x); } [branch] if (WOODS) { if (kind == 6) c = CLAY[k] * lerp(.80, 1.18, st.x); else if (kind == 1) c *= float3(.98, .84, .60); } float shine = kind == 8 ? .8 : kind == 3 ? .3 : kind == 6 ? .16 : kind == 9 ? .05 : 0;
    if (kind == 10) { if (st.z > .93) c = float3(.190, .140, .070) * (.50 + .15 * k); else c *= lerp(float3(.94, .97, 1.08), float3(1.10, 1.01, .90), st.z); }                                                                    // one cobble in fifteen is of ochre
    int coat = kind == 13 ? ((int)round(paintOf * 255) >> 5) & 3 : 0; if (coat > 0) { float3 paint = coat == 3 ? float3(.060, .125, .215) : coat == 2 ? float3(.560, .520, .430) : float3(.300, .085, .050); c = lerp(paint * (.66 + .11 * k), c * .8, smoothstep(.60, .68, fbm(float3(q.xy * .20, q.z * .5) + 7, 3) + .10 * st.y)); }      // painted planks of the boats, worn through here and there
    if (kind == 6) { c *= lerp(float3(.86, .92, 1.0), float3(1.10, 1.06, 1.02), st.z); float m = smoothstep(.60, .74, fbm(q * .075 + 12, 2) + .10 * (fbm(q * .6, 1) - .5)); c = lerp(c, float3(.095, .120, .060) * (.6 + .2 * k), m * .40); }      // a little lichen
    if (kind == 0 || kind == 11 || kind == 1 || kind == 9) { c *= lerp(float3(.92, .95, 1.07), float3(1.10, 1.02, .91), st.z); float chip = perlin(q * .55 + st.z * 17); if (chip > .36) c *= .66; else if (chip < -.42) c *= 1.18; }
    if (kind == 8) { float g = smoothstep(.56, .72, fbm(float3((q.x + q.y) * .3, 8, q.z * .06), 2)); c = lerp(c, float3(.085, .175, .140) * (.55 + .15 * k), g * .45); shine *= 1 - .6 * g; }
    if (kind == 13 || kind == 7) { if (WATER > -900 && p.z < 1) c *= lerp(.55, 1, smoothstep(.2, 2.6, p.z - WATER + .8 * (fbm(float3((q.x + q.y) * .2, 2, q.z * .2), 2) - .5))); }                      // boats are scrubbed: only wet at the waterline
    else [branch] if (WATER > -900 && p.z < 1)                                                                          // below the edge of the quays everything is damp, and green where the water reaches it
    {
        float up = p.z - WATER + 2.2 * (fbm(float3((q.x + q.y) * .11, 2, q.z * .1), 2) - .5); c = lerp(c, float3(.036, .058, .024) * (.5 + .28 * k), smoothstep(6.5, 1.5, up) * .80); c *= lerp(.52, 1, smoothstep(1.2, 4.5, up)); if (up < -1) c *= lerp(float3(.55, .72, .66), 1, exp(up / 9));
    }
    else if ((kind == 0 || kind == 11) && abs(n.z) < .5) c *= 1 - .26 * smoothstep(.54, .72, fbm(float3((q.x + q.y) * .16, 5, q.z * .022), 2));
    return float4(c, shine);
}
#endif
float3 turf(float3 q, float worn)      // worn: 0 to 1, how much of the grass has been trodden away
{
    float v = fbm(q * .50, 2) * .50 + fbm(q * .021 + 40, 2) * .46 + (hash(q) - .5) * .10; int k = v < .40 ? 0 : min(1 + (int)((v - .40) / .07), 5); float bare = smoothstep(.34, .66, worn * 1.1 + 1.15 * (fbm(q * .13 + 9, 2) - .5) + .22 * (hash(floor(q)) - .5)) * step(.02, worn);
    float3 e = MEAD[12 + k]; if (hash(floor(q * .8) + 5) > .965) e *= 1.5; return lerp(MEAD[6 + k], e, bare);
}
float3 meadow(float3 p, float3 q, float4 st, int kind)
{
    [branch] if (kind == 15)
    {
        if (st.z > .66) return (st.z > .85 ? float3(.78, .76, .70) : st.z > .75 ? float3(.80, .56, .08) : float3(.38, .26, .62)) * (.55 + .45 * st.y);      // petals
        float t = saturate(st.x * .60 + fbm(q * .021 + 40, 2) * .55 - .14); return lerp(lerp(float3(.040, .078, .022), float3(.086, .146, .034), t), lerp(float3(.150, .235, .052), float3(.330, .400, .100), t), st.y) * lerp(.60, 1.15, st.y);
    }
    if (kind == 5) return turf(q, st.y); float v = fbm(q * .42, 3) * .40 + fbm(float3(q.xy * .30, q.z * .045) + 3, 2) * .44 + st.x * .20 + st.y * .04 + st.z * .13 - .05; int k = v < .42 ? 0 : min(1 + (int)((v - .42) / .085), 5);      // rain has drawn long furrows down the cliffs
    return kind == 9 ? EARTHEN[12 + k] : MEAD[k] * (kind == 1 ? float3(.92, .97, 1.05) : 1);
}
// The iron city has colours of its own: six for each material, from the darkest to the brightest
static const float3 PLATE[72] = {
    float3(.030,.018,.018), float3(.048,.028,.026), float3(.070,.041,.036), float3(.095,.057,.048), float3(.125,.077,.062), float3(.160,.100,.080),                           // 0 walls of the city far below
    float3(.016,.014,.016), float3(.028,.024,.026), float3(.044,.038,.040), float3(.064,.056,.056), float3(.090,.080,.077), float3(.125,.112,.106),                           // 1 oily machines
    float3(.044,.017,.010), float3(.082,.031,.016), float3(.130,.050,.024), float3(.185,.075,.036), float3(.250,.110,.054), float3(.330,.160,.085),                           // 2 rust
    float3(.026,.021,.019), float3(.046,.037,.031), float3(.072,.058,.047), float3(.104,.084,.067), float3(.145,.119,.095), float3(.205,.170,.138),                           // 3 dark plates
    float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075),                                                   // 4 lit glass
    float3(.012,.010,.010), float3(.018,.015,.015), float3(.026,.022,.022), float3(.036,.030,.030), float3(.048,.041,.040), float3(.064,.055,.053),                           // 5 openings and soot
    float3(.052,.030,.044), float3(.088,.052,.072), float3(.130,.080,.104), float3(.180,.115,.142), float3(.240,.160,.188), float3(.320,.225,.255),                           // 6 the plates of the gates
    float3(.060,.050,.046), float3(.095,.080,.073), float3(.135,.115,.104), float3(.180,.155,.140), float3(.230,.200,.182), float3(.290,.255,.235),                           // 7 bare sheet metal
    float3(.085,.034,.017), float3(.160,.064,.029), float3(.250,.104,.047), float3(.350,.155,.071), float3(.460,.220,.110), float3(.600,.320,.180),                           // 8 copper
    float3(.052,.037,.039), float3(.082,.060,.061), float3(.118,.088,.088), float3(.158,.120,.117), float3(.204,.158,.152), float3(.262,.208,.198),                           // 9 floor plates
    float3(.170,.120,.102), float3(.230,.168,.142), float3(.295,.222,.187), float3(.365,.282,.238), float3(.440,.348,.296), float3(.530,.430,.370),                           // 10 the worn way in the middle of the floor
    float3(.100,.084,.080), float3(.152,.130,.122), float3(.215,.186,.172), float3(.290,.254,.234), float3(.375,.332,.305), float3(.480,.430,.395) };                         // 11 steel
// The desert castle: grey violet stone and golden sand
static const float3 RUST = float3(.90, .74, .81);               // what the end of the world has done to the colour of that sand
static const float3 DUNE[78] = {
    float3(.046,.039,.050), float3(.072,.062,.078), float3(.104,.091,.111), float3(.142,.126,.149), float3(.186,.168,.192), float3(.245,.225,.248),                           // 0 walls
    float3(.098,.087,.098), float3(.142,.128,.141), float3(.192,.175,.189), float3(.248,.228,.242), float3(.308,.287,.300), float3(.380,.358,.368),                           // 1 cut stone
    float3(.040,.022,.012), float3(.075,.042,.022), float3(.115,.066,.034), float3(.165,.098,.050), float3(.225,.140,.075), float3(.30,.20,.11),                               // 2 wood
    float3(.016,.016,.019), float3(.027,.026,.031), float3(.041,.040,.046), float3(.058,.056,.064), float3(.080,.078,.087), float3(.110,.107,.117),                           // 3 iron
    float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075), float3(1,.36,.075),                                                   // 4 lit glass
    float3(.275,.156,.066), float3(.335,.198,.087), float3(.395,.241,.110), float3(.455,.287,.137), float3(.515,.336,.169), float3(.585,.398,.213),                           // 5 sand
    float3(.072,.059,.053), float3(.106,.088,.078), float3(.145,.122,.107), float3(.190,.162,.142), float3(.240,.208,.182), float3(.300,.265,.233),                           // 6 broken slabs on the roofs
    float3(.190,.171,.158), float3(.258,.235,.217), float3(.332,.305,.282), float3(.408,.379,.351), float3(.488,.457,.425), float3(.570,.540,.505),                           // 7 pale stone and frames
    float3(.066,.028,.013), float3(.125,.055,.025), float3(.200,.092,.041), float3(.285,.139,.064), float3(.385,.202,.099), float3(.500,.290,.155),                           // 8 bronze
    float3(.036,.030,.042), float3(.057,.048,.065), float3(.083,.071,.093), float3(.115,.100,.126), float3(.153,.135,.165), float3(.200,.180,.212),                           // 9 cobbles
    float3(.008,.026,.056), float3(.012,.046,.094), float3(.020,.074,.138), float3(.032,.108,.188), float3(.052,.148,.242), float3(.088,.200,.305),                           // 10 blue cloth
    float3(.078,.083,.093), float3(.120,.127,.140), float3(.172,.181,.197), float3(.235,.246,.264), float3(.310,.323,.343), float3(.405,.420,.440),                           // 11 steel
    float3(.004,.004,.006), float3(.007,.006,.009), float3(.010,.009,.013), float3(.014,.012,.017), float3(.019,.017,.022), float3(.026,.023,.029) };                         // 12 openings and joints
// The rooms inside the castle: cut stone, slabs as brown as the sand, blue cloth, violet steel.  Everything else is as in other houses
static const float3 ROYAL[36] = {
    float3(.048,.040,.040), float3(.075,.063,.061), float3(.108,.092,.087), float3(.147,.127,.119), float3(.192,.168,.156), float3(.248,.221,.205),                           // stone: walls
    float3(.098,.086,.081), float3(.145,.128,.119), float3(.198,.177,.164), float3(.258,.233,.216), float3(.322,.294,.274), float3(.400,.370,.346),                           // cobble: cut pale stone
    float3(.030,.024,.034), float3(.052,.041,.057), float3(.080,.064,.085), float3(.116,.094,.120), float3(.160,.132,.163), float3(.220,.187,.222),                           // snow: the steel of the gates
    float3(.008,.026,.056), float3(.012,.046,.094), float3(.020,.074,.138), float3(.032,.108,.188), float3(.052,.148,.242), float3(.088,.200,.305),                           // slate: blue cloth
    float3(.075,.044,.028), float3(.108,.064,.040), float3(.146,.088,.055), float3(.188,.116,.073), float3(.234,.148,.095), float3(.290,.190,.126),                           // paving: slabs
    float3(.050,.029,.025), float3(.077,.045,.038), float3(.108,.065,.055), float3(.143,.089,.076), float3(.182,.117,.100), float3(.230,.152,.131) };                         // brick: slabs and bricks deep below
// The rooms of the harbour town, and behind them the same materials in the old prison below it
static const float3 HAVEN[72] = {
    float3(.034,.028,.040), float3(.062,.051,.062), float3(.100,.083,.088), float3(.150,.126,.118), float3(.208,.178,.158), float3(.285,.250,.215),                           // stone: rough stones.  As in every picture made of pixels the dark steps lean to violet and the light ones to gold
    float3(.050,.036,.040), float3(.090,.066,.058), float3(.140,.107,.082), float3(.198,.156,.112), float3(.262,.212,.150), float3(.335,.280,.200),                           // cobble: sandstone, as on the quays
    float3(.110,.064,.030), float3(.195,.120,.044), float3(.300,.195,.070), float3(.410,.282,.105), float3(.515,.368,.150), float3(.630,.475,.215),                           // snow: straw
    float3(.034,.017,.020), float3(.064,.033,.027), float3(.102,.056,.036), float3(.148,.085,.050), float3(.200,.120,.070), float3(.262,.165,.100),                           // slate: the brown bricks of the cellars
    float3(.078,.057,.056), float3(.118,.090,.080), float3(.164,.130,.106), float3(.214,.175,.137), float3(.268,.224,.170), float3(.330,.282,.212),                           // plaster
    float3(.026,.024,.038), float3(.048,.044,.064), float3(.080,.073,.092), float3(.118,.108,.120), float3(.160,.148,.150), float3(.212,.198,.190),                           // paving: flagstones
    float3(.044,.032,.032), float3(.072,.054,.052), float3(.105,.081,.077), float3(.142,.112,.106), float3(.185,.149,.140), float3(.240,.198,.186),
    float3(.085,.066,.062), float3(.126,.101,.095), float3(.172,.141,.132), float3(.224,.187,.175), float3(.282,.240,.225), float3(.350,.304,.286),
    float3(.120,.080,.032), float3(.185,.126,.050), float3(.255,.180,.075), float3(.330,.238,.105), float3(.400,.300,.140), float3(.490,.380,.195),
    float3(.042,.022,.013), float3(.072,.039,.022), float3(.105,.059,.034), float3(.142,.083,.048), float3(.185,.112,.067), float3(.240,.152,.095),
    float3(.120,.096,.070), float3(.158,.128,.094), float3(.198,.162,.120), float3(.240,.198,.148), float3(.284,.236,.179), float3(.332,.280,.216),
    float3(.050,.036,.034), float3(.078,.058,.054), float3(.110,.084,.077), float3(.146,.114,.104), float3(.186,.149,.136), float3(.235,.193,.178) };
static const float3 BLOOM[6] = { float3(.006,.070,.260), float3(.010,.140,.460), float3(.018,.250,.680), float3(.035,.400,.880), float3(.090,.580,1.02), float3(.260,.760,1.10) };      // blue petals
// every triangle says what it is made of (0-15) and to which movable part it belongs (1-15, 0 = always there).  Both share one signed byte, so the parts from 8 up arrive as negative numbers
int code(float4 n) { int v = (int)round(n.w * 127); return v < 0 ? v + 256 : v; }
int what(float4 n) { return FIGHT ? code(n) : code(n) & 15; }
bool gone(float4 n) { int k = code(n) >> 4; return !FIGHT && k && (((uint)More.x >> k) & 1); }
// where a movable part is right now: a lever turns, a door of rock sinks.  The same sum in every pass, or the passes would not line up
float3 turned(float3 v, float4 axis, float s) { precise float3 q = v * axis.w + cross(axis.xyz, v) * s + axis.xyz * dot(axis.xyz, v) * (1 - axis.w); return q; }
int mover(float3 p, float4 n) { int k = code(n) >> 4; if (FIGHT || !k) return -1; [loop] for (int m = 0; m < 16; m++) { float w = Mov[m * 3].w; if ((int)w == k && (frac(w) < .0005 || length(p - Mov[m * 3].xyz) < frac(w) * 1000)) return m; } return -1; }
// how far a place lies outside the castle, seen from above, and in which direction the castle is
static const float TOP[4] = { 178, 250, 150, 134 };      // how high its four pieces are: halls and wings, keep, side doors, gatehouse
float outline(float2 p, out float2 to, bool there = false)      // there: only pieces that can still be seen count
{
    float all = 0; to = 0; [unroll] for (int i = 42; i < 46; i++) { float2 q = clamp(p, Dust[i].xy + 14, Dust[i].zw - 14) - p; float d = length(q), w = exp(-d * .075) * (there ? saturate((TOP[i - 42] + 34 - SUNK) / 60) : 1); all += w; to += w * (d > .01 ? q / d : 0); }
    to /= max(all, 1e-9); return max(-log(max(all, 1e-20)) / .075 - 12 + 7 * sin(p.x * .043 + 1.7 * sin(p.y * .031)) * sin(p.y * .047 + 1.3 * sin(p.x * .027 + 2)), 0);
}
// Where the castle goes down the sand slides after it.  Low down around the walls it lies in a hollow, and small waves run inwards.  st.y: how high the wind has heaped it against a wall, st.z: against which one (a quarter: the west wing, a half: the east wing); that heap collapses when the wall drives away
// how much of the heap at a wall is left: it collapses when the wall drives away or sinks
float heap(float4 st) { return DIVE ? st.y * (1 - saturate(st.z > .15 && st.z < .6 ? max((64 - DRIVE(st.z > .38)) / 40, SUNK / 12) : SUNK / 12)) : st.y; }
float give(float2 p)
{
    float2 to; float d = outline(p, to); return STIR * .85 * exp(-d / 34) * sin(d * .42 + Eye.w * 7 + 1.4 * sin(p.x * .07 + p.y * .05)) - PIT * exp(-d / 26) * (1 + .10 * sin(p.x * .13) * sin(p.y * .11 + 2));
}
float3 spun(float3 p, float4 st, inout float3 n)      // the fans turn on their own, and wherever their tower goes they go with it
{
    precise float3 q = p; int i = (int)round(st.w * 255); [branch] if (DESERT && i < 28 && Dust[14 + i].w != 0) { float a = Eye.w * Dust[14 + i].w, c = cos(a), s = sin(a); precise float2 d = p.xy - Dust[14 + i].xy; q.xy = Dust[14 + i].xy + float2(d.x * c - d.y * s, d.x * s + d.y * c); n = float3(n.x * c - n.y * s, n.x * s + n.y * c, n.z); } return q;
}
float3 moved(float3 p, float4 n) { precise float3 q = p; int m = mover(p, n); [branch] if (m >= 0) q = Mov[m * 3].xyz + turned(p - Mov[m * 3].xyz, Mov[m * 3 + 1], Mov[m * 3 + 2].w) + Mov[m * 3 + 2].xyz; return q; }
float3 facing(float3 p, float4 n) { float3 q = n.xyz; int m = mover(p, n); [branch] if (m >= 0) q = turned(q, Mov[m * 3 + 1], Mov[m * 3 + 2].w); return q; }
float3 skin(float3 p, float3 n, float4 st, int kind)
{
    bool leaf = FIGHT && kind > 18; float moss = 0; if (leaf) kind = 17; else if (FIGHT && kind > 16) { kind = 18 - kind; float worn = st.y > .496; moss = (st.y - .5 * worn) * 2; st.y = worn; }      // how much moss lies here shares a number with the worn edges
    float ground = st.w > .998 ? 0 : st.w * 255 - 120, sunk = st.w > .998 ? 1 : lerp(1, .03, saturate((ground - 16 - p.z) / 80));        // height of the floor nearby: in a cave the rock goes dark high above it and far below it
    float3 q = floor(p * 2) * .5 + .25; float v = 0;
    [branch] if ((HOME && (kind == 2 || COSY)) || (LAIR && kind == 2))                                                                    // wood in every house, and everything in the rooms of the harbour town
    {
        float t, up = p.z - ground; float3 tint = 1; [branch] if (kind == 2) t = grain(p, n, st, tint);
        else if (kind == 7)                                                                                      // old limewash: laid on with a trowel, smoke and damp on it, many shoulders against it, fine cracks
        {
            t = 3.75 + (fbm(q * float3(.20, .20, .40) + st.z * 9, 2) - .5) * 4.2 + (fbm(q * .05 + 31, 2) - .5) * 3 - 1.4 * smoothstep(.52, .70, fbm(q * .045 + 17, 2)) - 1.3 * smoothstep(15, 2, up + 9 * fbm(q * .30 + 5, 1)) - (hash(q + 7) > .965 ? 1 : 0);
            if (abs(fbm(q * .055 + 60, 2) - .5) < .0055 && fbm(q * .021 + 80, 1) > .50) t -= 2;
        }
        else t = (fbm(q * .42, 3) * .62 + fbm(q * .07 + 31, 2) * .34 + st.x * .20 + st.y * .07 + st.z * .13 - .44) / .085 + 1;      // the same pixels as on every stone of Narshe
        t = max(floor(t), 0); int b = kind < 2 ? kind : kind > 4 && kind < 8 ? kind - 3 : kind == 9 ? 5 : -1; if (!COSY || kind == 2) b = -1; [branch] if (CABIN) { if (kind == 6) return BLOOM[clamp((int)(st.x * 4 + st.y * 1.4 + hash(q) * 1.2), 0, 5)]; if (kind == 1) tint = float3(1.27, .98, .56); }
        return (b < 0 ? SHADE(RAMP, kind, t) : SHADE(HAVEN, b + (PaneH.w < -2.5 ? 6 : 0), t)) * tint * (LAIR ? sunk : COSY ? lerp(1, .12, saturate((up - 30) / 44)) : REGAL ? lerp(1, .20, saturate((up - 62) / 34)) : lerp(1, .22, saturate((up - 44) / 24)));      // between the rooms it is black, and high up the walls it gets dark
    }
    v = fbm(q * .42, 3) * .62 + fbm(q * .07 + 31, 2) * .34 + st.x * .20 + st.y * .07 + st.z * .13;
    [branch] if (REGAL) { int a = v < .44 ? 0 : min(1 + (int)((v - .44) / .085), 5), b = kind < 2 ? kind : kind == 5 ? 2 : kind == 6 ? 3 : kind == 9 ? 4 : kind == 12 ? 5 : -1; return (b < 0 ? RAMP[kind * 6 + a] : ROYAL[b * 6 + a]) * lerp(1, .20, saturate((p.z - ground - 62) / 34)); }      // higher halls: the dark begins further up
    [branch] if (MEADOW && (kind < 2 || kind == 5 || kind == 9 || kind == 15)) return meadow(p, q, st, kind);
    if (kind == 5) v = .60 + fbm(q * float3(.10, .16, .3), 2) * .34 - .17 + (st.x - .5) * .16 + (hash(q) - .5) * .05;                                     // snow: broad, soft, a grain here and there
    int k = v < .44 ? 0 : min(1 + (int)((v - .44) / .085), 5); float3 c = RAMP[kind * 6 + k]; if (kind == 5 && hash(q * 1.7 + 3) > .9965) c = 1.5;
    if (HOME) return c * lerp(1, .22, saturate((p.z - ground - 44) / 24));                                      // between the rooms it is black, and high up the walls it gets dark
    if (kind == 0 && OUT) return c * lerp(lerp(float3(.86, .92, 1.18), float3(.72, .90, 1.08), EVE), float3(.76, .76, .79), GLOOM);
    if (FIGHT && kind == 16)                                                                                     // crystals: every one has its own blue, cyan or violet, with veins and bright edges
    {
        float g = st.x * 4.4 + fbm(q * .55 + st.z * 9, 1) * 1.7 - 1.35 + st.z * 1.1; k = clamp((int)g, 0, 5); c = RAMP[96 + k]; float grey = dot(c, float3(.25, .5, .25)); return st.y > .82 ? lerp(c, float3(.95, .52, 1.45) * grey, .8) : st.y > .55 ? c * float3(1.2, .80, 1.05) : c;
    }
    if (FIGHT && !OUT)                                                                                          // the rock of the map, seen up close: ore in it, dark between the stones (st.w = how open the place is), black high up
    {
        if (kind == 0 && fbm(q * .9 + 11, 0) * fbm(q * .12 + 5, 1) > .47) c = float3(.30, .15, .065);
        [branch] if (moss > .02) { float m = moss + (fbm(q * .13 + 40, 2) - .5) * 1.5 + (fbm(q * .75 + 9, 1) - .5) * .7; if (m > .5) c = RAMP[102 + clamp((int)((.47 + (fbm(q * .17 + 70, 2) - .5) * 1.25 + (fbm(q * .8 + 20, 0) - .5) * .42 + (hash(q) - .5) * .16 + (m - .75) * .30) * 5.6 - .1), 0, 5)]; else c *= lerp(1, .62, smoothstep(.30, .5, m)); }      // and it is damp and dark around it
        return c * (.80 + .40 * fbm(q * 1.35 + 60, 0)) * st.w * lerp(1, .07, smoothstep(0, 1, saturate((p.z - Haze.w) / 60)));
    }
    [branch] if (EARTH && (kind < 2 || kind == 9))
    {
        [branch] if (MOUNT && kind < 2) { c = CAVERN[kind * 6 + k]; if (LAIR) c = kind == 1 ? EARTHEN[6 + k] : lerp(c, EARTHEN[k], .55); if (kind == 0) { float o = fbm(q * .9 + 11, 0) * fbm(q * .12 + 5, 1); if (LAIR ? o > .46 : o > .50) c = lerp(c, LAIR ? float3(.40, .235, .105) : float3(.205, .185, .100), .5); c *= lerp(1, .15, smoothstep(0, 1, saturate((p.z - ground - 26) / 62))); } return c * sunk; }
        c = EARTHEN[(kind == 9 ? 12 : kind * 6) + k]; if (kind == 0) { float o = fbm(q * .9 + 11, 0) * fbm(q * .12 + 5, 1); if (o > .44 - .10 * st.y) c = lerp(c, float3(.47, .245, .098), .80); c *= lerp(1, .15, smoothstep(0, 1, saturate((p.z - ground - 22) / 58))); }
        return c * sunk;
    }
    if (kind == 0) { if (fbm(q * .9 + 11, 0) * fbm(q * .12 + 5, 1) > .47) c = float3(.40, .19, .07); c *= lerp(1, .04, saturate((p.z - ground - 24) / 42)); }
    return OUT ? c : c * sunk;
}
// charred wood: 24 = floor boards, their grain runs away from us, 25 = beams and rubble with deep cracks.  st.y = how hot it still is inside.  w = how much it glows
static const float3 CHAR[6] = { float3(.010,.008,.009), float3(.021,.014,.013), float3(.036,.023,.019), float3(.056,.035,.027), float3(.080,.049,.036), float3(.110,.069,.050) };
float4 burnt(float3 p, float4 st, int kind)
{
    float3 q = floor(p * 2) * .5 + .25; float wide = fbm(q * .045 + 17, 2), g = kind == 24 ? fbm(q * float3(.85, .070, .85) + st.z * 40, 3) : fbm(q * .46 + st.z * 40, 3), v = g * .66 + wide * .34 + (st.x - .5) * .24 + .05; int k = v < .40 ? 0 : min(1 + (int)((v - .40) / .085), 5); float3 c = CHAR[k] * (kind == 24 ? float3(2.3, 1.45, 1.35) : 1);
    float a = abs(perlin(q * (kind == 24 ? float3(.62, .055, .62) : float3(.30, .30, .30)) + st.z * 23)), b = abs(perlin(q * (kind == 24 ? .21 : .72) + 9 + st.z * 11)), crack = max(1 - smoothstep(0, .075, a), .8 * (1 - smoothstep(0, .055, b))); c *= 1 - .55 * crack;
    float slow = .62 + .38 * sin(Eye.w * (.8 + st.z) + st.z * 37 + q.x * .11) + .30 * perlin(float3(q.xy * .12, Eye.w * .8)); return float4(c * st.w, saturate(st.y * 1.5 * crack * smoothstep(.30, .62, fbm(q * .11 + 50, 1) + st.y * .16) * slow));
}
// iron: rust runs down the walls, the floor plates have rows of small raised dots.  w = how much it shines
float4 iron(float3 p, float3 n, float4 st, int kind)
{
    float3 q = floor(p * 2) * .5 + .25; float wide = fbm(q * .07 + 31, 2), v = fbm(q * .42, 3) * .62 + wide * .34 + (st.x - .5) * .42 + .10 + st.y * .10 + st.z * .13; kind = min(kind, 11); int k = v < .44 ? 0 : min(1 + (int)((v - .44) / .085), 5);
    float3 c = PLATE[kind * 6 + k]; float shine = kind == 11 ? 1 : kind == 8 ? .85 : kind == 9 ? .42 : kind == 3 || kind == 6 ? .34 : kind == 10 ? .30 : kind == 7 ? .5 : kind == 1 ? .4 : .08;
    [branch] if (kind == 3 || kind == 11 || kind == 1 || kind == 7 || kind == 6)
    {
        float run = abs(n.z) < .8 ? fbm(float3(q.xy * .55, q.z * .075) + 9, 2) * .62 + wide * .38 : fbm(q * .16 + 60, 3); float r = smoothstep(.55, .66, run + (kind == 3 ? .025 : -.045) + (st.z - .5) * .06); c = lerp(c, PLATE[12 + k], r * .85); shine *= 1 - .8 * r;
    }
    if (kind == 9 && n.z > .8)
    {
        float blur = max(fwidth(p.x), fwidth(p.y)), fade = saturate(1.5 - blur * 1.4), odd = frac(floor(q.y / 2) * .5) * 2; float2 e = frac(float2(q.x / 4 + odd * .5, q.y / 2)) * float2(4, 2); c *= lerp(1, e.x < 1 && e.y > 1 ? 1.45 : e.x < 1.5 && e.y > .5 ? .62 : 1, fade);
    }
    return float4(c, shine);
}
// The wind draws ripples into the sand, long and nearly straight, one side steeper than the other.  0 in the furrows, 1 on the crests
#if defined(DRY) && DRY >= 2
// On the battlefield and out in the open they are larger, run away from us and wind like snakes, as the game has painted them
float wave(float2 p) { return (p.x + 15 * perlin(float3(p * float2(.010, .0125), 2)) + 8 * perlin(float3(p * float2(.027, .034), 7)) + 1.3 * perlin(float3(p * float2(.11, .09), 4))) / 10.5; }
float crest(float a) { float s = frac(a); s = s < .70 ? s / .70 : (1 - s) / .30; return s * s * (3 - 2 * s); }
#else
float ripple(float2 p) { float a = p.x * .8 - p.y * .6, b = p.x * .6 + p.y * .8; a += 9 * perlin(float3(p * .013, 2)) + 2.2 * perlin(float3(a * .075, b * .035, 7)); float s = frac(a / 6.4); s = s < .66 ? s / .66 : (1 - s) / .34; return s * s * (3 - 2 * s); }
#endif
// Sand slides: its pattern drifts towards the walls that go down.  Two copies take turns, or it would be drawn out for ever
float4 sand(float3 at, float3 w, float4 st, inout float3 n)
{
    float2 to = 0, p = at.xy; float d = 0, run = 0; [branch] if (DIVE) { d = outline(p, to); run = saturate(STIR) * exp(-d / 40); } float blur = max(length(ddx(p)), length(ddy(p))), fine = saturate(1.7 - blur * .8); float2 e = float2(.5, 0); float3 c = 0; float2 slope = 0; float h = 0;
#if defined(DRY) && DRY >= 2
    {
        float2 q = floor(p * 2) * .5 + .25, px = abs(ddx(p)), py = abs(ddy(p)); float wide = fbm(float3(q * .0085, 3), 2), a = wave(q); float2 g = float2(wave(q + e.xy), wave(q + e.yx)) - a;      // how fast the wave runs along x and y
        float much = lerp(RIDE ? .05 : .22, RIDE ? .88 : .95, smoothstep(RIDE ? .40 : .34, RIDE ? .66 : .60, fbm(float3(q * (RIDE ? .0072 : .011) + 40, 6), 1))) * lerp(.12, 1, smoothstep(.84, .98, n.z)) * lerp(1, .30, smoothstep(420, 1000, length(w - Eye.xyz))) * saturate(1.5 - 6.4 * (dot(abs(g), px) + dot(abs(g), py)));      // seen along the crests they stay sharp much further away than anything else on the ground
        h = crest(a); slope = much * float2(crest(a + g.x) - crest(a - g.x), crest(a + g.y) - crest(a - g.y)); float v = .30 + (wide - .5) * .95 + (fbm(float3(q * .16, 9), fine > 0 ? 2 : 0) - .5) * .45 * lerp(.35, 1, fine) + (hash(float3(q, 4)) - .5) * .13 * fine + (h - .45) * .26 * much; h *= much; c = DUNE[30 + clamp((int)(v * 6.2 + .75), 0, 5)];
    }
#else
    st.y = heap(st); [loop] for (int i = 0; i < (run > .01 ? 2 : 1); i++)
    {
        float f = run > .01 ? frac(Eye.w * .55 + i * .5) : 0, k = run > .01 ? 1 - abs(2 * f - 1) : 1; float2 q = floor((p - to * run * f * 26) * 2) * .5 + .25; float wide = fbm(float3(q * .0085, 3), 2), much = smoothstep(.36, .60, fbm(float3(q * .017 + 40, 6), 2)) * (1 - .8 * saturate(st.y * 2.4)) * fine;
        float r0 = ripple(q); slope += k * much * float2(ripple(q + e.xy) - ripple(q - e.xy), ripple(q + e.yx) - ripple(q - e.yx)); h += k * r0 * much; float v = .30 + (wide - .5) * .95 + (fbm(float3(q * .16, 9), 2) - .5) * .45 * lerp(.35, 1, fine) + (hash(float3(q, 4)) - .5) * .13 * fine + (r0 - .45) * .26 * much + .10 * st.y; c += k * DUNE[30 + clamp((int)(v * 6.2 + .75), 0, 5)];
    }
#endif
    n = normalize(n - float3(slope * 1.05, 0)); float2 g = p / 13, id = floor(g); float3 z = float3(hash(float3(id, 1)), hash(float3(id, 2)), hash(float3(id, 3)));      // a pebble here and there
    [branch] if (z.z > .985 - .15 * smoothstep(.52, .74, fbm(float3(p * .011 + 90, 4), 1)) && run < .01) { float2 o = (g - id - .15 - .7 * z.xy) * 13; float s = .45 + 1.1 * z.x * z.x, a = length(o * float2(1, 1.25)), b = length((o - Moon.xy * 1.1) * float2(1, 1.2)); c *= lerp(1, .55, smoothstep(s + .5, s - .3, length((o + Moon.xy * s * 1.5) * float2(1, 1.2))) * fine); if (a < s) c = lerp(c, float3(.21, .165, .130) * (.75 + .6 * saturate(dot(o / s, Moon.xy) + .3)), fine); }
    [branch] if (DIVE && min(DRIVE(0), DRIVE(1)) < 63.9)                                                                                                         // the treads of the wings press their links into the sand
    {
        bool east = p.x > (Dust[42].x + Dust[42].z) * .5; float x = !east ? p.x - Dust[42].x + 74 : Dust[42].z + 74 - p.x, y = p.y - (Dust[42].y + Dust[42].w) * .5; float2 yy = float2(abs(y - 58), abs(y + 44)); float m = min(yy.x, yy.y); if (x > 0 && x < 64 - DRIVE(east) + 8 && m < 9.5) { float b = frac(x / 4.2), in_ = smoothstep(9.5, 7.5, m), l = smoothstep(0, .12, b) * smoothstep(.55, .42, b); in_ *= saturate((210 - SUNK) / 70); c *= lerp(1, .62 + .38 * l, in_ * fine); n = normalize(n + float3((b < .2 ? -.35 : b > .42 && b < .62 ? .35 : 0) * in_ * fine, 0, 0)); }
    }
    return float4(c * lerp(1, RUST, RUIN), h);
}
// the stone, metal and cloth of the desert castle.  Sand lies on whatever looks up and in the lowest courses.  w = how much it shines
float4 castle(float3 p, float3 n, float4 st, int kind)
{
    int hue = kind; if (DUNES && kind == 14) { float g = saturate(st.x + .25 * (hash(floor(p * 2)) - .5)); return float4(lerp(float3(.13, .085, .035), float3(.50, .375, .175), g) * (.45 + .55 * saturate(st.y)), 0); }      // dry grass, dark at the root
    kind = kind == 13 || kind == 15 ? 10 : min(kind, 12); float3 q = floor(p * 2) * .5 + .25; float wide = fbm(q * .055 + 31, 2), v = fbm(q * .40, 3) * .56 + wide * .34 + (st.x - .5) * .36 + .10 + st.y * .13 + (st.z - .5) * .10; int k = v < .42 ? 0 : min(1 + (int)((v - .42) / .085), 5);
    if (kind == 10) { float weave = frac((q.x + q.z) * .5) < .5 ? 1 : .86; float3 y = DUNE[60 + k]; return float4((hue == 13 ? float3(y.z * .72, y.x * .95 + .006, y.x * .95 + .009) : hue == 15 ? float3(y.x * 1.1 + .008, y.z * .46, y.y * .85) : y) * weave * (.8 + .5 * fbm(float3(q.x * .22, 3, q.z * .05), 1)) * (RIDE ? 2.1 : 1), 0); }      // out in the open the sun shines through the rags
    float3 c = DUNE[kind * 6 + k] * (RIDE && kind == 7 ? float3(1.34, 1.24, 1.05) : 1); float shine = kind == 11 ? .75 : kind == 8 ? .85 : kind == 3 ? .34 : 0;
    [branch] if (kind == 0 || kind == 1 || kind == 9 || kind == 6)                                                                            // no two stones are quite the same colour, and water once ran down here
    {
        c *= lerp(float3(.90, .93, 1.08), float3(1.12, 1.03, .90), st.z); if (abs(n.z) < .5) c *= 1 - .30 * smoothstep(.54, .72, fbm(float3((q.x + q.y) * .16, 5, q.z * .022), 2)) * (kind == 0);
        if (DUNES) c = DUNE[36 + k] * lerp(float3(1.42, 1.10, .80), float3(1.60, 1.34, 1.05), smoothstep(.35, .65, fbm(float3(q.xy * .03, q.z * .42 + perlin(q * .09) * 1.5), 2)));      // sandstone in layers
        float chip = perlin(q * .55 + st.z * 17); if (chip > .34) c *= .62; else if (chip < -.40) c *= 1.22;
    }
    [branch] if (kind == 3 || kind == 11) { float r = smoothstep(.56, .68, fbm(float3((q.x + q.y) * .5, 4, q.z * .10), 2) * .6 + wide * .42 + (kind == 3 ? .02 : -.05)); c = lerp(c, DUNE[48 + k] * float3(1, .8, .7), r * .6); shine *= 1 - .7 * r; }
    if (kind == 8) { float g = smoothstep(.58, .72, fbm(float3((q.x + q.y) * .3, 8, q.z * .06), 2)); c = lerp(c, float3(.085, .180, .150) * (.6 + .15 * k), g * .55); shine *= 1 - .6 * g; }      // verdigris
    if (kind != 12 && kind != 4) { float lies = smoothstep(.45, .95, n.z) * smoothstep(.47, .62, fbm(q * .075 + 12, 2) + .10 * st.y - .04) * .62 + smoothstep(34, 2, p.z) * smoothstep(.34, .66, fbm(q * float3(.10, .10, .16) + 60, 2) + .16 * saturate(1 - p.z / 24)) * .75; c = lerp(c, DUNE[31 + min(k, 3)] * .92 * lerp(1, RUST, RUIN), saturate(lies)); shine *= 1 - saturate(lies); }
    return float4(c, shine);
}
// the sky over the desert: pale with dust over the horizon, deep blue above, a few drawn-out clouds
float3 noon(float3 d)
{
#if defined(DRY) && DRY >= 2
    {
        float l = max(length(d.xy), .01), h = d.z / l, left = saturate(.5 - d.x / l * .9); float3 c = lerp(float3(.285, .285, .270), float3(.125, .220, .345), smoothstep(-.012, .038, h)); c = lerp(c, float3(.046, .120, .350), smoothstep(.026, .115, h)); return c * (.90 + .30 * left) + float3(.13, .12, .09) * left * left * smoothstep(.10, 0, h);      // a battlefield shows only the lowest few degrees of the sky: all its colours lie there
    }
#endif
    float h = d.z / max(length(d.xy), .01), west = saturate(.45 - d.x / max(length(d.xy), .01) * .75); float3 c = lerp(float3(.50, .385, .265), float3(.30, .33, .37), smoothstep(-.01, .13, h)); c = lerp(c, float3(.085, .175, .345), smoothstep(.08, .62, h)); return lerp(c * (.82 + .42 * west * smoothstep(.6, 0, h)), lerp(float3(.300, .218, .172), float3(.115, .096, .100), smoothstep(-.01, .50, h)), RUIN);
}
// what is left where the rock has gone dark: nothing far above, a cold mist far below
float3 mist(float3 p, float w, int kind) { if (OUT || HOME || FIGHT || w > .998) return 0; float g = w * 255 - 120, up = kind == 0 ? saturate((p.z - g - 24) / 42) : 0, down = saturate((g - 16 - p.z) / 80); return float3(.003, .004, .008) * up + float3(.0075, .0125, .0225) * down * down * (.8 + .7 * perlin(float3(p.xy * .017 + Eye.w * float2(.05, .02), Eye.w * .06))); }
// the bed of an open fire: flames that rise, as bright as the light the fire throws
float3 embers(float3 p, float3 st)
{
    float live = 1, best = 900; [loop] for (int i = 0; i < (int)Count.x; i++) { float3 d = Lamp[i].xyz - p; float r2 = dot(d, d); if (Live[i].y > .5 && r2 < best) { best = r2; live = Live[i].x; } }
    float2 g = floor(p.xz * 2) * .5; float lick = perlin(float3(g.x * .42, g.y * .26 - Eye.w * 1.5, 3 + Eye.w * .6)) + .6 * perlin(float3(g.x * .9, g.y * .6 - Eye.w * 3.2, 9 + Eye.w)); float hot = saturate((.46 + 1.15 * lick) * live * live);
    return lerp(float3(.55, .07, .012), lerp(float3(2.6, .62, .09), float3(5.2, 2.5, .62), smoothstep(.45, 1, hot)), smoothstep(.05, .55, hot)) * (.55 + .45 * saturate(st.x * 1.6));
}
float2 disk(int i, float turn) { float r = sqrt((i + .5) / 8), a = i * 2.39996 + turn; return float2(cos(a), sin(a)) * r; }
// A person of paper has no depth of its own. A lamp's shadow that falls on the stones with a sharp edge would cut a drawing in two, so for people it is asked for at two places in the middle of them, and all of the drawing gets the same.
static bool EVEN = false; static float3 AT0 = 0, AT1 = 0;
// how much of a small round light gets past a standing person
float past(float3 p, float3 l, int skip)
{
    float s = 1; float3 d = l - p;
    [loop] for (int i = 0; i < (int)Count.y; i++)
    {
        if (i == skip || Look[i].w < .5) continue; float3 a = Who[i].xyz; if (FIGHT && length(a.xy - l.xy) < 9) continue;      // somebody who flares up does not stand in their own light
        float w = Who[i].w * .62, h = Look[i].w * .9; float2 m = a.xy - p.xy; float t = saturate(dot(m, d.xy) / max(dot(d.xy, d.xy), .01)); float3 c = p + d * t; float gap = length(c.xy - a.xy);
        float above = c.z - a.z - h; s = min(s, max(smoothstep(w * .55, w * 1.25, gap), smoothstep(-2, 1.5, above)));
    }
    return s;
}
float body(float3 p, float3 l, int skip) { return EVEN ? lerp(.55, 1, past((AT0 + AT1) * .5, l, skip)) : past(p, l, skip); }
float dark(float3 p, float3 n, int i, float turn, float soft)
{
    float3 d[2]; float z[2]; [unroll] for (int e = 0; e < 2; e++) { d[e] = (EVEN ? e ? AT1 : AT0 : p) + n * .35 - Lamp[i].xyz; float3 a = abs(d[e]); z[e] = FAR / (FAR - NEAR) - FAR * NEAR / (FAR - NEAR) / max(max(a.x, max(a.y, a.z)) - .35, NEAR); }
    float3 b = abs(d[0]), u = normalize(cross(d[0], b.z > b.x ? float3(1, 0, 0) : float3(0, 0, 1))), v = normalize(cross(d[0], u)); float s = 0, wide = (.35 + max(b.x, max(b.y, b.z)) * .012) * soft;
    [unroll] for (int k = 0; k < 8; k += 2) { float2 o = disk(k + 1, turn) * wide; s += Shade.SampleCmpLevelZero(Cmp, float4(d[k / 2 % 2] + u * o.x + v * o.y, i), z[k / 2 % 2]); } if (s < .01 || s > 3.99) return s / 4;
    [unroll] for (int j = 0; j < 8; j += 2) { float2 o = disk(j, turn) * wide; s += Shade.SampleCmpLevelZero(Cmp, float4(d[j / 2 % 2] + u * o.x + v * o.y, i), z[j / 2 % 2]); } return s / 8;
}
static const float PI = 3.14159265;
// lights that wander about, see Look: what reaches this place from the light i, and the way to it
float3 star(int i, float3 p, out float3 l)
{
    float3 d = Who[i].xyz + float3(0, Look[i].y, 1) * Look[i].x * .5 + float3(0, -2, 1) - p; float r2 = dot(d, d), r = sqrt(r2); l = d / r;
    return (Look[i].w < -3.5 ? float3(1, .56, .15) : float3(.46, .70, 1)) * (1.5e4 * Who[i].w * (.92 + .08 * sin(Eye.w * 9 + i * 2.4)) / (4 * PI * PI * max(r2, 90)) * smoothstep(95, 30, r));
}
float shaftAt(float3 p, out float3 dir, out float r2) { float3 ax = normalize(ShaftB.xyz - ShaftA.xyz), d = ShaftA.xyz - p; r2 = dot(d, d); dir = d / sqrt(r2); float c = dot(-dir, ax), o = cos(ShaftB.w * .5); return smoothstep(0, 1, saturate((c - o) / ((1 - o) * .55))); }
// The air in that light.  First where the line of sight enters the beam of a window and where it leaves it, then a few looks in between: smooth, no grain
float beamed(float3 dir, float from, float to, float turn)
{
    float sum = 0; [unroll] for (int i = 0; i < 2; i++)
    {
        if (Pane[i].w <= 0) continue; float2 h = float2(Pane[i].w, i ? PaneH.y : PaneH.x), a = Eye.xz + Moon.xz * (Pane[i].y - Eye.y) / Moon.y - Pane[i].xz, b = dir.xz - Moon.xz * dir.y / Moon.y; b = abs(b) < 1e-5 ? 1e-5 : b;
        float2 u = (-h - 2.4 - a) / b, v = (h + 2.4 - a) / b, lo = min(u, v), hi = max(u, v); float wall = (Pane[i].y - Eye.y) / dir.y, s0 = max(max(lo.x, lo.y), from), s1 = min(min(hi.x, hi.y), min(to, wall)); [branch] if (s1 <= s0) continue;
        float part = 0; [unroll] for (int k = 0; k < 6; k++) { float s = lerp(s0, s1, (k + turn) / 6), e = .6 + max(Pane[i].y - Eye.y - dir.y * s, 0) / Moon.y * .022; float2 q = smoothstep(-e, e, h - abs(a + b * s)); part += q.x * q.y * (.65 + .6 * fbm((Eye.xyz + dir * s) * .06 + float3(0, 0, -Eye.w * .10), 1)); }
        sum += part / 6 * (s1 - s0) * (PaneH.w > 1.5 ? 1 : .8);
    }
    return sum;
}
// moonlight that comes in through a window: the shape of the panes with their bars, softer the further it has come
float panes(float3 p)
{
    float s = 0; [unroll] for (int i = 0; i < 2; i++)
    {
        float t = (Pane[i].y - p.y) / Moon.y; if (t <= 0 || Pane[i].w <= 0) continue; float2 q = (p + Moon.xyz * t).xz - Pane[i].xz, h = float2(Pane[i].w, i ? PaneH.y : PaneH.x); float e = .35 + t * .022;
        float2 a = smoothstep(-e, e, h - abs(q)); float bars = smoothstep(.45 - e * .5, .45 + e, abs(q.x)) * smoothstep(.4 - e * .5, .4 + e, abs(abs(q.y) - h.y / 3)); s += a.x * a.y * (PaneH.w > 1.5 ? 1 : lerp(bars, 1, saturate(e * .55 - .15)));      // above 1.5: an open doorway, no bars
    }
    return s;
}
// what falls in from above is cold, but where the light all around has a colour of its own (a cave where things grow) it is daylight
float3 sun(float3 c) { return HALL ? float3(1, .86, .66) : FIGHT && !OUT && Moon.w > 0 ? float3(.80, .92, .66) : MOUNT ? float3(.95, .90, .80) : c; }
#define PALE float3(.40, .70, 1)
/// A save point throws a faint light on whatever stands around it.
float3 circle(float3 p, float3 n)
{
    float3 sum = 0; [unroll] for (int i = 0; i < 2; i++) { float R = Save[i].w; float3 d = p - Save[i].xyz; float r = length(d.xy); if (R > 0 && r < R * 4 && abs(d.z) < 60) sum += PALE * (.10 * R * R / (R * R + 1.6 * r * r + 3 * d.z * d.z) * saturate(.30 - .70 * dot(n, normalize(d + float3(0, 0, 2)))) * smoothstep(R * 4, R * 1.5, r)); }
    return sum;
}
/// The circle itself: a calm disc on the floor that glows a little from inside.  Only its edge moves, see swell().
float disc(float3 p)
{
    float sum = 0; [unroll] for (int i = 0; i < 2; i++) { float R = Save[i].w, r = length(p.xy - Save[i].xy), u = r - R; if (R > 0 && u < 14) sum += (smoothstep(1.5, -2.5, u) * (.45 + .55 * r * r / (R * R)) + .45 * exp(-max(u, 0) * .32) * smoothstep(-2.5, 1.5, u)) * (.92 + .08 * sin(Eye.w * .9 + i)) * smoothstep(7, 3, abs(p.z - Save[i].z)); }
    return sum;
}
/// How high the water stands at the edge of the circle, u: how far outside the edge, a: the direction.  Small waves lift up out of the floor, run outwards and sink again, and each of them rises and falls along the way round.
#define SWELL 4.4
float swell(float u, float a)
{
    float t = Eye.w, back = .5 + .5 * cos(u * 2.1 - t * 1.9 + .35 * sin(3 * a - .7 * t) + .22 * sin(9 * a + 1.2 * t)), tall = .60 + .21 * sin(4 * a + 1.4 * t) + .16 * sin(7 * a - 1.9 * t + 1) + .06 * sin(12 * a + 2.7 * t + 3);
    return exp(-u * u / 6.) * pow(back, 1.6) * max(tall, .06) * SWELL;
}

// In the open desert the sun never moves: how much of it the dunes let through to this place, and how much of the sky one sees from here, stands in the map file (ride_scene.py).  Only what is near throws a sharp shadow of its own.
static float BARE = 1, WIDTH = 1;
static float GLADE = 0;      // in the woods of the world map: how much of the shade is taken away here, because the trees that throw it are not shown
float3 light(float3 p, float3 n, float wrap, int me, float turn)
{
    float3 sum = 0;
    if (FIGHT && !OUT) sum = More.w * (Moon.w > 0 ? Moon.xyz * (.62 + .38 * n.z + saturate(dot(n, normalize(float3(-.50, -.62, .60))))) : float3(.15, .165, .27) * (.62 + .38 * n.z) + float3(.15, .18, .29) * saturate(dot(n, normalize(float3(-.50, -.62, .60)))));
    else if (HOME)
    {
        sum = float3(.175, .150, .185) * .30 * (.72 + .28 * n.z) + .20 / PI * float3(.62, .60, 1) * saturate(dot(n, normalize(float3(-.35, -.55, .75)))); sum *= 1 + .7 * SUNNY - .35 * MURK; if (COSY && PaneH.w > -2.5) sum += frac(-PaneH.w) * SUNNY * lerp(float3(.15, .15, .23), float3(.13, .14, .17), MURK) * (.62 + .22 * n.z - .16 * n.y);      // the day outside fills the whole room
        float c = saturate((dot(n, Moon.xyz) + wrap) / (1 + wrap)); [branch] if (c > 0) { float s = panes(p + n * .3); [branch] if (s > .01) sum += Moon.w * lerp(lerp(float3(.42, .62, 1), float3(3.1, 2.3, 1.5), SUNNY), float3(.62, .64, .66), MURK) * c * s * body(p, p + Moon.xyz * 160, me); }
    }
    else if (HALL) sum = float3(.034, .030, .032) * (.7 + .3 * n.z) + .032 * saturate(dot(n, normalize(float3(-.35, -.55, .75))));
    else if (EARTH) sum = (MOUNT ? float3(.25, .215, .21) : float3(.20, .17, .30)) * .22 * (.75 + .25 * n.z) + .40 / PI * float3(.52, .48, .92) * saturate(dot(n, normalize(float3(-.45, .55, .70))));
    else if (!OUT) sum = float3(.16, .17, .34) * .22 * (.75 + .25 * n.z) + .42 / PI * float3(.40, .50, 1) * saturate(dot(n, normalize(float3(-.45, .55, .70))));
    else
    {
        float c = saturate((dot(n, Moon.xyz) + wrap) / (1 + wrap));
        [branch] if (c > 0) { float3 q = mul(MoonVP, float4((EVEN ? AT0 : p) + n * .5, 1)).xyz, q1 = EVEN ? mul(MoonVP, float4(AT1 + n * .5, 1)).xyz : q; float s = 0; [unroll] for (int k = 0; k < 8; k++) { float3 g = k % 2 ? q1 : q; s += MoonS.SampleCmpLevelZero(Cmp, g.xy * float2(.5, -.5) + .5 + disk(k, turn) * (wrap > 0 ? 9 : 2.2) / 4096, g.z); } if (RIDE) s = lerp(s, 8, smoothstep(.84, .97, max(abs(q.x), abs(q.y)))) * BARE; else if ((FORGE || DESERT) && any(abs(q.xy) > .998)) s = 8; s = lerp(s, 8, GLADE);
#ifndef HARBOUR
            [branch] if (MEADOW) s *= lerp(.34, 1, smoothstep(.36, .53, fbm(float3(p.xy * .0044 + Eye.w * float2(-.021, .012), 7), 2)));      // among the brown cliffs the shadows of clouds drift over the grass, as they do in the game's own picture
#endif
            if (s > .01) sum += Moon.w * (FIGHT && Pane[0].x > 0 ? Pane[0].xyz : RIDE ? float3(1, .80, .56) : DESERT ? lerp(float3(1, .775, .50), float3(1, .80, .68), RUIN) : FORGE ? float3(1, .44, .155) : lerp(lerp(float3(.50, .66, 1), PORT ? float3(1, .87, .68) : float3(1, .78, .58), EVE), float3(1, .94, .86), GLOOM)) * c * s / 8 * body(p, p + Moon.xyz * 160, me); }
        [loop] for (int j = 0; j < SKY; j++)
        {
            float e = saturate((dot(n, Sky[j].xyz) + wrap) / (1 + wrap)); if (e <= 0) continue; if (RIDE) { sum += Sky[j].w * lerp(float3(.46, .58, .92), float3(.80, .72, .66), saturate(1.15 - 1.5 * Sky[j].z)) * e * WIDTH; continue; } float3 q = mul(SkyVP[j], float4((EVEN ? AT0 : p) + n * 1.2, 1)).xyz, q1 = EVEN ? mul(SkyVP[j], float4(AT1 + n * 1.2, 1)).xyz : q;
            float a = SkyS.SampleCmpLevelZero(Cmp, float3(q.xy * float2(.5, -.5) + .5 + disk(j % 8, turn + j) * 7 / 1024, j), q.z) + SkyS.SampleCmpLevelZero(Cmp, float3(q1.xy * float2(.5, -.5) + .5 - disk((j + 3) % 8, turn + j) * 7 / 1024, j), q1.z); if ((FORGE || DESERT) && any(abs(q.xy) > .99)) a = 2; a = lerp(a, 2, GLADE); sum += Sky[j].w * (DESERT ? lerp(lerp(float3(.46, .58, .92), float3(.80, .72, .66), saturate(1.15 - 1.5 * Sky[j].z)), lerp(float3(.62, .575, .59), float3(.68, .565, .49), saturate(1.15 - 1.5 * Sky[j].z)), RUIN) : FORGE ? lerp(float3(.30, .25, .42), float3(1.05, .46, .25), saturate(.45 - .62 * Sky[j].x)) : lerp(lerp(float3(.34, .43, .78), float3(.36, .48, .76), EVE), float3(.50, .50, .53), GLOOM)) * e * a * .5;
        }
        if (DESERT) { sum += lerp(float3(.052, .050, .060) * (.7 + .3 * n.z) + float3(.120, .078, .042) * saturate(.55 - .55 * n.z) * exp(-max(p.z, 0) / 90) + float3(.040, .027, .018) * saturate(.5 - .5 * n.z), float3(.052, .046, .050) * (.7 + .3 * n.z) + float3(.062, .040, .029) * saturate(.55 - .55 * n.z) * exp(-max(p.z, 0) / 90), RUIN);      // the sand throws back what falls on it
            [loop] for (int f = 0; f < 16; f++) { float R = Puff[f].w; if (R <= 0 || RIDE) break; float3 d = Puff[f].xyz + float3(0, -2, R * 1.1) - p; float r2 = dot(d, d); if (r2 > 170 * 170) continue; float far = sqrt(r2), g = saturate((dot(n, d) / far + max(wrap, .25)) / (1 + max(wrap, .25))); sum += float3(1, .42, .12) * (R * R * .72 * (.82 + .22 * sin(Eye.w * 11 + f * 2.7) * sin(Eye.w * 6.3 + f)) / max(r2, R * R * .6)) * g * smoothstep(170, 60, far); } }
        else sum += (FORGE ? float3(.050, .034, .046) : lerp(lerp(float3(.030, .036, .062), float3(.055, .068, .108), EVE), float3(.040, .040, .046), GLOOM)) * (.7 + .3 * n.z);
    }
    [loop] for (int i = 0; i < (int)Count.x; i++)
    {
        float3 d = Lamp[i].xyz - p; float r2 = dot(d, d), far = FIGHT ? 315 : 190; if (r2 > far * far) continue; float3 l = d / sqrt(r2); float c = saturate((dot(n, l) + wrap) / (1 + wrap)); if (c <= 0) continue;
        float e = Lamp[i].w / (4 * PI * PI * max(r2, HOME || LAIR ? 240 : FIGHT ? 420 : 4)) * c * (FIGHT ? smoothstep(315, 220, sqrt(r2)) : smoothstep(190, 120, sqrt(r2))); if (e < .003) continue; if (LAIR) e /= 1 + e * 1.3; else if (OUT && !FIGHT && !FORGE && !DESERT) e /= 1 + e * .85; float b = body(p, Lamp[i].xyz, me); if (b < .01) continue; sum += (FIGHT && i >= (int)More.z ? (i > Count.x - More.y ? sun(float3(.56, .68, 1)) : float3(.24, .70, 1)) : Live[i].z > .5 ? FORGE || HALL ? float3(1, .06, .025) : MOUNT ? (LAIR ? float3(.66, .82, 1) : float3(.98, .92, .80)) : EARTH ? float3(.56, .78, 1) : float3(.34, .66, 1) : HALL && Live[i].y < .5 ? float3(1, .70, .40) : float3(1, .50, .20)) * e * b * dark(p, n, i, turn, wrap > 0 ? 7 : 1);
    }
    [branch] if (!FIGHT && Save[0].w > 0) sum += circle(p, n);
    [branch] if (!FIGHT && Lens.x > .5) { [loop] for (int g = 0; g < (int)Count.y; g++) if (Look[g].w < -2.5) { float3 to, e = star(g, p, to); if (me >= 0 && Look[g].z < -8.5) { float3 v = Who[g].xyz - p; e *= max(dot(v, v), 90) / max(dot(v, v), 560); } /* whoever stands in a lit doorway does not burn out */ float c = saturate((dot(n, to) + wrap) / (1 + wrap)); if (c * e.b > .002) sum += e * c * body(p, p + to * 40, me); } }
    [branch] if (FIGHT) { [loop] for (int m = 0; m < (int)Count.y; m++) if (Look[m].w < -8)                                                  // whoever flares up in a story scene lights the place: Look holds the colour, Who.w the strength
    {
        float3 d = Who[m].xyz - p; float r3 = dot(d, d); if (r3 > 300 * 300) continue; float c = saturate((dot(n, d) / sqrt(r3) + wrap) / (1 + wrap)), e = Who[m].w / (4 * PI * PI * max(r3, 420)) * c * smoothstep(300, 160, sqrt(r3)); if (e > .002) sum += Look[m].xyz * e * body(p, Who[m].xyz, me);
    } }
    if (RIDE) return sum; float3 l; float r2, k = shaftAt(EVEN ? (AT0 + AT1) * .5 : p, l, r2); if (k > 0) sum += sun(float3(.55, .78, 1)) * ShaftA.w / (4 * PI * PI * r2) * k * saturate((dot(n, l) + wrap) / (1 + wrap)) * body(p, ShaftA.xyz, me);
    return sum;
}

// the burning sky over the iron city, first without its clouds
float3 dusk(float3 d)
{
    float l = max(length(d.xy), .01), h = d.z / l, west = saturate(.42 - d.x / l * .95); float3 c = lerp(float3(.345, .098, .062), float3(.500, .186, .080), smoothstep(.02, .17, h)); c = lerp(c, float3(.290, .152, .122), smoothstep(.17, .75, h)); c = lerp(float3(.060, .017, .021), c, smoothstep(-.12, .03, h));
    return c * (.62 + .80 * west);
}
float3 blaze(float3 d)
{
    float l = max(length(d.xy), .01), h = d.z / l, a = atan2(d.x, max(d.y, .01)); float3 c = dusk(d); if (h < -.03) return c;
    float2 q = float2(a * 9 + Eye.w * .004, h * 30); float n = fbm(float3(q.x * .55, q.y * .42, 4), 4), up = fbm(float3(q.x * .55 - .16, q.y * .42 + .22, 4), 3), bank = smoothstep(.47, .60, n + .20 - 1.9 * abs(h - .035)) * smoothstep(-.03, .0, h);      // a bank of clouds lies on the horizon, its tops still in the light
    c = lerp(c, lerp(float3(.165, .044, .044), float3(.64, .270, .140), smoothstep(-.02, .11, n - up + .035)) * (.70 + .60 * saturate(.42 - d.x / l * .95)), bank * .88);
    float thin = fbm(float3(a * 2.2 + Eye.w * .003, h * 11, 9), 3) * .6 + .4 * fbm(float3(a * 8, h * 46, 2), 2); return c * (1 + .42 * smoothstep(.50, .68, thin) * smoothstep(.06, .2, h)) * lerp(1, .80, smoothstep(.50, .34, thin) * smoothstep(.06, .2, h));
}
// water: a net of light, as waves throw it on whatever lies below them
float net(float3 p) { float T = Eye.w; float2 q = p.xy + p.z * .7, d = float2(perlin(float3(q * .045, T * .16)), perlin(float3(q * .045 + 30, T * .16))) * 7; float a = abs(perlin(float3((q + d) * .085, T * .30))), b = abs(perlin(float3((q - d) * .125 + 17, T * .36 + 9))); return pow(saturate(1 - a * 3.1), 5) * .8 + pow(saturate(1 - b * 3.4), 5) * .6; }
// close to a light that hangs over the water?
float shore(float3 p) { int i = max((int)Count.x - 1, 0); float2 d = Lamp[i].xy - p.xy; return Live[i].z > .5 && Lamp[i].z > WATER ? exp(-dot(d, d) / 3600) : 0; }      // the spring's own light is always the last lamp
// how high it stands at a place: slow waves, small ones across them, rings around whoever swims in it and around the spot where the spring rises
float lapping(float2 p)
{
    float T = Eye.w, h = perlin(float3(p * .055, T * .22)) * .9 + perlin(float3(p * float2(.15, .19) + 9, T * .42)) * .42 + perlin(float3(p * .41 + 23, T * .8)) * .13; bool first = true;
    [loop] for (int i = 0; i < (int)Count.x; i++) if (first && Live[i].z > .5 && Lamp[i].z > WATER) { first = false; float r = length(p - Lamp[i].xy); h += .34 * sin(r * .62 - T * 3.3) * exp(-r * .045) * smoothstep(0, 5, r) + .5 * exp(-r * r / 14) * (1 + .6 * perlin(float3(p * .5, T * 2.4))); }
    [loop] for (int k = 0; k < (int)Count.y; k++) if (Look[k].w > 0 && Who[k].z < WATER + 1 && Who[k].z > WATER - 16) { float2 d = (p - Who[k].xy - float2(0, 2)) * float2(1, 1.25); float r = length(d); h += .42 * sin(r * .80 - T * 3.9) * exp(-max(r - 8, 0) * .085) * smoothstep(3, 10, r); }
    return h;
}
// the harbour: a slow swell that comes in from the sea, small waves across it.  far: how wide one pixel of the picture is here, finer waves than that are left out
float waves(float2 p, float salt, float far)
{
    float T = Eye.w; float h = salt * (1.35 * perlin(float3(p * float2(.021, .036) + float2(T * .10, T * .16), T * .10)) + .80 * perlin(float3(p * float2(.050, .078) + float2(-T * .09, T * .21) + 7, T * .17)));
    p.y += T * 2.6;      // the current is the same everywhere: if it changed from place to place, the clock would tear the waves apart
    h += .44 * perlin(float3(p * float2(.13, .18) + 9, T * .46)) * saturate(2.2 - far); h += .15 * perlin(float3(p * .37 + 23, T * .85)) * saturate(1.5 - far); return h;
}
float4 place(float3 p) { precise float4 q = mul(VP, float4(p, 1)); return q; }                     // exactly the same sum in every pass, or the passes would not line up
struct VO { float4 p : SV_Position; float3 w : W; float3 at : A; float3 up : U; nointerpolation float4 n : N; nointerpolation float4 st : S; };      // at: its place in the map file, where its pattern stays when it moves.  up: soft snow is written with rounded edges, everything else with one direction for the whole triangle
float3 whither(float3 p, float4 n, float4 st, inout float3 up)      // where a corner of the desert or of its castle is right now
{
    precise float3 q = spun(p, st, up); q.x += PaneH.x;      // the open desert repeats: it is drawn where the riders are right now, see Shift() in world.h
    [branch] if (DESERT && what(n) == 5 && code(n) < 16) { if (DIVE)
        {
            precise float z = q.z - (st.y - heap(st)) * 10; if (st.y > .004) up = lerp(up, float3(0, 0, 1), 1 - heap(st) / st.y); float2 m = (Dust[42].xy + Dust[42].zw) * .5;
            [branch] if (PIT + STIR > .001 && abs(p.x - m.x) < 400 && abs(p.y - m.y) < 460) { z += give(p.xy); up = normalize(up / max(up.z, .1) - float3(give(p.xy + float2(1.5, 0)) - give(p.xy - float2(1.5, 0)), give(p.xy + float2(0, 1.5)) - give(p.xy - float2(0, 1.5)), 0) / 3); }      // further away nothing happens
            q.z = z;
        } return q; }
    int m = mover(p, n); [branch] if (m >= 0) { q = Mov[m * 3].xyz + turned(q - Mov[m * 3].xyz, Mov[m * 3 + 1], Mov[m * 3 + 2].w) + Mov[m * 3 + 2].xyz; up = turned(up, Mov[m * 3 + 1], Mov[m * 3 + 2].w); } return q;
}
bool lost(float4 n) { return DESERT && DIVE && GONE > .5 && code(n) > 15; }      // the castle is somewhere below
// grass and leaves bend in the wind, which runs over the hollow in slow waves, and give way to whoever walks through them.  st.y: how far this corner can move, 0 at the root
float3 sway(float3 p, float4 n, float4 st)
{
    precise float3 q = p; [branch] if (MEADOW && code(n) == 15 && st.y > .01)
    {
        precise float T = Eye.w, gust = .55 + .45 * sin(T * .55 - p.x * .011 + p.y * .006), a = sin(T * 1.7 - p.x * .060 + p.y * .035) + .45 * sin(T * 3.9 + p.x * .31 + p.y * .23); q.xy += float2(.62, .16) * (.55 + a) * gust * st.y;
        [loop] for (int k = 0; k < (int)Count.y; k++) { float2 d = p.xy - Who[k].xy; float r = length(d); [branch] if (Look[k].w > 0 && r < 11 && abs(p.z - Who[k].z) < 14) { float push = smoothstep(11, 3, r) * st.y; q.xy += d / max(r, .5) * push * 2.6; q.z -= push * 1.5; } }
    }
    return q;
}
VO vsWorld(float3 p : POSITION, float4 n : NORMAL, float4 st : COLOR) { VO o; if (DESERT) { float3 up = n.xyz; o.w = whither(p, n, st, up); o.up = up; } else { o.w = sway(moved(p, n), n, st); o.up = facing(p, n); } o.p = gone(n) || lost(n) ? float4(0, 0, -9, 1) : place(o.w); o.at = RIDE ? float3(st.zw, 0) : ATLAS && what(n) == 5 ? st.xyz : p; o.n = n; o.st = st; return o; }
float4 vsShadow(float3 p : POSITION, float4 n : NORMAL, float4 st : COLOR) : SV_Position { float3 q, up = n.xyz; if (DESERT) q = whither(p, n, st, up); else q = sway(moved(p, n), n, st); return what(n) == 4 || gone(n) || lost(n) || (DESERT && st.w < .895) || (ATLAS && what(n) == 15 && (st.y < .13 || frac(dot(n.xyz, float3(37.7, 91.3, 53.9))) < .45)) ? float4(0, 0, -9, 1) : mul(LightVP, float4(q, 1)); }
float4 vsDepth(float3 p : POSITION, float4 n : NORMAL, float4 st : COLOR) : SV_Position { float3 q, up = n.xyz; if (DESERT) q = whither(p, n, st, up); else q = sway(moved(p, n), n, st); return gone(n) || lost(n) ? float4(0, 0, -9, 1) : place(q); }
[earlydepthstencil] float4 psWorld(VO i) : SV_Target
{
    if (RIDE) { BARE = what(i.n) == 5 ? i.at.x : 1; WIDTH = saturate(i.at.y * 10.2 - 9.2); i.at = i.w; }      // the pattern of the sand belongs to the place, so it never repeats, although the dunes do
    int kind = what(i.n); [branch] if (BURIED > 0 && kind == 4 && i.st.z > .2 && i.st.z < .4) { float3 g = floor(float3(i.w.x, i.w.y, i.w.z) * 2) * .5; return float4(float3(.030, .0185, .0095) * (.45 + 1.1 * fbm(float3((g.x + g.y) * .07, 3, g.z * .42 + perlin(g * .05) * 2), 2)), 1); }      // sand is pressed against the glass
#ifdef HARBOUR
    if (kind == 4 && i.st.z > .2 && i.st.z < .4) { float2 g = floor(float2(i.w.x, i.w.z + i.w.y) * 2) * .5; float sky = smoothstep(.10, .42, perlin(float3((g.x + g.y * 1.1) * .11 + i.st.y * 9, 3, 1))) * .8 + .2 * perlin(float3(g * .35, 2)); return float4((lerp(float3(.016, .026, .043), float3(.022, .026, .032), GLOOM) * (.7 + 1.2 * i.st.x) + float3(.075, .105, .130) * max(sky, 0) * lerp(1, .6, GLOOM)) * lerp(.4, 1, EVE), 1); }      // a dark room behind leaded panes, and a strip of sky in them
#endif
    if (kind == 4 && i.st.z > .2 && i.st.z < .4) { float2 g = floor(float2(i.w.x, i.w.z + i.w.y) * 2) * .5; return float4(lerp(float3(.055, .115, .29), float3(.085, .095, .115), max(GLOOM, MURK)) * (.75 + .55 * perlin(float3(g * .21, 5)) + 1.3 * i.st.x) * lerp(1, .22, EVE) + lerp(float3(.34, .30, .16), float3(.115, .12, .10), MURK) * SUNNY, 1); } if (kind == 4 && !OUT && !HOME && !HALL && !(i.st.z > .998 && abs(i.st.y - .051) < .004)) return float4(float3(1, .36, .075) * 7, 1);      // in a cave only what glow() marked is an open fire
    if (kind == 4 && (FORGE || HALL) && i.st.y > .9) return float4(i.st.z > .5 ? float3(2.3, .07, .03) * (.30 + .70 * smoothstep(-.2, .5, sin(Eye.w * 2.1 + i.st.x * 9))) : float3(3.4, 1.9, 1.05) * (.4 + i.st.x), 1);      // warning lamps that swell and fade, and round lamps of milky glass
    if (kind == 4 && i.st.z > .5 && i.st.y < .1) return float4(embers(i.w, i.st.xyz) * (HOME ? .8 : LAIR ? .55 : 1) * lerp(1, .30, BURIED), 1); if (kind == 4) { float2 g = floor(i.w.xz * 2) * .5; return float4(float3(1, .36 + .10 * i.st.y, .075 + .06 * i.st.y) * (.6 + 6.4 * i.st.x) * (LAIR ? .5 : 1) * (i.st.z > .5 ? .72 + .45 * perlin(float3(g * .16, 3)) : 1) * lerp(1, .45, BURIED), 1); } float3 n = normalize(i.up); float turn = hash(float3(i.p.xy, 3)) * 6.283;
    float foot = 1; [loop] for (int k = 0; k < (int)Count.y; k++) { float2 d = i.w.xy - Who[k].xy; if (abs(i.w.z - Who[k].z) < 5.4 && Look[k].w > 0) foot *= 1 - (FIGHT ? .80 : .62) * exp(-dot(d, d) / (Who[k].w * Who[k].w * .55)); }      // people press a soft shadow into the floor
    [branch] if (OUT && !FIGHT && !MEADOW && Pane[1].x > 0 && kind == 5 && n.z > .4 && (!RIDE || (abs(i.w.x - Eye.x) < 512 && i.w.y - Eye.y < 800)))                                                                    // footprints: small hollows in the snow, see snow.h
    {
        float2 u = i.w.xy / 1024; float level = GlowB.Load(int3(frac(u) * 4096, 0)).g * 510 - 256;
        [branch] if (abs(level - i.w.z) < 9)
        {
            const float e = .22 / 1024; float2 sun = Moon.xy / max(length(Moon.xy), .01) * .95 / 1024; float here = GlowB.SampleLevel(Lin, frac(u), 0).r, wall = GlowB.SampleLevel(Lin, frac(u + sun), 0).r;
            float2 slope = float2(GlowB.SampleLevel(Lin, frac(u + float2(e, 0)), 0).r - GlowB.SampleLevel(Lin, frac(u - float2(e, 0)), 0).r, GlowB.SampleLevel(Lin, frac(u + float2(0, e)), 0).r - GlowB.SampleLevel(Lin, frac(u - float2(0, e)), 0).r);
            n = normalize(n + float3(slope * 2.2, 0)); foot *= 1 - .22 * here - .38 * saturate(here - wall);
        }
    }
    float pool = 0; [branch] if (!FIGHT && Save[0].w > 0 && n.z > .35) pool = disc(i.w) * smoothstep(.35, .75, n.z);      // a save point
    if (HOME && i.st.w < .002) return float4(.003, .004, .008, 1);                                                                       // between the rooms: the same dark as around the house
    bool gem = FIGHT && kind == 16; float shine = 0; float3 c; if (DESERT) { [branch] if (kind == 5) c = sand(i.at, i.w, i.st, n).rgb; else { float4 m = castle(i.at, n, i.st, kind); c = m.rgb; shine = m.w; } } else { [branch] if (FORGE || HALL) { float4 m = iron(i.at, n, i.st, kind); c = m.rgb; shine = m.w; } else
#ifdef HARBOUR
        { float4 m = harbour(ATLAS && kind == 5 ? i.w : i.at, n, ATLAS && kind == 5 ? float4(i.at, 1) : i.st, kind); c = m.rgb; shine = m.w; }
#else
        c = skin(i.at, n, i.st, kind);
#endif
    } if (ATLAS) { float all = kind == 15 || (kind == 2 && i.st.z < .3) ? 1 : kind == 5 ? 1 - i.st.w : 0; [loop] for (int w_ = 0; w_ < (int)Count.y; w_++) if (Look[w_].w >= 8) GLADE = max(GLADE, .72 * all * smoothstep(58, 16, length(i.w.xy - Who[w_].xy))); } float3 l0 = light(i.w, n, gem ? .25 : FIGHT && kind > 18 && !BURNT(kind) ? .45 : MEADOW && kind == 15 ? .40 : 0, -1, turn);
    [branch] if (MEADOW && !PORT && kind == 0 && n.z > .6) { float3 q = floor(i.w * 2) * .5 + .25; c = lerp(c, turf(q, 0), smoothstep(.70, .92, n.z) * smoothstep(.50, .58, fbm(q * .045 + 12, 2) + .16 * (fbm(q * .5 + 5, 1) - .5))); }      // something green grows on the ledges
    [branch] if (BURNT(kind)) { float4 b = burnt(i.at, i.st, kind); return float4(b.rgb * l0 * foot + lerp(float3(.55, .050, .004), float3(1.9, .52, .07), b.w) * b.w, 1); }
    if (gem)                                                                                                                              // crystals throw back whatever shines on them and glow a little from inside
    {
        float3 v = normalize(Eye.xyz - i.w), h1 = normalize(v + normalize(float3(-.45, -.35, .8))); float rim = 1 - saturate(dot(n, v)), k1 = saturate(dot(n, h1)); rim *= rim; k1 *= k1; k1 *= k1; k1 *= k1; k1 *= k1;
        float tw = .5 + .5 * sin(Eye.w * (.7 + 1.1 * i.st.x) + i.st.x * 40), spark = k1 * (.35 + .65 * tw), up = lerp(1, .12, smoothstep(0, 1, saturate((i.w.z - Haze.w) / 60)));
        return float4((c * (l0 * 1.35 + .05 + .34 * i.st.x * i.st.x * i.st.x) + float3(.30, .62, .80) * (spark * .40 + rim * .03) * (.12 + dot(l0, .6))) * up, 1);
    }
    if (Live[1].w > 0 && kind < 4 && !OUT && !HOME && !FIGHT)                                                                              // in an ice cave rime grows on whatever looks up, thick in some places and thin in others
    {
        float3 q = floor(i.w * 2) * .5 + .25; float up = smoothstep(.25, .95, n.z), m = smoothstep(.50, .74, fbm(q * .055 + 12, 1) * .62 + fbm(q * .42 + 5, 2) * .44 + .13 * i.st.y) * up * Live[1].w, high = i.st.w > .998 ? 0 : i.st.w * 255 - 120;
        c = lerp(c, float3(.42, .50, .62) * (.80 + .40 * hash(q)) * lerp(1, .05, saturate((i.w.z - high - 24) / 42)), m * (kind == 1 ? .72 : .85)); if (m > .35 && i.w.z - high < 30 && high - i.w.z < 20 && hash(q * 1.7 + 3) > .9985) c = 1.4;
    }
    if (DESERT)
    {
        if (kind == 5 || shine < .02) return float4(c * l0 * foot, 1); float3 v = normalize(Eye.xyz - i.w), r = reflect(-v, n), h = normalize(v + Moon.xyz); float flat = pow(1 - saturate(dot(n, v)), 4), open = saturate(dot(l0, .5)), sunny = saturate((l0.r - 1.35 * l0.b) * 1.8), rough = .75 + .5 * fbm(floor(i.at * 2) * .19, 1);
        return float4((c * l0 + shine * rough * (noon(r) * (.10 + .55 * flat) * open + float3(1, .80, .52) * sunny * (.12 + .5 * i.st.y) * pow(saturate(dot(n, h)), 22))) * foot, 1);
    }
    [branch] if (FORGE)                                                                                                                    // bare metal shows the sky, most of all where one looks along it, and the sun runs along its edges
    {
        float3 v = normalize(Eye.xyz - i.w), r = reflect(-v, n), h = normalize(v + Moon.xyz); float flat = pow(1 - saturate(dot(n, v)), 4), open = saturate(dot(l0, .8)), sunny = saturate((l0.r - 1.9 * l0.b) * 1.6), rough = .75 + .5 * fbm(floor(i.w * 2) * .19, 1);
        return float4((c * l0 + shine * rough * (dusk(r) * (.07 + .62 * flat) * open + float3(1, .50, .20) * sunny * (.10 + .8 * i.st.y) * pow(saturate(dot(n, h)), 14))) * foot, 1);
    }
    [branch] if (HALL)                                                                                                                     // no sky in here: the metal shows the lamps, drawn out into long streaks
    {
        float3 v = normalize(Eye.xyz - i.w), r = reflect(-v, n), s = 0; float rough = .75 + .5 * fbm(floor(i.w * 2) * .19, 1), rim = pow(1 - saturate(dot(n, v)), 4);
        [branch] if (shine > .1) [loop] for (int a = 0; a < (int)Count.x; a++) { float3 d = Lamp[a].xyz - i.w; float r2 = dot(d, d), far = sqrt(r2); if (far > 190) continue; float g = saturate(dot(r, d / far)), e = Lamp[a].w / (4 * PI * PI * max(r2, 500)) * smoothstep(190, 120, far) * (pow(g, 9) * .5 + pow(g, 60) * 1.7); if (e > .004) s += (Live[a].z > .5 ? float3(1, .06, .025) : Live[a].y > .5 ? float3(1, .42, .13) : float3(1, .74, .44)) * min(e, 3) * dark(i.w, n, a, turn, 4); }
        return float4((c * l0 + shine * rough * (s * (.16 + .55 * i.st.y) + float3(.020, .017, .016) * rim)) * foot, 1);
    }
    [branch] if (REGAL && (kind == 3 || kind == 5 || kind == 8 || kind == 11))
    {
        float3 v = normalize(Eye.xyz - i.w), r = reflect(-v, n), s = 0; float rough = .75 + .5 * fbm(floor(i.w * 2) * .19, 1), rim = pow(1 - saturate(dot(n, v)), 4), m = kind == 3 ? .30 : kind == 5 ? .42 : kind == 8 ? .75 : .80, edge = i.st.y;
        [loop] for (int a = 0; a < (int)Count.x; a++) { float3 d = Lamp[a].xyz - i.w; float r2 = dot(d, d), far = sqrt(r2); if (far > 150) continue; float g = saturate(dot(r, d / far)), e = Lamp[a].w / (4 * PI * PI * max(r2, 500)) * smoothstep(150, 100, far) * (pow(g, 9) * .45 + pow(g, 60) * 1.5); if (e > .006) s += min(e, 2.5) * dark(i.w, n, a, turn, 4); }
        c = c * l0 + m * rough * (s * float3(1, .60, .30) * (.14 + .50 * edge) * lerp(1, c / max(max(c.r, max(c.g, c.b)), .02), .5) + float3(.018, .016, .017) * rim); return float4(c * foot + mist(i.w, i.st.w, kind), 1);
    }
#ifdef HARBOUR
    [branch] if (WATER > -900 && i.w.z < WATER + 30 && i.w.z < 2)                                                                          // the sun comes back from the water and plays on the walls above it, and it draws its net on the bed below
    {
        float up = i.w.z - WATER, web = net(floor(i.w * 2) * .5), day = max(EVE, .12) * (1 - .85 * GLOOM); if (up > 0) l0 += float3(1, .90, .70) * web * .62 * exp(-up / 13) * saturate(1 - n.z) * day; else l0 *= 1 + (ATLAS ? .9 : 1.6) * web * saturate(n.z + .35) * day * exp(up / (ATLAS ? 7 : 30));
    }
    [branch] if (ATLAS) l0 *= lerp(.58, 1.06, smoothstep(.40, .60, fbm(float3(i.w.xy * .0034 + Eye.w * float2(-.010, .003), 2), 2)));      // the shadows of clouds drift over the country
    [branch] if (shine > .02)                                                                                                              // wet slates, brass and iron show the sky
    {
        float3 v = normalize(Eye.xyz - i.w), r = reflect(-v, n), h = normalize(v + Moon.xyz); float flat = pow(1 - saturate(dot(n, v)), 4), open = saturate(dot(l0, .5)), sunny = saturate((l0.r - 1.10 * l0.b) * 1.6), rough = .7 + .6 * fbm(floor(i.at * 2) * .19, 1);
        float3 air = lerp(float3(.03, .05, .10), lerp(float3(.50, .56, .60), float3(.20, .34, .56), saturate(r.z * 1.3)), EVE) * lerp(1, .55, GLOOM); return float4((c * l0 + shine * rough * (air * (.10 + .60 * flat) * open + float3(1, .86, .62) * sunny * (.10 + .5 * i.st.y) * pow(saturate(dot(n, h)), 24))) * foot, 1);
    }
#endif
    [branch] if (EARTH && WATER > -900) { float deep = WATER - i.w.z, near_ = shore(i.w), web = net(floor(i.w * 2) * .5) * smoothstep(.02, .10, near_); if (near_ < .02) deep = -99; if (deep > 0) { c *= float3(.62, .80, .86); l0 *= 1 + 1.9 * web * saturate(n.z) * saturate(deep / 3); l0 += float3(.05, .17, .22) * web * saturate(n.z) * saturate(deep / 4); } else { float by = exp(deep / 16) * near_; l0 += l0 * web * .55 * by * saturate(1 - n.z); if (deep > -1.6) c *= .62; } }      // its waves draw a net of light on the bed and, fainter, on the rock above; a wet rim along the shore
    return float4((c * (l0 + PALE * pool * .32) + PALE * pool * .006) * foot + mist(i.w, i.st.w, kind), 1);
}
float4 psNothing(float4 p : SV_Position) : SV_Target { return 0; }
#ifdef HARBOUR
// The woods of the world map: trees between the eye and whoever walks there become transparent, around that person and nowhere else.  How much of a place is taken away: 0 = nothing, 1 = nearly all of it
float bared(float3 w)
{
    float most = 0; [loop] for (int k = 0; k < (int)Count.y; k++) { float3 n = float3(0, 1, -Look[k].y); float d = dot(w - Who[k].xyz, n); if (Look[k].w < 8 || d > 3) continue; float e = dot(Eye.xyz - Who[k].xyz, n); float3 q = Eye.xyz + (w - Eye.xyz) * (e / (e - min(d, 0))) - Who[k].xyz; most = max(most, 1 - smoothstep(12, 29, length(q.xz - float2(0, 11)))); }
    return most;
}
bool tree(VO i) { return code(i.n) == 15 || (code(i.n) == 2 && i.st.z < .3); }
// first the picture without those trees, with the person in it ...
float4 psThin(VO i) : SV_Target { [branch] if (tree(i) && bared(i.w) > .02) discard; return 0; }
// ... and then the trees alone, like tinted glass, which psJoin lays over it
float4 psFront(VO i) : SV_Target { float b = tree(i) ? bared(i.w) : 0; if (b <= .02) discard; return float4(psWorld(i).rgb, 1) * (1 - .84 * b); }
#endif

// The edge of a save point: a band of water around the circle, drawn without a file, 224 pieces around and 22 across.
struct RO { float4 p : SV_Position; float3 w : W; float2 e : E; nointerpolation uint i : I; };
RO vsRing(uint id : SV_VertexID, uint which : SV_InstanceID)
{
    uint k = id % 6, q = id / 6; float2 g = float2(q % 224 + (k == 1 || k == 2 || k == 4), q / 224 + (k == 2 || k == 4 || k == 5)); float a = g.x * 2 * PI / 224, u = g.y * .5 - 5.5; float4 c = Save[which];
    RO o; o.e = float2(u, a); o.i = which; o.w = c.xyz + float3(float2(cos(a), sin(a)) * (c.w + u), swell(u, a) + .12); o.p = place(o.w); return o;
}
float4 psRing(RO i) : SV_Target
{
    const float e = .15; float u = i.e.x, a = i.e.y, r = Save[i.i].w + u, h = swell(u, a), hu = (swell(u + e, a) - swell(u - e, a)) / (2 * e), ha = (swell(u, a + .02) - swell(u, a - .02)) / (.04 * r); float2 out_ = float2(cos(a), sin(a));
    float3 n = normalize(float3(-out_ * hu - float2(-out_.y, out_.x) * ha, 1)), v = normalize(Eye.xyz - i.w); float tall = saturate(h / SWELL), rim = 1 - saturate(dot(n, v)), thick = smoothstep(.05, 2.4, h) * (.30 + .34 * rim);      // thin at its foot, where the floor shines through
    float3 c = PALE * (.05 + .46 * tall * tall + .34 * rim * rim * tall) + light(i.w + float3(0, 0, 1), n, .4, -1, hash(float3(i.p.xy, 3)) * 6.283) * float3(.16, .22, .28); float shine = saturate(dot(n, normalize(v + normalize(float3(-.4, .5, .75))))); shine *= shine; shine *= shine; shine *= shine; shine *= shine; shine *= shine;
    c += float3(.70, .88, 1) * shine * .55 * smoothstep(.3, 1.5, h); return float4(c * thick, thick);
}
float4 psRingDepth(RO i) : SV_Target { clip(swell(i.e.x, i.e.y) - .9); return 0; }      // it hides the feet of whoever stands behind it, but only where it is high

void vsFull(uint id : SV_VertexID, out float4 p : SV_Position, out float2 uv : TEXCOORD0) { uv = float2((id << 1) & 2, id & 2); p = float4(uv * float2(2, -2) + float2(-1, 1), 0, 1); }
float3 there(float2 uv, float d) { float4 q = mul(Inv, float4(uv * float2(2, -2) + float2(-1, 1), d, 1)); return q.xyz / q.w; }
float3 lin(float3 c) { return c < .04045 ? c / 12.92 : pow((c + .055) / 1.055, 2.4); }

float alive() { return 1.05 + .25 * sin(Eye.w * 1.25) + .07 * sin(Eye.w * 3.1); }
// a dull day: fog lies in the streets and drifts with the wind.  It is thin around the player and thick further away, and open fires glow in it
float3 fog(float3 c, float3 dir, float t, float2 px)
{
    float a = max(Count.z - 190, 0), b = min(t, Count.z + 620), base = Eye.z - Count.z * .669, thick = max(t - Count.z + 40, 0) / 330; float3 fire = 0;      // base: how high the ground lies where the picture is sharp
    if (dir.z < -.01) a = max(a, (base + 140 - Eye.z) / dir.z);      // above that the air is clear
    [branch] if (b > a)
    {
        float sum = 0; [unroll] for (int m = 0; m < 8; m++) { float3 q = Eye.xyz + dir * (a + (b - a) * (m + .5 + .3 * (hash(float3(px, m)) - .5)) / 8); sum += exp(-max(q.z - base, 0) / 46) * smoothstep(.42, .68, fbm(float3(q.xy * float2(.0065, .0100) + Eye.w * float2(-.060, .010), q.z * .014 + Eye.w * .02), 1)); }
        thick += sum / 8 * (b - a) * .0062;
    }
    [loop] for (int i = 0; i < (int)Count.x; i++) { float3 l = Lamp[i].xyz - Eye.xyz; float k = dot(l, dir), h = max(length(l - dir * k), 5); fire += float3(1, .50, .17) * abs(Lamp[i].w) * (atan((t - k) / h) + atan(k / h)) / h; }
    float3 q2 = Eye.xyz + dir * min(t, Count.z + 520); float3 air = float3(.098, .096, .104) * (.50 + 1.0 * fbm(float3(q2.xy * float2(.0042, .0070) + Eye.w * float2(-.022, .004), Eye.w * .012), 2));      // seen from above it is a slow sea of clouds, and what lies below can still be guessed
    return lerp(air, c, exp(-min(thick, 2.3))) + fire * 1e-6;
}
// A camera that looks across the land instead of down on it (see "view" in worlds/maps.txt) sees the sky: violet over the horizon, deep blue above, thin clouds and a few stars.  The air is clear then, so that one can look far.
static float LOW = 0; float low() { return OUT && !FIGHT ? saturate((.58 + mul(VP, float4(0, 0, 1, 0)).w) / .30) : 0; }
float3 sky(float3 d)
{
    float h = d.z / max(length(d.xy), .01); float3 c = lerp(float3(.040, .026, .070), float3(.0155, .0160, .058), smoothstep(-.02, .13, h)); c = lerp(c, float3(.0040, .0080, .034), smoothstep(.08, .36, h));
    float2 q = d.xy / max(d.y, .1) / max(h + .22, .1); float veil = fbm(float3(q.x * 1.1 + Eye.w * .006, q.y * 2.6, 3), 3) * .65 + .35 * fbm(float3(q.x * 4 + Eye.w * .010, q.y * 9, 8), 2); veil = smoothstep(.46, .78, veil) * smoothstep(-.02, .06, h);
    float2 g = float2(atan2(d.x, d.y), h) * 150, id = floor(g); float3 r = float3(hash(float3(id, 1)), hash(float3(id, 2)), hash(float3(id, 3))); float2 e = g - id - .2 - .6 * r.xy; float star = r.z > .955 ? exp(-dot(e, e) * 90) * (.25 + 3 * (r.z - .955) / .045) * (.8 + .2 * sin(Eye.w * (1 + 3 * r.x) + r.y * 40)) : 0;
    return c * (1 + .9 * veil) + float3(.012, .009, .019) * veil + float3(.62, .70, 1) * star * smoothstep(.05, .22, h) * (1 - veil) * .55;
}
float2 onPicture(float3 p) { float4 q = mul(VP, float4(p, 1)); return q.xy / q.w * float2(.5, -.5) + .5; }
// people, haze and the cold beam on top of the lit cave. Alpha keeps the distance for the lens blur.
/// The light on the game's smoke along a line of sight, and how far away it is. It is taken at three places along the way it drifts, so it changes softly from the chimney to the end. most: 0 = there is no smoke here.
float4 smoke(float3 dir, out float3 mid, out float most)
{
    float3 ahead = normalize(there(float2(.5, .5), .5) - Eye.xyz), up = normalize(cross(float3(1, 0, 0), ahead)), n = normalize(float3(0, -.75, .65)); float4 sum = 0; mid = 0; most = 0;
    [loop] for (int i = 0; i < 16; i++)
    {
        float R = Puff[i].w; if (R <= 0) break; float k = dot(Puff[i].xyz - Eye.xyz, ahead) / dot(dir, ahead); float3 o = Eye.xyz + dir * k - Puff[i].xyz; float2 q = float2(o.x, dot(o, up)) / R; if (k <= 0 || q.x < -.10 || q.x > .80 || abs(q.y - .12) > .32) continue;
        float w = 1 / pow(length(q) + .03, 4), u = saturate(q.x / .56) * 2; float3 a0 = Puff[i].xyz + float3(3, -3, 6), a1 = Puff[i].xyz + float3(.28 * R, -3, 0) + up * .09 * R, a2 = Puff[i].xyz + float3(.56 * R, -3, 0) + up * .15 * R;
        float3 l = u < 1 ? lerp(light(a0, n, .9, -1, 1), light(a1, n, .9, -1, 1), u) : lerp(light(a1, n, .9, -1, 1), light(a2, n, .9, -1, 1), u - 1); sum += float4(l * .50, k) * w; most += w;
    }
    return most > 0 ? sum / most : 0;
}

#define LENS (RIDE ? float4(520, 2400, 620, 3900) : Lens)        // out in the open: how far behind the riders the blur begins and how far it takes to grow, the same for the haze
float coc(float t) { if (HOME) return t > Count.z ? min(saturate((t - Count.z - 74) / 250), .55) : .7 * saturate((Count.z - t - 84) / 170); if (RIDE) return t > Count.z ? .40 * saturate((t - Count.z - LENS.x) / LENS.y) : saturate((Count.z - t - 105) / 190); if (DESERT && !FIGHT) { float s = max(Count.z / 564, 1); return t > Count.z ? min(saturate((t - Count.z - lerp(34, 90, LOW) * s) / (lerp(130, 1500, LOW) * s)), lerp(1, .34, LOW)) : saturate((Count.z - t - 62 * s) / (lerp(95, 260, LOW) * s)); } if (FORGE) return t > Count.z ? min(saturate((t - Count.z - 560) / 1500), .26) : saturate((Count.z - t - 90) / 300); if (FIGHT) return saturate((abs(t - Count.z) - Lens.x) / Lens.y) * (t > Count.z ? 1 : .8);
#ifdef HARBOUR
    if (abs(WATER + 6.5) < .1) return t > Count.z ? .58 * saturate((t - Count.z - 70) / 380) : .60 * saturate((Count.z - t - 75) / 190);
#endif
    return t > Count.z ? min(saturate((t - Count.z - lerp(34, 90, LOW)) / lerp(130, 1500, LOW)), lerp(1, .34, LOW)) : saturate((Count.z - t - 62) / lerp(95, 260, LOW)); }
/// What one sees through the smoke, blurred as much as it would be without the smoke in front of it. The smoke itself stays sharper, so the last pass cannot do this: it knows only one distance for each pixel, and the wall behind the smoke would stand out like a cut-out piece.
float3 behind(float2 uv, float3 c, float t, float t2)
{
    float big = 15 * Size.w / 1080, k = coc(t) * big, k2 = coc(t2) * big, R = sqrt(max(k * k - k2 * k2, 0)), w = 1; [branch] if (R < .5) return c;
    [loop] for (int i = 0; i < 28; i++)
    {
        float r = sqrt((i + .5) / 28) * R, a = i * 2.39996; float2 q = uv + float2(cos(a), sin(a)) * r * Size.xy; float d = Depth.SampleLevel(Pt, q, 0), tq = length(there(q, d) - Eye.xyz), g = saturate((tq < t - 4 ? min(coc(tq) * big, R) : R) - r + 1);
        c += min(Scene.SampleLevel(Lin, q, 0).rgb, 8) * g; w += g;
    }
    return c / w;
}

/// Flames: tongues that rise and lean with the draught, brighter in fine threads, with a ragged foot.  a: how much of what stands behind them is hidden
float4 flame(float3 q, float4 foot, float4 more)
{
    float h = more.x, s = more.y, v = (q.z - foot.z) / h; float T = Eye.w, S = clamp(h / 115, .34, 1.15), sp = 1 / sqrt(S); float2 g = floor((q.xz - foot.xz) * 2) * .5, p = g / S; float up = max(v, 0);
    float warp = perlin(float3(p.x * .024, p.y * .018 - T * .50 * sp, s)), x = p.x - pow(up, 1.4) * h / S * .34 + warp * 26 * (.12 + v), n = fbm(float3(x * .036, p.y * .014 - T * .72 * sp, s + T * .10), 3), body = 2.1 * (n - .5) + .46 * smoothstep(1.3, .15, abs(x) * S / foot.w) - .62 * v + .08; if (body <= 0) return 0;
    float line_ = 1 - abs(2 * fbm(float3(x * .100 + n * 1.5, p.y * .021 - T * 1.2 * sp, s + 40 + T * .15), 2) - 1), low = .16 * perlin(float3(g.x * .07, s * 3, T * .7)) + .03, full = smoothstep(0, .32, body) * smoothstep(low - .04, low + .14, v);
    float heat = clamp(.55 * body + 1.7 * (line_ - .74) + 1.1 * (fbm(float3(x * .018 + 9, p.y * .010 - T * .5 * sp, s), 1) - .5) + .10 - .16 * smoothstep(60, 330, abs(q.x)), 0, 1.2) * full;
    float3 c = lerp(float3(.060, .008, .004), float3(.50, .070, .008), smoothstep(.04, .28, heat)); c = lerp(c, float3(.84, .175, .016), smoothstep(.24, .62, heat)); c = lerp(c, float3(1.55, .80, .17), smoothstep(.70, 1.15, heat)); return float4(c, full * (.34 + .66 * smoothstep(.03, .35, heat)) * .90);
}

/// The air over the desert: haze far away, loose sand that the wind drives along the ground, open fires with their smoke, and the dust that rises where the castle drives and dives
#if DRY >= 2
// Sand smokes off the crests: whatever lies just above an edge, with something much further away behind it, gets a little of it.  The wind blows to the right.  On the ride only the great dunes do that: nearer than 700 there are bones, columns and rocks, which are no crests
float3 plume(float3 c, float t, float2 px)
{
    float big = Size.w / 1080, full = 0; [unroll] for (int k = 1; k < 9; k++) { float2 q = px + float2(-2.6, 3.4) * k * k * .5 * big; float d = Depth.Load(int3(q, 0)); if (d <= 0) continue; float3 g = there((floor(q) + .5) * Size.xy, d); if (g.z > 34 && (!RIDE || g.y > 700) && length(g - Eye.xyz) < t - 130) { full = exp(-k * .42); break; } }
    if (full <= 0) return c; float2 v = px / big; return lerp(c, float3(.66, .545, .385), full * .62 * smoothstep(.44, .80, fbm(float3(v.x * .010 - Eye.w * .55, v.y * .030 + v.x * .006, Eye.w * .22), 3)));
}
#endif
float4 desert(float3 c, float d, float3 p, float3 dir, float t, float2 px)
{
    float3 low_ = noon(normalize(float3(dir.xy, max(dir.z, .012))));
#if DRY >= 2
    if (d <= 0)                                                                                                                                // thin clouds, and two rows of mountains so far away that they are blue
    {
        float l = max(length(dir.xy), .01), h = dir.z / l, a = atan2(dir.x, max(dir.y, .01)), e = fwidth(h) + .0004; c = noon(dir); float thin = fbm(float3(a * 2.6 + Eye.w * .0015, h * 42, 5), 3) * .64 + .36 * fbm(float3(a * 10 + Eye.w * .003, h * 170, 2), 2); c = lerp(c, float3(.42, .42, .41), .62 * smoothstep(.49, .68, thin) * smoothstep(.016, .045, h));
        [unroll] for (int m = 0; m < 2; m++)                                                                                                  // every mountain is a triangle of its own height, with ridges that run down from the top
        {
            float u = a * (m ? 8.3 : 5.2) + m * 3.37 + .21 + .30 * (fbm(float3(a * 9, h * 40, m), 2) - .5), top = 0, side = 0; [unroll] for (int j = 0; j < 2; j++) { float v = u * (1 + .63 * j) + j * .45, k = floor(v), x = v - k, at = .30 + .40 * hash(float3(k, j, m + 3)), high = (m ? .009 : .015) + (m ? .014 : .016) * hash(float3(k, j, m)), up = high * (x < at ? x / at : (1 - x) / (1 - at)); if (up > top) { top = up; side = x > at; } }
            top += (fbm(float3(a * 60, m * 7, 2), 3) - .5) * .0080; float face = fbm(float3(a * 70 - side * h * 420 + (1 - side) * h * 420, h * 120, m), 2); c = lerp(c, lerp(low_, float3(.050, .078, .150) * (1.05 - .45 * side + .8 * (face - .5)), m ? .60 : .42), smoothstep(-e, e, top - h));
        }
        return float4(plume(c, 1e5, px), Count.z + LENS.x + LENS.y * .30);      // not quite out of focus, or nothing would be left of the mountains
    }
    c = lerp(low_ * .94, c, exp(-max(t - Count.z - LENS.z, 0) / LENS.w));
    { float veil = smoothstep(.50, .84, fbm(float3(p.x * .010 - Eye.w * .55, p.y * .030 + .9 * sin(p.x * .004), Eye.w * .09), 3)) * exp(-max(p.z - 2, 0) / 9) * smoothstep(-330, -120, p.y); c = lerp(c, float3(.60, .47, .31) * .78, veil * .22); }      // the wind drives a thin veil of sand along the ground
#if DRY > 2
    c = plume(c, t, px); [loop] for (int g = 0; g < 16; g++)                                                                                 // sand that the feet throw up: it wells up, drifts away with the wind and sinks
    {
        if (Puff[g].w <= 0) break; float age = frac(Puff[g].w), seed = floor(Puff[g].w), much = Dust[g].x, R = (4 + 15 * sqrt(age)) * (.75 + .35 * much); float3 o = Puff[g].xyz + float3(9 * age, 0, R * .45 + 5 * age * (1 - age)); float3 toEye = normalize(float3(Eye.xy - o.xy, 0)); float k = dot(o - Eye.xyz, toEye) / dot(dir, toEye); if (k <= 0 || k > t + 6) continue;
        float3 q = Eye.xyz + dir * k, e = (q - o) / R; float r = length(float2(dot(e.xy, float2(-toEye.y, toEye.x)), e.z * 1.15)); if (r > 1.35) continue; float3 h = float3(q.x * .11 + seed * 7, q.z * .11 - age * 1.1, seed * 3 + age * 1.3); float n = fbm(h, 2), n2 = fbm(h + float3(-.20, .17, 0), 1);
        float full = smoothstep(1.10, .12, r + (.5 - n) * 1.25) * smoothstep(0, .10, age) * pow(1 - age, 1.3) * much * smoothstep(-1, 5, q.z - Puff[g].z) * saturate((t + 6 - k) / 6) * .70; c = lerp(c, lerp(float3(.27, .172, .082), float3(.62, .445, .255), saturate(.42 + (n - n2) * 3.0 + e.z * .28 - e.x * .16)), full);
    }
    return float4(c, t);
#endif
    return float4(plume(c, t, px), t);
#endif
    if (d <= 0) { float l = max(length(dir.xy), .01), h = dir.z / l, a = atan2(dir.x, max(dir.y, .01)), thin = fbm(float3(a * 2.4 + Eye.w * .002, h * 13, 5), 3) * .62 + .38 * fbm(float3(a * 9, h * 50, 2), 2); c = noon(dir); c = lerp(c, lerp(float3(.62, .56, .52), float3(.060, .050, .056), RUIN), lerp(.55, .80, RUIN) * smoothstep(lerp(.50, .36, RUIN), .70, thin) * smoothstep(.03, .14, h)); t = 1e5; }
    else
    {
        c = lerp(low_ * .92, c, exp(-max(t - Count.z - lerp(260, 20, RUIN), 0) / lerp(2300, 620, RUIN))); float2 g = float2(p.x * .8 - p.y * .6, p.x * .6 + p.y * .8); float veil = smoothstep(lerp(.56, .44, RUIN), lerp(.86, .92, RUIN), fbm(float3(g.x * lerp(.012, .0052, RUIN) - Eye.w * .42, g.y * lerp(.045, .0125, RUIN), Eye.w * .10), 3)) * exp(-max(p.z - 3, 0) / lerp(7, 26, RUIN)); c = lerp(c, lerp(float3(.62, .46, .28) * .80, float3(.325, .236, .186), RUIN), veil * lerp(.20, .42, RUIN));
    }
    float t0 = t; [loop] for (int f = 0; f < 16; f++)
    {
        float4 o = Puff[f]; if (o.w <= 0) break; float k = (o.y - Eye.y) / dir.y; if (k <= 0 || k > t0 + 14) continue; float3 q = Eye.xyz + dir * k; float tall = o.w * 3.1, up = q.z - o.z; if (up < -3 || up > tall + 260 || abs(q.x - o.x) > o.w * 1.7 + 20 + max(up, 0) * .75) continue;
        [branch] if (up > tall * .30)                                                                                                         // black smoke leans away with the wind
        {
            float h = up - tall * .30, w = o.w * (.62 + h * .011), u = (q.x - o.x - h * (.30 + h * .0009) - 5 * sin(h * .021 - Eye.w * .5 + f)) / w; [branch] if (abs(u) < 1.7) { float3 g = float3(q.x - h * .3, f * 91, q.z - Eye.w * 26) / o.w; float n = fbm(g * .9, 3), n2 = fbm(g * .9 + float3(-.22, 0, .22), 2), full = smoothstep(1.05, .30, abs(u) + (.5 - n) * 1.9) * smoothstep(0, tall * .5, h) * exp(-h / 105) * .80; c = lerp(c, lerp(float3(.018, .015, .016), float3(.165, .130, .105), saturate(.32 - u * .30 + (n - n2) * 3)) + float3(1.3, .34, .05) * exp(-h / (tall * .30)) * .35, full); t = lerp(t, min(k, t), full); }
        }
        float4 b = flame(q, o, float4(tall, f * 7.3 + 1, 0, 0)); c = lerp(c, b.rgb * 1.25, b.a); t = lerp(t, min(k, t), b.a);
    }
    [branch] if (DIVE && STIR + ROLL(0) + ROLL(1) > .01)                                                                                                    // dust, looked at in thirteen places along the line of sight
    {
        float a = 0, b = min(t0, Count.z + 900); const float high = 95; if (dir.z < -.01) a = max((high - Eye.z) / dir.z, 0), b = min(b, (-22 - Eye.z) / dir.z); float near = max(a, Count.z - 460), thick = 1; float3 sum = 0; float2 mid_ = Eye.xy + dir.xy * (near + b) * .5; [branch] if (b > near && abs(mid_.x - (Dust[42].x + Dust[42].z) * .5) < 460 && abs(mid_.y - (Dust[42].y + Dust[42].w) * .5) < 420 + (b - near) * .5) [loop] for (int m = 0; m < 13; m++)
        {
            float3 q = Eye.xyz + dir * lerp(near, b, (m + hash(float3(px, m + frac(Eye.w) * 91))) / 13); float2 to; float r = outline(q.xy, to, true), z = max(q.z + PIT * exp(-r / 26), 0), full = STIR * exp(-r / 36);
            [branch] if (ROLL(0) + ROLL(1) > .01) { float half_ = 60, mid = (Dust[42].y + Dust[42].w) * .5; float2 w0 = float2(Dust[42].x - DRIVE(0) + half_, mid), w1 = float2(Dust[42].z + DRIVE(1) - half_, mid); float2 e0 = max(abs(q.xy - w0) - float2(half_, 98), 0), e1 = max(abs(q.xy - w1) - float2(half_, 98), 0); full = max(full, max(ROLL(0) * exp(-(length(e0) + (q.x > w0.x) * 18) / 22), ROLL(1) * exp(-(length(e1) + (q.x < w1.x) * 18) / 22)) * .9); }
            if (full < .02) continue; float3 g = float3((q.xy + to * Eye.w * 9) * .020, q.z * .024 - Eye.w * .30); float n = fbm(g, 2), n2 = fbm(g + float3(Moon.xy * .22, .16), 1), top = 6 + 40 * full * saturate(n * 2.4 - .62), puff = saturate(1.15 - z / top) * smoothstep(.30, .62, n + (full - .5) * .22); if (puff < .01) continue;      // it wells up in heads, highest where the walls go down
            float o = 1 - exp(-puff * full * (b - near) / 13 * .040), sun = saturate(.34 + (n - n2) * 4.2 + z / 80); sum += thick * o * lerp(float3(.185, .112, .056), float3(.480, .318, .158), sun); thick *= 1 - o;
        }
        c = c * thick + sum; t = lerp(min(t, Count.z), t, thick);
    }
    return float4(c, d > 0 ? t : max(t, 9000));
}

float4 joined(float4 sp, float2 uv)
{
    float d = Depth.SampleLevel(Pt, uv, 0); float3 p = there(uv, d), dir = normalize(p - Eye.xyz); float t = length(p - Eye.xyz); float3 c = Scene.SampleLevel(Pt, uv, 0).rgb; float4 s = Sprites.SampleLevel(Pt, uv, 0); float a = sqrt(saturate(s.a));
    if (a > .02 || max(s.r, max(s.g, s.b)) > .02)                      // people. Right beside a lamp they keep their colours: the light on them stops growing
    {
        int me = -1; float best = 1e9, top0 = max(s.r, max(s.g, s.b)); bool pale = top0 - min(s.r, min(s.g, s.b)) < .02 + .12 * top0, thin = a < .93;                // smoke that drifts past: it takes no light from somebody's sign that happens to hang there, or a bright patch would show in it
        [loop] for (int i = 0; i < (int)Count.y; i++)
        {
            if (thin && Look[i].w < 0 && Look[i].w > -.9 || Look[i].w >= 0 && Look[i].w < .5) continue;
            float3 n = normalize(float3(0, -1, Look[i].y)); float k = dot(Who[i].xyz - Eye.xyz, n) / dot(dir, n); float3 q = Eye.xyz + dir * k - Who[i].xyz; if (abs(q.x) < Look[i].z + 1.5 && q.z > -1.5 && q.z < Look[i].x + 1.5 && k < best && (Look[i].w >= 0 || Look[i].w < -.9 || (pale && length(float2(q.x / Look[i].z, q.z / Look[i].x * 2 - 1)) < 1.15))) { best = k; me = i; }
        }
        float3 q = me < 0 ? p : Eye.xyz + dir * best; if (me >= 0) { t = best; float3 f = q - Who[me].xyz; f = floor(f) + .5; f.y = f.z * Look[me].y; q = Who[me].xyz + f; }      // one shade for each pixel of the drawing
        [branch] if (me >= 0) { float tall = max(Look[me].x, 4); EVEN = true; AT0 = Who[me].xyz + float3(0, tall * .25 * Look[me].y - 3, tall * .25); AT1 = Who[me].xyz + float3(0, tall * .70 * Look[me].y - 3, tall * .70); }
        float3 face = lin(s.rgb / max(a, .02)); float3 fall = .50 * light(q + float3(0, -3, 0), normalize(float3(0, -.75, .65)), .55, me, 1); EVEN = false; if (ATLAS) fall = max(fall, .34 * float3(1, .985, .95)); float top = max(fall.r, 1e-4), knee = .42; if (top > knee) { float t2 = knee + .38 * (1 - exp((knee - top) / .38)); fall = lerp(fall, float3(top, top, top) * float3(1, .62, .38), .45 * saturate((top - knee) / 1.2)) * t2 / top; }
        bool sign = me >= 0 && Look[me].w < 0 && Look[me].w > -.9; if (sign) t = Count.z;      // the game's "!" is always sharp and never dark
        float3 lit = me >= 0 && Look[me].w < -2.5 ? face * (.95 + 1.65 * Who[me].w) : me >= 0 && Look[me].w < -1.5 ? face * alive() : me >= 0 && Look[me].w < 0 ? face * lerp(2.4, 1.1, EVE) * -Look[me].w : face * (fall + .028); [branch] if (me >= 0 && Look[me].w >= 0 && (low() > 0 || FORGE) && !DESERT)                                     // seen from low down people stand out against the snow or the sky, so the moon has to reach them: on the whole drawing a little, and brightly along the edges that look towards it
        {
            float2 m = normalize(float2(Moon.x, max(Moon.z, .3))) * 1.3; float edge = saturate(1 - Sprites.SampleLevel(Pt, onPicture(q + float3(m.x, 0, m.y)), 0).a * 1.2), high = saturate((q.z - Who[me].z) / max(Look[me].x, 1)); lit += (face * (.27 + .11 * high) + .012 * edge) * (1 + 2. * edge) * (FORGE ? float3(1.35, .62, .30) * .34 : float3(.80, .92, 1.28) * (WIDE > 0 ? 1 : .55) * low());
        }
        [branch] if ((FORGE || HALL) && me >= 0) { lit *= .62; float k = HALL ? .66 : 1, low_ = .14 * k, more = .12 * k, m = max(lit.r, max(lit.g, lit.b)); if (m > low_) lit *= (low_ + more * (1 - exp((low_ - m) / more))) / m; }      // in the light of the furnaces white cloth and faces must not glow like lamps
        float4 air = 0; float3 mid = 0; float most = 0; [branch] if (Puff[0].w > 0 && !DESERT && !ATLAS && a > .02 && (me < 0 || (a < .97 && Look[me].w >= 0))) air = smoke(dir, mid, most);
        [branch] if (most > 0)                                              // smoke hangs in the air in front of the houses. It takes the light of its own place, never that of the wall far behind it, and where the game's picture gets dark it gets thin.  The game paints it teal; here coal is burning, so it is grey and white
        {
            float full = max(s.r, max(s.g, s.b)), thick = 1 - pow(1 - saturate(full * 1.25), 1.3); lit = float3(.50, .50, .515) * lerp(.46, 1.22, saturate(full * full * 2.1)) * (air.rgb + .028); [branch] if (a > .95 && abs(t - air.w) < 30) [loop] for (int n = 0; n < 8; n++) { float2 q2 = uv + float2(cos(n * .7854), sin(n * .7854)) * (n & 1 ? 12 : 26) * Size.w / 1080 * Size.xy; t = max(t, length(there(q2, Depth.SampleLevel(Pt, q2, 0)) - Eye.xyz)); }      // its densest spots stand in the depth picture themselves: there the wall behind it is as far away as right beside them
            float t2 = lerp(t, min(air.w, Count.z) * .3 + max(air.w, Count.z * .999) * .7, saturate(thick * 3)); LOW = low(); c = lerp(behind(uv, c, t, t2), lit, thick * .84); t = t2;      // close to the camera it is blurred only a little, or its billows would be lost
        }
        else c = lerp(c, lit, a > .98 ? 1 : a) + (a < .02 ? lin(s.rgb) : 0);
    }
    if (FIGHT && !DESERT)
    {
        float3 air = OUT ? Haze.rgb * lerp(1.7, .8, saturate((dir.z + .19) / .12)) : Haze.rgb; [branch] if (OUT && Pane[0].x > 0) { float low = 1 - saturate((dir.z + .19) / .16); air = (air + Pane[0].xyz * Haze.b * 1.5 * saturate(.62 - dir.x * 1.7) * (.35 + .65 * low)) * lerp(1, .72 + .62 * fbm(float3(dir.x * 5 + 3, dir.z * 46, dir.x * 3), 2), smoothstep(2200, 3000, t)); }      // the sun is about to rise on the left
        c = lerp(air, c, exp(-max(t - Count.z - Lens.z, 0) / Lens.w)); float glow = 0;
        [branch] if (FIRES) { float t0 = t; [loop] for (int f = 0; f < 24; f++) { float4 o = Mov[f * 2]; if (o.w <= 0) break; float k = (o.y - Eye.y) / dir.y; if (k <= 0 || k > t0 + 14) continue; float3 q = Eye.xyz + dir * k; if (abs(q.x - o.x) > o.w * 1.7 + 20 || q.z < o.z - 3 || q.z > o.z + Mov[f * 2 + 1].x * 1.4) continue; float4 b = flame(q, o, Mov[f * 2 + 1]); c = lerp(c, b.rgb, b.a); t = lerp(t, k, b.a); } }
             // under the open sky it is brightest over the horizon if (OUT) return float4(c, t);
        [unroll] for (int m2 = 0; m2 < 18; m2++) { float3 q = Eye.xyz + dir * (t * .30 + t * .70 * (m2 + hash(float3(sp.xy, m2))) / 18); float3 l; float r2; float k = shaftAt(q, l, r2); [branch] if (k > .001) glow += k * (.45 + 1.1 * fbm(q * float3(.030, .030, .012) + float3(0, 0, -Eye.w * .05), 1)); }
        return float4(c + sun(float3(.46, .70, .96)) * glow * t * .70 / 18 * .00020, t);
    }
    [branch] if (GLOOM > 0) return float4(fog(c, dir, t, sp.xy), t);
    if (DESERT) return desert(c, d, p, dir, t, sp.xy);
    [branch] if (FORGE)
    {
        float3 sky_ = blaze(dir), low_ = dusk(normalize(float3(dir.xy, max(dir.z, .012)))); [branch] if (d > 0)                               // smog lies in the streets: thick at the bottom, and it drifts
        {
            float a1 = (Eye.z + 420) / 92, b1 = (p.z + 420) / 92, thick = (abs(a1 - b1) < .02 ? exp(-a1) : (exp(-b1) - exp(-a1)) / (a1 - b1)) * t * .0046; thick *= .45 + 1.1 * smoothstep(.34, .70, fbm(float3(p.xy * float2(.0042, .0060) + Eye.w * float2(-.022, .006), p.z * .010 + Eye.w * .012), 3));
            float far = exp(-max(t - Count.z - 260, 0) / 1750); c = lerp(low_ * .62, c, far); c = lerp(lerp(float3(.026, .010, .017), low_ * .42, saturate((t - 700) / 1900)), c, exp(-thick));
        }
        else c = sky_;
        [loop] for (int m = 0; m < 14; m++)                                                                                                   // the chimneys smoke: every column stands upright in the picture and leans with the wind
        {
            float4 o = Dust[m]; if (o.w <= 0) break; float k = (o.y - Eye.y) / dir.y; if (k <= 0 || (d > 0 && k > t)) continue; float3 q = Eye.xyz + dir * k; float up = q.z - o.z; if (up < 0 || up > 900) continue;
            float w = o.w * (1 + up * .0075), u = (q.x - o.x - up * (.24 + up * .00055) - 9 * sin(up * .013 - Eye.w * .35 + m)) / w; if (abs(u) > 1.7) continue; float3 g = float3(q.x - up * .3, m * 91, q.z - Eye.w * 17) / o.w; float n = fbm(g * .62, 3), n2 = fbm(g * .62 + float3(-.24, 0, .24), 3);
            float full = smoothstep(1.05, .35, abs(u) + (.5 - n) * 1.9) * smoothstep(0, 16, up) * exp(-up / 330) * .90; float3 lit = lerp(float3(.070, .020, .017), float3(.60, .225, .095), saturate(.36 - u * .42 + (n - n2) * 3.2)) + float3(1.6, .40, .06) * exp(-up / 13) * .5; lit = lerp(low_ * .74, lit, exp(-max(k - Count.z - 90, 0) / 1450)); c = lerp(c, lit, full);
        }
        return float4(c, d > 0 ? t : 9000);
    }
    [branch] if (OUT && low() > 0)
    {
        float k = low(), far = d > 0 ? exp(-max(t - Count.z - lerp(20, 230, k), 0) / lerp(330, WIDE > 0 ? WIDE : 1500, k)) : 0; float3 air = lerp(float3(.020, .030, .058), d > 0 ? sky(float3(dir.xy, max(dir.z, 0))) * .62 : sky(dir), k);
        c = lerp(air, c, far); [branch] if (WIDE > 0)                                                                                        // the storm drives loose snow over the plain, in long veils near the ground.  The plain climbs .02 to a unit (march_scene.py)
        {
            float s = .02 * dir.y - dir.z, over = Eye.z - .02 * Eye.y, t0 = max((over - 26) / max(s, 1e-4), 0), t1 = min(over / max(s, 1e-4), min(d > 0 ? t : 1e5, 2400)), veil = 0;
            [branch] if (s > 1e-4 && t1 > t0) { float turn = hash(float3(sp.xy, 9)); [unroll] for (int m = 0; m < 8; m++) { float at = lerp(t0, t1, (m + turn) / 8); float3 q = Eye.xyz + dir * at; float up = over - s * at; veil += exp(-up / 7) * smoothstep(.44, .80, fbm(float3(q.x * .011 - Eye.w * .95, q.y * .024 + Eye.w * .10, Eye.w * .22), 3)); }
                c = lerp(c, float3(.050, .062, .108), .85 * (1 - exp(-veil / 8 * min(t1 - t0, 900) * .0105))); }
        }
        return float4(c, d > 0 ? t : 9000);
    }
#ifdef HARBOUR
    [branch] if (WOODS && ShaftB.z > 1)                                                                                                     // smoke from the chimney of the cabin: it stands upright in the picture, leans with the wind and wears thin
    {
        float3 o = ShaftB.xyz; float k = (o.y - Eye.y) / dir.y; float3 q = Eye.xyz + dir * k; float up = q.z - o.z; [branch] if (k > 0 && k < t && up > 0 && up < 190)
        {
            float w = 2.2 + up * .115, u = (q.x - o.x - up * (.16 + up * .0016) - min(up * .08, 5) * sin(up * .045 - Eye.w * .55)) / w; [branch] if (abs(u) < 1.8)
            {
                float3 g = float3(floor((q.x - up * .2) * 2) * .5, 3, floor(q.z * 2) * .5 - Eye.w * 9) * .13; float n = fbm(g, 3), n2 = fbm(g + float3(-.16, 0, .16), 3), full = smoothstep(1.05, .25, abs(u) + (.5 - n) * 1.7) * smoothstep(0, 5, up) * exp(-up / 62) * .62;
                c = lerp(c, lerp(float3(.19, .20, .22), float3(.62, .60, .56), saturate(.46 - u * .30 + (n - n2) * 2.6)) * lerp(.35, lerp(1, .55, GLOOM), EVE), full);
            }
        }
    }
#endif
#ifndef HARBOUR
    [branch] if (MEADOW && ShaftB.z > 1) [unroll] for (int m = 0; m < 3; m++)                                                              // near the summit one stands in the clouds: thin banks of them drift past, each at a height of its own
    {
        float k = (ShaftB.z - 30 + 42 * m - Eye.z) / min(dir.z, -1e-3); if (k <= 0 || k > t) continue; float2 q = Eye.xy + dir.xy * k; float n = fbm(float3(q.x * .0050 - Eye.w * (.020 + .006 * m) + m * 13.7, q.y * .0105 + Eye.w * .007, m * 5 + Eye.w * .016), 4);
        c = lerp(c, float3(.50, .545, .64), .40 * smoothstep(.50, .80, n) * smoothstep(0, 46, t - k) * smoothstep(150, 330, k));
    }
#endif
    if (OUT) { float k = max(t - Count.z - 20, 0); k *= lerp(1, k * k / (k * k + 108900), EVE); return float4(lerp(lerp(float3(.020, .030, .058), lerp(float3(.150, .195, .300), float3(.34, .27, .29), saturate(.36 - dir.x * 1.5)), EVE), c, exp(-k / lerp(330, 420, EVE))), t); }      // the haze in the valleys; towards the evening sun it is golden.  By day it begins softly, or a gateway close by would look as if it were filled with fog
    c = lerp(HALL ? float3(.0100, .0072, .0062) : float3(.003, .004, .008), c, exp(-max(t - Count.z - (HOME ? 60 : HALL ? 40 : 10), 0) / (HALL ? 330 : 210)));
#ifndef HARBOUR
    [branch] if (HOME && ShaftB.z > 1)                                                                                                     // the steam of the kettle on the stove
    {
        float3 o = ShaftB.xyz; float k = (o.y - Eye.y) / dir.y; float3 q = Eye.xyz + dir * k; float up = q.z - o.z; [branch] if (k > 0 && k < t && up > 0 && up < 34)
        {
            float w = .7 + up * .10, u = (q.x - o.x + up * .10 - min(up * .09, 1.6) * sin(up * .22 - Eye.w * 1.3)) / w; [branch] if (abs(u) < 1.8)
            {
                float3 g = float3(floor(q.x * 3) / 3, 3, floor(q.z * 3) / 3 - Eye.w * 5) * .34; float n = fbm(g, 3); c += float3(.30, .27, .24) * smoothstep(1.05, .2, abs(u) + (.5 - n) * 1.8) * smoothstep(0, 2, up) * exp(-up / 11) * .55;
            }
        }
    }
#endif
    [branch] if (HOME) { float beam = beamed(dir, t * .80, t, frac(52.9829189 * frac(dot(sp.xy, float2(.06711056, .00583715))))); return float4(c + lerp(lerp(float3(.42, .64, 1), float3(1.1, .86, .60), SUNNY), float3(.40, .41, .42), MURK) * beam * Moon.w * .00115, t); }
    float beam = 0, far = min(t, 700); [unroll] for (int j = 0; j < 14; j++) { float3 q = Eye.xyz + dir * (far * .45 + far * .55 * (j + hash(float3(sp.xy, j))) / 14); float3 l; float r2; float k = shaftAt(q, l, r2); if (MOUNT) k *= saturate((q.z - ShaftB.z + 6) / 12); [branch] if (k > .001) beam += k * saturate(1 - q.z / 230) * (.7 + .5 * fbm(q * .05 + float3(0, 0, -Eye.w * .12), 1)); }
    return float4(c + (HALL ? float3(1, .80, .56) : MOUNT ? float3(.95, .88, .74) : float3(.50, .76, 1)) * beam * far * .55 / 14 * .00075 * (1 - Live[0].w), t);      // where there is nothing to see, t is endless
}
float4 psJoin(float4 sp : SV_Position, float2 uv : TEXCOORD0) : SV_Target
{
    float4 c = joined(sp, uv);
#ifdef HARBOUR
    [branch] if (ATLAS) { float4 f = Depth4.SampleLevel(Pt, uv, 0); c.rgb = c.rgb * (1 - f.a) + f.rgb; }      // the trees that somebody is walking behind
    [branch] if (ATLAS && Puff[0].w > 0)                                                                     // the castle dives into the sand: clouds of it well up around the walls, drift away and sink
    {
        float3 dir = normalize(there(uv, .5) - Eye.xyz); float t = c.a;
        [loop] for (int g = 0; g < 16; g++)
        {
            if (Puff[g].w <= 0) break; float age = frac(Puff[g].w), seed = floor(Puff[g].w), R = 4 + 11 * sqrt(age); float3 o = Puff[g].xyz + float3(5 * age, 0, R * .50 + 11 * age * (1 - .6 * age)), toEye = -dir; float k = dot(o - Eye.xyz, toEye) / dot(dir, toEye); if (k <= 0 || k > t + 5) continue;
            float3 q = Eye.xyz + dir * k, e = (q - o) / R; float r = length(e); if (r > 1.35) continue; float3 h = float3(q.x * .15 + seed * 7, (q.z + q.y) * .15 - age * 1.3, seed * 3 + age * 1.3); float n = fbm(h, 2), n2 = fbm(h + float3(-.20, .17, 0), 1);
            float full = smoothstep(1.10, .12, r + (.5 - n) * 1.25) * smoothstep(0, .12, age) * pow(1 - age, 1.2) * smoothstep(-1, 4, q.z - Puff[g].z) * saturate((t + 5 - k) / 5) * .85; c.rgb = lerp(c.rgb, lerp(float3(.235, .150, .070), float3(.600, .425, .225), saturate(.45 + (n - n2) * 2.6 + e.z * .28 - e.x * .16)), full);
        }
    }
#endif
    return c;
}
// ---- ice (material 15, in caves and on the summit above the cliffs).  What lies behind it is seen through it, bent by its faces, and bluer the more ice there is in between.  Three steps after the people are in the picture:
// its skin (what shines on it, frost, cracks inside), how thick it is, and then both laid over the finished picture.
#ifdef HARBOUR
struct IO { float4 p : SV_Position; float3 w : W; float3 n : N; float4 st : S; };                  // the water of the harbour, st: how far the nearest wall is (1 = 48 units), 1 = the sea and 0 = a canal
#else
struct IO { float4 p : SV_Position; float3 w : W; float3 n : N; nointerpolation float4 st : S; };
#endif
IO vsIce(float3 p : POSITION, float4 n : NORMAL, float4 st : COLOR) { IO o; o.w = moved(p, n); o.p = gone(n) ? float4(0, 0, -9, 1) : place(o.w); o.n = facing(p, n); o.st = st; return o; }      // st: how milky it is, worn edge, a number of its own, height of the floor nearby
bool upright() { return mul(VP, float4(0, 0, 1, 0)).y > 0; }
float psIceDeep(IO i, bool front : SV_IsFrontFace) : SV_Target                                                                               // the far side minus the near side, as far as no rock is in between
{
    float2 uv = i.p.xy * Size.xy; float z = Depth.SampleLevel(Pt, uv, 0), t = length(i.w - Eye.xyz); if (z > 0) t = min(t, length(there(uv, z) - Eye.xyz)); t -= Count.z; return front == upright() ? t : -t;
}
struct IceSkin { float4 top : SV_Target0; float4 bend : SV_Target1; float4 deep : SV_Target2; };
IceSkin psIceSkin(IO i)
{
    clip(i.p.z - Depth.Load(int3(i.p.xy, 0)));                                                                                                // near things have the larger number
#ifdef HARBOUR
    {
        float3 w = i.w, v = normalize(Eye.xyz - w); float t = length(w - Eye.xyz), far = t / 1150 * 1080 / max(Size.w, 1) * 1.1, salt = i.st.y, e = max(.45, far); float2 g0 = w.xy; float h = waves(g0, salt, far);
        float3 n = normalize(float3(h - waves(g0 + float2(e, 0), salt, far), h - waves(g0 + float2(0, e), salt, far), e * 1.55)), r = reflect(-v, n), shine = 0; float nv = saturate(dot(n, v)), turn = hash(float3(i.p.xy, 7)) * 6.283; float3 soft = light(w, normalize(float3(n.xy * .5, 1)), .15, -1, turn);
        float4 ms = mul(MoonVP, float4(w, 1)); float open = MoonS.SampleCmpLevelZero(Cmp, ms.xy * float2(.5, -.5) + .5, ms.z); float3 key = lerp(float3(.50, .66, 1), float3(1, .88, .68), EVE) * Moon.w * open * (1 - .9 * GLOOM); float sg = saturate(dot(r, Moon.xyz)); shine += key * (pow(sg, 40) * .55 + pow(sg, 420) * 9);
        [loop] for (int k = 0; k < (int)Count.x; k++) { float3 d = Lamp[k].xyz - w; float r2 = dot(d, d); if (r2 > 190 * 190) continue; float a = sqrt(r2), p = Lamp[k].w / (4 * PI * PI * max(r2, 800)) * smoothstep(190, 120, a); if (p < .003) continue; float g = saturate(dot(r, d / a)); shine += float3(1, .50, .20) * p * (pow(g, 24) * .8 + pow(g, 190) * 7); }
        float3 m = reflect(-v, normalize(n * float3(.62, .62, 1))); float up = saturate(m.z); float3 air = lerp(lerp(float3(.020, .030, .058), lerp(float3(.62, .66, .66), float3(.20, .38, .62), smoothstep(.25, .95, up)), EVE), float3(.30, .31, .335) * lerp(1.1, .8, up), GLOOM); float cloud = fbm(float3((w.xy + m.xy / max(up, .2) * 900) * .0021 + Eye.w * .006, 4), 3); air *= lerp(1, 1.45, smoothstep(.50, .68, cloud) * (1 - GLOOM)); air = lerp(soft * float3(.16, .14, .12), air, saturate(i.st.z * 1.1 - .05));      // below a wall or a vault it mirrors only dim stone
        float got = 0, a = 1.5, was = 0; float2 to = 0;
        [loop] for (int g2 = 0; g2 < 24; g2++)
        {
            float3 h2 = w + m * a; float2 u = onPicture(h2); if (any(abs(u - .5) > .49)) break; float sz = Depth.SampleLevel(Pt, u, 0), gap = length(h2 - Eye.xyz) - length(there(u, sz) - Eye.xyz);
            if (sz > 0 && gap > .2 && gap < 6 + (a - was) * 1.25 && (!ATLAS || there(u, sz).z > WATER + .3)) { got = saturate(1.25 - a / 190) * saturate((.49 - max(abs(u.x - .5), abs(u.y - .5))) * 10); to = u; break; } was = a; a = a * 1.13 + .9;
        }
        float3 mirror = lerp(air, min(Scene.SampleLevel(Lin, to, 0).rgb, 4), got); float F = .135 + .80 * pow(1 - nv, 4);
        float2 c = floor(w.xy * 2) * .5; float off = i.st.x * 48, T = Eye.w, beat = perlin(float3(c * .045, T * .22)), lap = 1.1 + 1.0 * sin(T * .9 + beat * 8) * lerp(.45, 1, salt) + 1.1 * perlin(float3(c * .30, T * .45));      // foam where it laps against a wall, and thin streaks of it that drift in front
        float rim = smoothstep(lap + .9, lap - .5, off) * .50 + smoothstep(.045, .010, abs(perlin(float3(c * float2(.075, .11) + float2(0, T * .05), T * .11)))) * smoothstep(20, 3, off) * lerp(.07, .17, salt) * step(.30, hash(float3(c, 3))); rim += salt * smoothstep(.95, 1.55, h) * .16;
        float2 cg = float2(floor(w.x * .8) + .5, c.y); float glint = step(.9990, hash(float3(cg, floor(T * 3)))) * smoothstep(.05, .45, perlin(float3(w.xy * .012, T * .05))) * smoothstep(-.1, .6, h + .3) * open * EVE * (1 - GLOOM); shine += key * glint * 1.6;
        float3 U = float3(0, .669, .743), side = n - v * dot(n, v); IceSkin o; o.top = float4(shine * .42 + mirror * F + soft * float3(.92, .96, 1) * rim * .75, rim); o.bend = float4(-side.x / (240 * Size.z / Size.w), dot(side, U) / 240 * (upright() ? 1 : -1), t - Count.z, 1); float2 wd = w.xy + n.xy * 9; float open2 = saturate(i.st.x * 1.15 - .1) * salt, sand = perlin(float3(wd * .0042, 4)) + .5 * perlin(float3(wd * .0125, 9)); o.deep = float4(soft * lerp(float3(1.10, 1.16, .92), float3(.70, .80, .98), saturate(open2 * .75 + sand * .55)), 1); return o;      // green close to the walls, darker and bluer further out
    }
#endif
    [branch] if (EARTH)                                                                                                                       // water: clear, with the lamps and the walls in its waves, and a bright thread where it touches the rock
    {
        float3 w = i.w, v = normalize(Eye.xyz - w); const float e = .35; float h = lapping(w.xy); float3 n = normalize(float3(h - lapping(w.xy + float2(e, 0)), h - lapping(w.xy + float2(0, e)), e * 1.9)), r = reflect(-v, n), soft = 0, shine = 0; float nv = saturate(dot(n, v)), turn = hash(float3(i.p.xy, 7)) * 6.283;
        [loop] for (int k = 0; k < (int)Count.x; k++)
        {
            float3 d = Lamp[k].xyz - w; float r2 = dot(d, d); if (r2 > 190 * 190) continue; float a = sqrt(r2); float3 l = d / a; float p = Lamp[k].w / (4 * PI * PI * max(r2, 800)) * smoothstep(190, 120, a); if (p < .003) continue; p *= dark(w + float3(0, 0, 1), float3(0, 0, 1), k, turn, 4);
            float3 tint = Live[k].z > .5 ? float3(.56, .78, 1) : float3(1, .50, .20); soft += tint * p; float g = saturate(dot(r, l)); shine += tint * p * (pow(g, 24) * .8 + pow(g, 190) * 7) * (LAIR && Live[k].z > .5 ? .10 : 1);      // day that comes in from afar has no lamp one could see in the water
        }
        float F = .09 + .80 * pow(1 - nv, 4); float3 mirror = float3(.010, .012, .022) + soft * .05, m = reflect(-v, normalize(n * float3(.55, .55, 1))); float got = 0, best = 900; float2 to = 0;
        [loop] for (int g = 0; g < (int)Count.y; g++)
        {
            if (Look[g].w < 0 && Look[g].w > -.9) continue; float3 pn = normalize(float3(0, -1, Look[g].y)); float a = dot(Who[g].xyz - w, pn) / dot(m, pn); if (a <= .2 || a >= best) continue; float3 h1 = w + m * a - Who[g].xyz; if (abs(h1.x) > Look[g].z || h1.z < -.5 || h1.z > Look[g].x) continue;
            float2 u = onPicture(w + m * a); if (Sprites.SampleLevel(Pt, u, 0).a > .5) { best = a; got = saturate(1 - a / 70); to = u; }
        }
        [branch] if (got <= 0) { float a = 1.5, was = 0; [loop] for (int g2 = 0; g2 < 26; g2++)
            {
                float3 h2 = w + m * a; float2 u = onPicture(h2); if (any(abs(u - .5) > .49)) break; float sz = Depth.SampleLevel(Pt, u, 0), gap = length(h2 - Eye.xyz) - length(there(u, sz) - Eye.xyz);
                if (sz > 0 && gap > .2 && gap < 6 + (a - was) * 1.2) { got = saturate(1.1 - a / 150) * saturate((.49 - max(abs(u.x - .5), abs(u.y - .5))) * 12); to = u; break; } was = a; a = a * 1.12 + .9;
            } }
        mirror = lerp(mirror, min(Scene.SampleLevel(Lin, to, 0).rgb, 4), got);
        float2 uv = i.p.xy * Size.xy; float under = Depth.SampleLevel(Pt, uv, 0), thin = under > 0 ? length(there(uv, under) - Eye.xyz) - length(w - Eye.xyz) : 90; float2 c = floor(w.xy * 2) * .5;      // how much water there is below this spot
        float lap = 1.5 + 1.1 * sin(Eye.w * 1.1 + perlin(float3(c * .06, 4)) * 9) + 1.3 * perlin(float3(c * .35, Eye.w * .5)), rim = smoothstep(lap + 1.2, lap - .6, thin) * .30 + smoothstep(.55, .9, h) * .08; if (hash(float3(c, floor(Eye.w * 2.5))) > .9988) shine += soft * 2.2;
        float3 U = float3(0, .669, .743), side = n - v * dot(n, v); IceSkin o; o.top = float4(shine * .55 + mirror * F + (soft * .62 + .015) * rim, rim * .5); o.bend = float4(-side.x / (240 * Size.z / Size.w), dot(side, U) / 240 * (upright() ? 1 : -1), length(w - Eye.xyz) - Count.z, 1); o.deep = float4(soft, 0); return o;
    }
    float3 w = i.w, v = normalize(Eye.xyz - w), n0 = normalize(i.n), q = floor(w * 2) * .5 + .25; float level = smoothstep(.80, .97, n0.z), ground = i.st.w > .998 ? 0 : i.st.w * 255 - 120, high = OUT ? 1 : lerp(1, .08, smoothstep(0, 1, saturate((w.z - ground - 60) / 70)));
    float3 b = float3(perlin(w * .15 + i.st.z * 31), perlin(w * .15 + 57), perlin(w * .15 + 93)) * .60 + float3(perlin(w * .55 + 11), perlin(w * .55 + 71), perlin(w * .55 + 133)) * .34;
    float3 n = normalize(n0 + b * lerp(.45, .06, level)); n = normalize(n + v * max(.08 - dot(n, v), 0)); float nv = saturate(dot(n, v)); float3 into = refract(-v, n, .763), r = reflect(-v, n), key = OUT ? Moon.xyz : normalize(float3(-.45, .55, .70));
    float3 soft = float3(.16, .17, .34) * .22 + .42 / PI * float3(.40, .50, 1) * (.3 + .7 * saturate(dot(n, key))), shine = .42 * float3(.40, .50, 1) * (pow(saturate(dot(r, key)), 22) * 1.1 + pow(saturate(dot(r, normalize(float3(.5, -.1, .85)))), 60) * .8); float turn = hash(float3(i.p.xy, 7)) * 6.283; [branch] if (OUT) { soft = light(w, n, .5, -1, turn) * 1.15; shine *= Moon.w * PI / .42; }
    [loop] for (int k = 0; k < (int)Count.x; k++)
    {
        float3 d = Lamp[k].xyz - w; float r2 = dot(d, d); if (r2 > 190 * 190) continue; float a = sqrt(r2); float3 l = d / a; float e = Lamp[k].w / (4 * PI * PI * max(r2, 800)) * smoothstep(190, 120, a); if (e < .003) continue; e *= dark(w, n, k, turn, 4);
        float3 tint = Live[k].z > .5 ? float3(.34, .66, 1) : float3(1, .50, .20); if (!OUT) soft += tint * e * (.40 + .60 * saturate(.5 + .5 * dot(n, l))); shine += tint * e * (pow(saturate(dot(r, l)), 30) * 1.6 + pow(saturate(dot(r, l)), 240) * 7);
    }
    float3 sl; float s2, sk = shaftAt(w, sl, s2); if (sk > 0) { float3 e = float3(.55, .78, 1) * ShaftA.w / (4 * PI * PI * s2) * sk; soft += e * (.35 + .65 * saturate(dot(n, sl))); shine += e * pow(saturate(dot(r, sl)), 30) * 1.6; }
    [loop] for (int a0 = 0; a0 < (int)Count.y; a0++) if (Look[a0].w < -1.5 && Look[a0].w > -2.5) { float3 d = w - Who[a0].xyz - float3(0, 0, 22); soft += float3(.03, .13, .19) * alive() * exp(-dot(d, d) / 700) * .8; }      // the ice around it glows with it
    [branch] if (!FIGHT && Lens.x > .5) { [loop] for (int g0 = 0; g0 < (int)Count.y; g0++) if (Look[g0].w < -2.5) { float3 to, e = star(g0, w, to); soft += e * (.40 + .60 * saturate(.5 + .5 * dot(n, to))); shine += e * (pow(saturate(dot(r, to)), 30) * 1.6 + pow(saturate(dot(r, to)), 240) * 5); } }
    float inner = 0; [unroll] for (int j = 0; j < 4; j++)                                                                                     // cracks at different depths, so they move against each other
    {
        float deep = 1.2 + j * (2.4 + j * 1.5); float3 c = w + into * deep; float a1 = abs(perlin(c * float3(.075, .075, .045) + i.st.z * 19 + j * 3.7)), a2 = abs(perlin(c * .19 + j * 5 + 40));
        inner += ((1 - smoothstep(0, .030, a1)) * .85 + (1 - smoothstep(0, .018, a2)) * .30) * exp(-deep * .06);
    }
    inner *= lerp(1, .6, level); inner += lerp(.55, .22, level) * smoothstep(.52, .90, fbm((w + into * 6) * .05 + i.st.z * 7, 2)) + 1.2 * step(.985, hash(floor((w + into * 4) * .8)));      // milky clouds and small bubbles
    float frost = saturate(i.st.x * 1.25 * smoothstep(.36, .72, fbm(q * lerp(float3(.42, .42, .085), .42, smoothstep(.3, .8, n0.z)), 2) + n0.z * .16) + i.st.y * .34 * smoothstep(.40, .70, fbm(q * .5 + 20, 1)) + (1 - level) * smoothstep(.45, .95, n0.z) * smoothstep(.42, .66, fbm(q * .14 + 60, 2)) * .75);
    float grain = .86 + .28 * hash(q); float3 rime = float3(.60, .70, .84) * grain * soft * 1.25; if (hash(q * 1.7 + 3) > .996) rime *= 3;
    float F = .10 + .75 * pow(1 - nv, 5); float3 mirror = float3(.010, .015, .030) + float3(.20, .33, .52) * smoothstep(.1, .95, dot(r, key)) + float3(.07, .10, .16) * smoothstep(.3, 1, dot(r, normalize(float3(.8, .2, .5))));
    [branch] if (n0.z > .8)                                                                                                                   // a frozen floor shows the people on it and the walls behind, upside down
    {
        F = max(F, .30); mirror = float3(.010, .015, .030); float3 m = reflect(-v, normalize(n0 + b * .045)); float got = 0; float2 to = 0; float best = 900;
        [loop] for (int g = 0; g < (int)Count.y; g++)
        {
            if (Look[g].w < 0 && Look[g].w > -.9) continue; float3 pn = normalize(float3(0, -1, Look[g].y)); float a = dot(Who[g].xyz - w, pn) / dot(m, pn); if (a <= .2 || a >= best) continue; float3 h = w + m * a - Who[g].xyz; if (abs(h.x) > Look[g].z || h.z < -.5 || h.z > Look[g].x) continue;
            float2 u = onPicture(w + m * a); if (Sprites.SampleLevel(Pt, u, 0).a > .5) { best = a; got = 1.6 * saturate(1 - a / 70); to = u; }
        }
        [branch] if (got <= 0) { float a = 1.5, was = 0; [loop] for (int g2 = 0; g2 < 30; g2++)
            {
                float3 h = w + m * a; float2 u = onPicture(h); if (any(abs(u - .5) > .49)) break; float sz = Depth.SampleLevel(Pt, u, 0), gap = length(h - Eye.xyz) - length(there(u, sz) - Eye.xyz);
                if (sz > 0 && gap > .2 && gap < 6 + (a - was) * 1.2) { float lo = was, hi = a; [unroll] for (int e = 0; e < 5; e++) { float mid = (lo + hi) / 2; h = w + m * mid; u = onPicture(h); if (length(h - Eye.xyz) > length(there(u, Depth.SampleLevel(Pt, u, 0)) - Eye.xyz) + .2) hi = mid; else lo = mid; } got = saturate(1.15 - a / 210) * saturate((.49 - max(abs(u.x - .5), abs(u.y - .5))) * 12); to = u; break; }
                was = a; a = a * 1.10 + .9;
            } }
        mirror = lerp(mirror, min(Scene.SampleLevel(Lin, to, 0).rgb, 4), saturate(got) ); if (got > 1) mirror *= 1.35;
        [loop] for (int f = 0; f < (int)Count.y; f++) { float2 d = w.xy - Who[f].xy; if (abs(w.z - Who[f].z) < 5.4 && Look[f].w > 0) soft *= 1 - .45 * exp(-dot(d, d) / (Who[f].w * Who[f].w * .5)); }
    }
    float3 U = float3(0, .669, .743), even = normalize(n0 + float3(perlin(w * .10 + 7), perlin(w * .10 + 47), perlin(w * .10 + 87)) * .14), side = even - v * dot(even, v); IceSkin o; o.top = float4((shine * (1 - frost * .8) * lerp(1, .22, level) + mirror * F * (1 - frost) + rime * frost) * high, frost); o.bend = float4(-side.x / (240 * Size.z / Size.w), dot(side, U) / 240 * (upright() ? 1 : -1), length(w - Eye.xyz) - Count.z, 1); o.deep = float4(soft * high, inner); return o;
}
// the finished picture seen through the ice
float4 psFrozen(float4 sp : SV_Position, float2 uv : TEXCOORD0) : SV_Target
{
    int3 at = int3(sp.xy, 0); float4 here = Scene.Load(at), bend = GlowA.Load(at); float cover = bend.w; if (cover < .004) return here; float front = bend.z / cover + Count.z; if (here.a < front - .4) return here;      // somebody stands in front of it
#ifdef HARBOUR
    { float4 top = Depth4.Load(at), deep = GlowB.Load(at) / cover; float2 to = uv + bend.xy / cover * clamp(here.a - front, 0, 26) * .34; float4 back = Scene.SampleLevel(Lin, to, 0); if (back.a < front) back = here; float way = clamp(back.a - front, 0, 160);      // what lies behind the water of the harbour: soon nothing but its own green and blue
      float3 c = back.rgb * exp(-way * float3(.075, .030, .024)) + deep.rgb * float3(.011, .070, .096) * (1 - exp(-way * .040)); c = c * (1 - top.a / cover) + top.rgb / cover; return float4(lerp(here.rgb, c, cover), cover > .5 ? front : here.a); }
#endif
    float4 top = Depth4.Load(at), deep = GlowB.Load(at) / cover; float thick = clamp(Sprites.Load(at).r, 0, 90); float2 to = uv + bend.xy / cover * min(thick, 22) * .30;
    [loop] for (int i = 0; i < (int)Count.y; i++) if (Look[i].w < -1.5 && Look[i].w > -2.5) { float2 mid = onPicture(Who[i].xyz + float3(0, 0, 3)), d = (uv - mid) * float2(240 * Size.z / Size.w, 240); d.y *= upright() ? 1 : -1; d.y += 20; float k = lerp(.64, 1, smoothstep(26, 44, length(d))); to = mid + (uv - mid + (to - uv) * smoothstep(20, 50, length(d))) * k; }      // so much ice is a lens: what is frozen in it looks bigger
    float4 back = Scene.SampleLevel(Lin, to, 0); if (back.a < front) back = here;
    [branch] if (EARTH) { float way = clamp(back.a - front, 0, thick); float3 c = back.rgb * exp(-way * float3(.060, .022, .014)) + deep.rgb * float3(.018, .078, .100) * (1 - exp(-way * .055)); c = c * (1 - top.a / cover) + top.rgb / cover; return float4(lerp(here.rgb, c, cover), here.a); }
    float path = clamp(back.a - front, 0, thick), h = exp(-max(front - Count.z - 10, 0) / 210); float3 c = back.rgb * exp(-path * float3(.034, .013, .007));
    c += deep.rgb * h * (float3(.012, .075, .155) * (1 - exp(-path * .05)) + float3(.42, .66, .86) * .13 * deep.w * saturate(path / 6)); c = c * (1 - top.a / cover) + top.rgb / cover * h; return float4(lerp(here.rgb, c, cover), cover > .5 ? min(here.a, front + min(path, 14)) : here.a);
}
float4 psHalf(float4 p : SV_Position, float2 uv : TEXCOORD0) : SV_Target { float4 c = 0; [unroll] for (int i = 0; i < 4; i++) { float4 q = Scene.SampleLevel(Pt, uv + (float2(i & 1, i >> 1) - .5) * Size.xy, 0); c += float4(min(q.rgb, 8), q.a); } return c * .25; }
float4 psHot(float4 p : SV_Position, float2 uv : TEXCOORD0) : SV_Target { float3 c = 0; [unroll] for (int i = 0; i < 4; i++) { float3 q = max(Scene.SampleLevel(Lin, uv + (float2(i & 1, i >> 1) * 2 - 1) * Size.xy, 0).rgb, 0); float m = max(q.r, max(q.g, q.b)); c += q / max(m, .001) * clamp(m - .55, 0, 6); } return float4(c * .25, 1); }      // the whole colour gets weaker, not each part of it, or the glow of a lamp would turn red
float4 psDown(float4 p : SV_Position, float2 uv : TEXCOORD0) : SV_Target { float3 c = 0; [unroll] for (int i = 0; i < 4; i++) c += Scene.SampleLevel(Lin, uv + (float2(i & 1, i >> 1) * 2 - 1) * Size.xy * 4, 0).rgb; return float4(c * .25, 1); }
float3 row(float2 uv, float2 d) { float3 c = 0; float w = 0; [unroll] for (int i = -12; i <= 12; i++) { float g = exp(-i * i / 50.0); c += Scene.SampleLevel(Lin, uv + d * i, 0).rgb * g; w += g; } return c / w; }
float2 texel(Texture2D t) { float w, h; t.GetDimensions(w, h); return 1 / float2(w, h); }
float4 psBlurX(float4 p : SV_Position, float2 uv : TEXCOORD0) : SV_Target { return float4(row(uv, float2(texel(Scene).x, 0)), 1); }
float4 psBlurY(float4 p : SV_Position, float2 uv : TEXCOORD0) : SV_Target { return float4(row(uv, float2(0, texel(Scene).y)), 1); }

// the place in the picture, counted from the top as people see it. Unity keeps its pictures upside down in memory, the test program can do both.
float2 seen(float2 uv) { return float2(uv.x, mul(VP, float4(0, 0, 1, 0)).y > 0 ? uv.y : 1 - uv.y); }
float4 psLast(float4 sp : SV_Position, float2 uv : TEXCOORD0) : SV_Target
{
    LOW = low(); [branch] if (Mood[1].w > 0) uv.x += Mood[0].x * sin(seen(uv).y * Mood[0].y * 6.2832 + Mood[0].z); float4 m = Scene.SampleLevel(Pt, uv, 0);
#if DRY >= 2
    float hot = smoothstep(620, 1700, m.a) * smoothstep(-.02, .10, uv.y); [branch] if (hot > .01)                                            // hot air over the sand: only what is far away trembles, and it rises
    {
        float t = Eye.w; float2 h = float2(sin(uv.y * 165 + t * 5.4 + 2.6 * sin(uv.x * 17 + t * .8)) + .6 * sin(uv.y * 290 + uv.x * 46 + t * 8.1), .6 * sin(uv.y * 170 + uv.x * 61 + t * 7.2));
        uv += h * hot * (.55 + .45 * sin(uv.x * 9 - t * .55 + uv.y * 13)) * 3.2 * Size.w / 1080 * Size.xy; m = Scene.SampleLevel(Lin, uv, 0);
    }
#endif
    float big = 15 * Size.w / 1080, k = coc(m.a) * big; float3 c = m.rgb; float w = 1;
    float most = k; [unroll] for (int e = 0; e < 8; e++) { float2 o = float2(cos(e * .7854), sin(e * .7854)) * big * (e & 1 ? .5 : 1); most = max(most, coc(Depth4.SampleLevel(Lin, uv + o * Size.xy, 0).a) * big); }      // anything blurred here or next to here?
    float reach = LOW > 0 ? min(big, most + 1) : big;                                                                                        // from a low camera what is far away blurs only a little: all samples go where they count, or a lit window becomes a star instead of a dot
    [branch] if (most > .5) [loop] for (int i = 0; i < 40; i++)
    {
        float r = sqrt((i + .5) / 40) * reach, a = i * 2.39996; float4 q = Depth4.SampleLevel(Lin, uv + float2(cos(a), sin(a)) * r * Size.xy, 0); float kq = coc(q.a) * big, g = saturate((q.a < m.a - 4 ? kq : min(kq, k)) - r + 1); c += min(q.rgb, 8) * g; w += g;
    }
    c /= w; [branch] if (Mood[1].y > 0)                                                                                                  // a memory: everything softens, and the colours drift apart to both sides
    {
        float big3 = Size.w / 1080, far = max(k, 3.2 * big3); float2 apart = float2(5.5 * big3 * Mood[1].y * Size.x, 0); float3 d = 0;
        [loop] for (int j2 = 0; j2 < 20; j2++) { float r = sqrt((j2 + .5) / 20) * far, a = j2 * 2.39996; float2 q = uv + float2(cos(a), sin(a)) * r * Size.xy; d += min(float3(Depth4.SampleLevel(Lin, q + apart, 0).r, Depth4.SampleLevel(Lin, q, 0).g, Depth4.SampleLevel(Lin, q - apart, 0).b), 8); }
        c = lerp(c, d / 20, Mood[1].y);
    }
    c += GlowA.SampleLevel(Lin, uv, 0).rgb * .62 + GlowB.SampleLevel(Lin, uv, 0).rgb * .85;
    if (DESERT) { [loop] for (int f2 = 0; f2 < 3; f2++)                                                                                   // single grains that the wind carries through the picture
    {
        float near = .8 + f2 * .5, big2 = Size.w / 1080; float2 cell = float2(230, 150) * near, at = seen(uv) * Size.zw / big2 + float2(Eye.x, -Eye.y * .67 * lerp(1, .15, LOW)) * 4.5 * near; at += float2(-190 * near * Eye.w, 22 * near * Eye.w + 16 * sin(Eye.w * .9 + f2 * 2 + at.x * .006)); at.x += f2 * 517; float2 id = floor(at / cell), in_ = at - id * cell; float3 h = float3(hash(float3(id, f2)), hash(float3(id, f2 + 20)), hash(float3(id, f2 + 40)));
        float r = (.7 + .7 * h.z) * near; float2 e = (in_ - cell * (.2 + .6 * h.xy)) * float2(.42, 1); float g = dot(e, e) / (r * r); if (g < 5 && h.z > .45) c += exp(-g) * lerp(float3(.62, .47, .28), float3(.40, .25, .17), RUIN) * (FIGHT ? .07 * smoothstep(.30, .46, uv.y) : .10);
    } }
    else if (OUT && !MEADOW) [loop] for (int f = 0; f < 6; f++)                                                                                          // falling snow in six sheets, the near ones bigger, faster and softer
    {
        float near = .55 + f * .27, big2 = Size.w / 1080; float2 cell = float2(105, 105) * near, at = seen(uv) * Size.zw / big2 + float2(Eye.x, -Eye.y * .67 * lerp(1, .15, LOW)) * 4.5 * near; at += FORGE ? float2(-34 * near * Eye.w + 26 * sin(Eye.w * .7 + f * 2 + at.y * .008), 40 * near * Eye.w) : float2((WIDE > 0 ? -118 : 26) * near * Eye.w + 14 * sin(Eye.w * .5 + f * 2 + at.y * .004), -62 * near * Eye.w); at.x += f * 517;
        float2 id = floor(at / cell), in_ = at - id * cell; float3 h = float3(hash(float3(id, f)), hash(float3(id, f + 20)), hash(float3(id, f + 40))); float r = (.8 + 1.1 * h.z) * near * (f == 5 ? 2.6 : 1); float2 e = in_ - cell * (.2 + .6 * h.xy); float g = dot(e, e) / (r * r);
        [branch] if (FORGE) { if (g < 5 && h.z > .93) c += exp(-g * 1.4) * float3(1.7, .56, .12) * (f == 5 ? .16 : .75) * saturate(.25 + .9 * sin(Eye.w * (2 + 4 * h.x) + h.y * 40)); continue; }
        [branch] if (g < 5 && h.z > .25) c += exp(-g) * (f == 5 ? .035 : .16) * (float3(.62, .74, .95) * .55 + GlowB.SampleLevel(Lin, uv, 0).rgb * 5);
    }
    else [loop] for (int j = 0; j < 46; j++)                                                                                                  // dust drifting between the lens and the cave
    {
        float2 e = (seen(uv) - Dust[j].xy) * Size.zw * 1080 / Size.w; float g = dot(e, e) / (Dust[j].z * Dust[j].z); [branch] if (g < 5) c += exp(-g) * Dust[j].w * (FIRES ? float3(3.4, 1.05, .16) : (HOME ? float3(.34, .27, .20) * .6 : MEADOW ? float3(.78, .70, .42) * lerp(.8, .3, GLOOM) : float3(.30, .41, .55)) + GlowB.SampleLevel(Lin, uv, 0).rgb * 6);
    }
    float2 v = (uv - float2(.5, .5)) * float2(1.05, 1.12); if (FIGHT) { v *= float2(1.30, 1.16); c *= 1 - .42 * pow(saturate((length(v) - .34) / .46), 1.3); } else c *= 1 - (OUT ? .50 : HOME ? .58 : .72) * pow(saturate((length(v) - .28) / .46), 1.3);
    c *= 1.9; c = saturate(c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14)); float y = dot(c, float3(.2126, .7152, .0722)); c = saturate(y + (c - y) * 1.08); [branch] if (Mood[1].w > 0) { c = max(lerp(y, c, lerp(1, Mood[1].x, Mood[1].w)), 0); c = lerp(c, y * float3(1.16, .98, .66) + float3(.012, .007, 0), Mood[0].w); c *= 1 - Mood[1].z * saturate(dot(v, v) * 3.2); } c = c < .0031308 ? c * 12.92 : 1.055 * pow(max(c, 1e-6), 1 / 2.4) - .055;
    return float4(c + (hash(float3(sp.xy, 21)) - .5) / 255, 1);
}
