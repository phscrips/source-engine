#!/usr/bin/env python3
# Super Combine V24 + Mod Menu Patcher (HL2 Android - AR2 Warp Cannon Todos Efeitos Double-Sided 100% Grudados no Cano)

import glob, os, re, textwrap

def remove_func(text, sig_regex):
    m = re.search(sig_regex, text)
    if not m:
        return text
    brace_start = text.find("{", m.end() - 1)
    if brace_start == -1:
        return text
    depth = 0
    i = brace_start
    while i < len(text):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[:m.start()] + text[i + 1:]
        i += 1
    return text

sprite_inc = "Sprite.h"
for p in glob.glob("game/**/[Ss]prite.h", recursive=True):
    sprite_inc = os.path.basename(p)
    break

# =====================================================================
# 1) WARP CANNON V24 NA AR2 (SYNC CLIENTE VIEWMODEL MUZZLE 100% GRUDADO) EM weapon_ar2.h E weapon_ar2.cpp
# =====================================================================
has_native_concussive = False
wscript_txt = ""
for ws in glob.glob("game/server/**/wscript", recursive=True):
    with open(ws, "r", encoding="utf-8", errors="ignore") as f:
        wscript_txt += f.read() + "\n"
for p in glob.glob("game/server/hl2/*.cpp"):
    with open(p, "r", encoding="utf-8", errors="ignore") as f:
        if "void CreateConcussiveBlast(" in f.read():
            fname = os.path.basename(p)
            if fname in wscript_txt or fname == "npc_strider.cpp":
                has_native_concussive = True
                break

h_path = "game/server/hl2/weapon_ar2.h"
with open(h_path, "r", encoding="utf-8", errors="ignore") as f:
    h_txt = f.read()

needed_members = [
    ("m_hWarpChargeSprite",    "\tEHANDLE\t\tm_hWarpChargeSprite;"),
    ("m_hWarpPinchSprite",     "\tEHANDLE\t\tm_hWarpPinchSprite;"),
    ("m_hWarpBlackSprite",     "\tEHANDLE\t\tm_hWarpBlackSprite;"),
    ("m_hWarpBlackAuraSprite", "\tEHANDLE\t\tm_hWarpBlackAuraSprite;"),
    ("m_hWarpHaloSprite",      "\tEHANDLE\t\tm_hWarpHaloSprite;"),
    ("m_hWarpMidHaloSprite",   "\tEHANDLE\t\tm_hWarpMidHaloSprite;"),
    ("m_hWarpCoreSprite",      "\tEHANDLE\t\tm_hWarpCoreSprite;"),
    ("m_hWarpGuideBeam",       "\tEHANDLE\t\tm_hWarpGuideBeam;"),
    ("m_hWarpLight",           "\tEHANDLE\t\tm_hWarpLight;"),
    ("m_flWarpChargeStart",    "\tfloat\t\tm_flWarpChargeStart;"),
    ("m_flWarpCooldownEnd",    "\tfloat\t\tm_flWarpCooldownEnd;"),
    ("m_flNextChargeShake",    "\tfloat\t\tm_flNextChargeShake;"),
    ("m_bWarpShotActive",      "\tbool\t\tm_bWarpShotActive;"),
    ("m_bWarpDarkStarted",     "\tbool\t\tm_bWarpDarkStarted;"),
    ("m_bWarpBlueStarted",     "\tbool\t\tm_bWarpBlueStarted;"),
    ("m_bWarpPhase2Started",   "\tbool\t\tm_bWarpPhase2Started;"),
    ("StartWarpChargeEffect",  "\tvoid\t\tStartWarpChargeEffect( CBasePlayer *pPlayer );"),
    ("StopWarpChargeEffect",   "\tvoid\t\tStopWarpChargeEffect( void );"),
    ("UpdateWarpCannonEffects","\tvoid\t\tUpdateWarpCannonEffects( void );"),
    ("FireWarpCannon",         "\tvoid\t\tFireWarpCannon( CBasePlayer *pPlayer );"),
]
missing_h = [decl for key, decl in needed_members if key not in h_txt]
if missing_h:
    anchor = "m_flWarpChargeStart;" if "m_flWarpChargeStart;" in h_txt else "m_bShotDelayed;"
    h_txt = h_txt.replace(anchor, anchor + "\n" + "\n".join(missing_h), 1)
if "Holster(" not in h_txt:
    h_txt = h_txt.replace("m_bShotDelayed;", "m_bShotDelayed;\npublic:\n\tvirtual bool\tHolster( CBaseCombatWeapon *pSwitchingTo = NULL );\nprivate:", 1)

with open(h_path, "w", encoding="utf-8") as f:
    f.write(h_txt)

cpp_path = "game/server/hl2/weapon_ar2.cpp"
with open(cpp_path, "r", encoding="utf-8", errors="ignore") as f:
    txt = f.read()

txt = re.sub(r'#include\s+"[Ss]prite\.h"\s*\n?', '', txt)
txt = re.sub(r'extern\s+void\s+CreateConcussiveBlast\s*\([^;]*\)\s*;', '', txt)
txt = re.sub(r'#define\s+(?:WARP_|HAS_NATIVE_CONCUSSIVE)[A-Z0-9_]*[^\n]*\n?', '', txt)
txt = re.sub(r'ConVar\s+mod_warp_(?:cannon|fx_\w+)\s*\([^;]*\)\s*;\s*\n?', '', txt)
txt = re.sub(r'extern\s+ConVar\s+(?:mod_super_combine|mod_sc_shield)\s*;\s*\n?', '', txt)

needed_includes = [
    f'#include "{sprite_inc}"',
    '#include "beam_shared.h"',
    '#include "te_effect_dispatch.h"',
    '#include "shake.h"',
    '#include "baseviewmodel_shared.h"',
    '#include "engine/IEngineSound.h"',
    '#include "takedamageinfo.h"',
    '#include "gamerules.h"',
    '#include "prop_combine_ball.h"',
    '#include "soundent.h"',
]
missing_inc = [inc for inc in needed_includes if inc not in txt]
if missing_inc:
    inc_block = "\n".join(missing_inc) + "\n"
    txt = txt.replace('#include "weapon_ar2.h"', '#include "weapon_ar2.h"\n' + inc_block, 1) if '#include "weapon_ar2.h"' in txt else inc_block + txt

concussive_decl = (
    "#define HAS_NATIVE_CONCUSSIVE_BLAST 1\n"
    "extern void CreateConcussiveBlast( const Vector &origin, const Vector &surfaceNormal, CBaseEntity *pOwner, float magnitude );\n"
    if has_native_concussive
    else "#define HAS_NATIVE_CONCUSSIVE_BLAST 0\n"
)

warp_defines = textwrap.dedent(r"""
ConVar mod_warp_cannon( "mod_warp_cannon", "0", FCVAR_REPLICATED, "Ativa o Warp Cannon no tiro secundario da AR2" );
ConVar mod_warp_fx_state( "mod_warp_fx_state", "0", FCVAR_REPLICATED, "Estado visual cliente do Warp Cannon (0=off, 1=charge, 2=cooldown)" );
ConVar mod_warp_fx_time( "mod_warp_fx_time", "0", FCVAR_REPLICATED, "Timestamp do estado visual do Warp Cannon" );
ConVar mod_warp_fx_hx( "mod_warp_fx_hx", "0", FCVAR_REPLICATED, "Impacto X do Warp Cannon" );
ConVar mod_warp_fx_hy( "mod_warp_fx_hy", "0", FCVAR_REPLICATED, "Impacto Y do Warp Cannon" );
ConVar mod_warp_fx_hz( "mod_warp_fx_hz", "0", FCVAR_REPLICATED, "Impacto Z do Warp Cannon" );
extern ConVar mod_super_combine;
extern ConVar mod_sc_shield;

#define WARP_CHARGE_TIME    1.55f
#define WARP_COOLDOWN_TIME  1.85f
#define WARP_GLOW_MAT       "sprites/glow01.vmt"
#define WARP_BULGE_MAT      "effects/strider_bulge_dudv.vmt"
""") + concussive_decl

if "ConVar mod_warp_cannon" not in txt:
    if '#include "tier0/memdbgon.h"' in txt:
        txt = txt.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"\n' + warp_defines, 1)
    elif '#include "weapon_ar2.h"' in txt:
        txt = txt.replace('#include "weapon_ar2.h"', '#include "weapon_ar2.h"\n' + warp_defines, 1)
    else:
        txt = warp_defines + "\n" + txt

for sig in [
    r'static\s+void\s+WarpCannonConcussiveBlast\s*\([^)]*\)\s*\{',
    r'static\s+Vector\s+GetWarpMuzzlePos\s*\([^)]*\)\s*\{',
    r'void\s+CWeaponAR2::UpdateWarpCannonEffects\s*\([^)]*\)\s*\{',
    r'void\s+CWeaponAR2::SecondaryAttack\s*\([^)]*\)\s*\{',
    r'void\s+CWeaponAR2::StartWarpChargeEffect\s*\([^)]*\)\s*\{',
    r'void\s+CWeaponAR2::StopWarpChargeEffect\s*\([^)]*\)\s*\{',
    r'bool\s+CWeaponAR2::Holster\s*\([^)]*\)\s*\{',
    r'void\s+CWeaponAR2::DelayedAttack\s*\([^)]*\)\s*\{',
    r'void\s+CWeaponAR2::FireWarpCannon\s*\([^)]*\)\s*\{',
]:
    while True:
        new_txt = remove_func(txt, sig)
        if new_txt == txt:
            break
        txt = new_txt

if "UpdateWarpCannonEffects();" not in txt:
    txt = re.sub(r'(void\s+CWeaponAR2::ItemPostFrame\s*\([^)]*\)\s*\{)', r'\1\n\tUpdateWarpCannonEffects();\n', txt, count=1)

txt = re.sub(r'(?<![a-zA-Z0-9_.:>-])PrecacheSound\s*\(', 'enginesound->PrecacheSound(', txt)
precache_add = textwrap.dedent(r"""
	PrecacheModel( "effects/blueblacklargebeam.vmt" );
	PrecacheModel( "effects/strider_muzzle.vmt" );
	PrecacheModel( "effects/strider_pinch_dudv.vmt" );
	PrecacheModel( "effects/strider_bulge_dudv.vmt" );
	PrecacheModel( "sprites/strider_blackball.vmt" );
	PrecacheModel( "sprites/steam1.vmt" );
	PrecacheModel( "sprites/physbeam.vmt" );
	PrecacheModel( "sprites/laserbeam.vmt" );
	PrecacheModel( "sprites/glow01.vmt" );
	PrecacheScriptSound( "NPC_Strider.Charge" );
	PrecacheScriptSound( "NPC_Strider.Fire" );
	enginesound->PrecacheSound( "npc/strider/charging.wav", true );
	enginesound->PrecacheSound( "npc/strider/fire.wav", true );
""")
if "sprites/strider_blackball.vmt" not in txt.split("CWeaponAR2::Precache", 1)[-1][:1800]:
    txt = re.sub(r'(void\s+CWeaponAR2::Precache\s*\([^)]*\)\s*\{)', r'\1' + precache_add, txt, count=1)

warp_toggle_code = textwrap.dedent(r"""
void CWeaponAR2::SecondaryAttack( void )
{
	if ( ( mod_super_combine.GetBool() && mod_sc_shield.GetBool() ) || m_bShotDelayed ) return;
	CBasePlayer *pPlayer = ToBasePlayer( GetOwner() );
	if ( !pPlayer ) return;
	if ( pPlayer->GetAmmoCount( m_iSecondaryAmmoType ) <= 0 ) { WeaponSound( EMPTY ); m_flNextSecondaryAttack = gpGlobals->curtime + 0.5f; return; }
	if ( !mod_warp_cannon.GetBool() )
	{
		m_bWarpShotActive = false; m_flWarpCooldownEnd = 0.0f; StopWarpChargeEffect();
		m_bShotDelayed = true; m_flNextPrimaryAttack = m_flNextSecondaryAttack = m_flDelayedFire = gpGlobals->curtime + 0.5f;
		SendWeaponAnim( ACT_VM_FIDGET ); WeaponSound( SPECIAL1 ); return;
	}
	m_bWarpShotActive = true; m_bShotDelayed = true; m_bWarpDarkStarted = m_bWarpBlueStarted = m_bWarpPhase2Started = false;
	m_flWarpCooldownEnd = 0.0f; m_flWarpChargeStart = gpGlobals->curtime; m_flNextChargeShake = gpGlobals->curtime + 0.35f;
	m_flDelayedFire = gpGlobals->curtime + WARP_CHARGE_TIME; m_flNextPrimaryAttack = m_flDelayedFire + 0.65f; m_flNextSecondaryAttack = m_flDelayedFire + 1.90f;
	SendWeaponAnim( ACT_VM_FIDGET ); EmitSound( "npc/strider/charging.wav" ); StartWarpChargeEffect( pPlayer );
}

void CWeaponAR2::StartWarpChargeEffect( CBasePlayer *pPlayer )
{
	StopWarpChargeEffect();
	mod_warp_fx_time.SetValue( gpGlobals->curtime );
	mod_warp_fx_state.SetValue( 1 );
}

void CWeaponAR2::StopWarpChargeEffect( void )
{
	EHANDLE *handles[] = { &m_hWarpChargeSprite, &m_hWarpPinchSprite, &m_hWarpBlackSprite, &m_hWarpBlackAuraSprite, &m_hWarpHaloSprite, &m_hWarpMidHaloSprite, &m_hWarpCoreSprite, &m_hWarpGuideBeam, &m_hWarpLight };
	for ( int i = 0; i < 9; i++ ) if ( handles[i]->Get() ) { UTIL_Remove( handles[i]->Get() ); *(handles[i]) = NULL; }
	mod_warp_fx_state.SetValue( 0 );
}

void CWeaponAR2::UpdateWarpCannonEffects( void )
{
	CBasePlayer *pPlayer = ToBasePlayer( GetOwner() );
	if ( !pPlayer || !pPlayer->IsAlive() )
	{
		if ( mod_warp_fx_state.GetInt() != 0 ) StopWarpChargeEffect();
		m_bShotDelayed = false; m_bWarpShotActive = false; m_flWarpCooldownEnd = 0.0f;
		return;
	}
	if ( mod_super_combine.GetBool() && mod_sc_shield.GetBool() && m_bShotDelayed )
	{
		m_bShotDelayed = false; if ( m_bWarpShotActive ) StopSound( "npc/strider/charging.wav" );
		m_bWarpShotActive = false; m_flWarpCooldownEnd = 0.0f; StopWarpChargeEffect(); return;
	}
	if ( m_bShotDelayed && m_bWarpShotActive )
	{
		float flElapsed = gpGlobals->curtime - m_flWarpChargeStart;
		if ( gpGlobals->curtime >= m_flNextChargeShake )
		{
			m_flNextChargeShake = gpGlobals->curtime + 0.08f;
			float flI = clamp( flElapsed / WARP_CHARGE_TIME, 0.1f, 1.0f ) * 0.35f;
			pPlayer->ViewPunch( QAngle( random->RandomFloat( -flI, flI ), random->RandomFloat( -flI, flI ), 0.0f ) );
		}
	}
	else if ( m_flWarpCooldownEnd > 0.0f )
	{
		if ( gpGlobals->curtime >= m_flWarpCooldownEnd )
		{
			m_flWarpCooldownEnd = 0.0f;
			StopWarpChargeEffect();
		}
	}
}

bool CWeaponAR2::Holster( CBaseCombatWeapon *pSwitchingTo )
{
	if ( m_bShotDelayed ) { m_bShotDelayed = false; if ( m_bWarpShotActive ) StopSound( "npc/strider/charging.wav" ); }
	m_bWarpShotActive = false; m_flWarpCooldownEnd = 0.0f; StopWarpChargeEffect();
	return BaseClass::Holster( pSwitchingTo );
}

void CWeaponAR2::DelayedAttack( void )
{
	m_bShotDelayed = false;
	CBasePlayer *pOwner = ToBasePlayer( GetOwner() );
	if ( !pOwner || ( mod_super_combine.GetBool() && mod_sc_shield.GetBool() ) ) { m_bWarpShotActive = false; StopWarpChargeEffect(); return; }
	pOwner->RemoveAmmo( 1, m_iSecondaryAmmoType );
	if ( m_bWarpShotActive ) { m_bWarpShotActive = false; FireWarpCannon( pOwner ); return; }
	WeaponSound( WPN_DOUBLE ); SendWeaponAnim( ACT_VM_SECONDARYATTACK ); pOwner->SetAnimation( PLAYER_ATTACK1 );
	CreateCombineBall( pOwner->Weapon_ShootPosition(), pOwner->GetAutoaimVector( AUTOAIM_SCALE_DEFAULT ) * 1000.0f, 10.0f, 150.0f, 4.0f, pOwner );
	pOwner->ViewPunch( QAngle( random->RandomFloat( -8.0f, -12.0f ), random->RandomFloat( 1.0f, 2.0f ), 0.0f ) );
	CSoundEnt::InsertSound( SOUND_COMBAT, GetAbsOrigin(), 600, 0.2f, GetOwner() );
	m_flNextSecondaryAttack = gpGlobals->curtime + 0.5f;
}

void CWeaponAR2::FireWarpCannon( CBasePlayer *pPlayer )
{
	Vector vecSrc = pPlayer->Weapon_ShootPosition(), vecAim = pPlayer->GetAutoaimVector( AUTOAIM_SCALE_DEFAULT );
	trace_t tr; UTIL_TraceLine( vecSrc, vecSrc + vecAim * MAX_TRACE_LENGTH, MASK_SHOT, pPlayer, COLLISION_GROUP_NONE, &tr );

	// Sincroniza o estado de disparo/cooldown e ponto de impacto para o cliente renderizar tudo 100% grudado no cano da AR2
	mod_warp_fx_hx.SetValue( tr.endpos.x );
	mod_warp_fx_hy.SetValue( tr.endpos.y );
	mod_warp_fx_hz.SetValue( tr.endpos.z );
	mod_warp_fx_time.SetValue( gpGlobals->curtime );
	mod_warp_fx_state.SetValue( 2 );
	m_flWarpCooldownEnd = gpGlobals->curtime + WARP_COOLDOWN_TIME;

	EmitSound( "npc/strider/fire.wav" ); SendWeaponAnim( ACT_VM_SECONDARYATTACK ); pPlayer->SetAnimation( PLAYER_ATTACK1 );
	pPlayer->ViewPunch( QAngle( -5.5f, random->RandomFloat( -1.5f, 1.5f ), 0.0f ) ); pPlayer->ApplyAbsVelocityImpulse( -vecAim * 250.0f );
	color32 wf = { 160, 200, 255, 32 }; UTIL_ScreenFade( pPlayer, wf, 0.16f, 0.0f, FFADE_IN );

#if HAS_NATIVE_CONCUSSIVE_BLAST
	CreateConcussiveBlast( tr.endpos, tr.plane.normal, pPlayer, 1.0f );
#endif
	CBaseEntity *pPE = CreateEntityByName( "env_physexplosion" );
	if ( pPE ) { pPE->SetAbsOrigin( tr.endpos + tr.plane.normal * 8.0f ); pPE->KeyValue( "magnitude", "480" ); pPE->KeyValue( "radius", "350" ); pPE->KeyValue( "spawnflags", "1" ); DispatchSpawn( pPE ); pPE->Activate(); pPE->AcceptInput( "Explode", pPlayer, this, variant_t(), 0 ); pPE->SetThink( &CBaseEntity::SUB_Remove ); pPE->SetNextThink( gpGlobals->curtime + 0.5f ); }

	UTIL_DecalTrace( &tr, "Scorch" );
	CEffectData data; data.m_vOrigin = tr.endpos; data.m_vNormal = tr.plane.normal;
	DispatchEffect( "cball_explode", data ); DispatchEffect( "AR2Explosion", data );
	CSprite *pBg = CSprite::SpriteCreate( WARP_BULGE_MAT, tr.endpos + tr.plane.normal * 14.0f, false );
	if ( pBg ) { pBg->SetTransparency( kRenderTransAlpha, 255, 255, 255, 255, kRenderFxNone ); pBg->SetScale( 0.6f ); pBg->Expand( 18.0f, 800.0f ); }
	CSprite *pIG = CSprite::SpriteCreate( WARP_GLOW_MAT, tr.endpos + tr.plane.normal * 10.0f, false );
	if ( pIG ) { pIG->SetTransparency( kRenderTransAdd, 45, 115, 255, 255, kRenderFxNoDissipation ); pIG->SetScale( 2.6f ); pIG->Expand( 14.0f, 750.0f ); }

	if ( tr.m_pEnt && tr.m_pEnt != pPlayer ) { CTakeDamageInfo dd( this, pPlayer, 550.0f, DMG_DISSOLVE | DMG_BLAST | DMG_ENERGYBEAM ); CalculateExplosiveDamageForce( &dd, vecAim, tr.endpos, 4.0f ); tr.m_pEnt->TakeDamage( dd ); }
	CTakeDamageInfo di( this, pPlayer, 320.0f, DMG_DISSOLVE | DMG_BLAST | DMG_ENERGYBEAM ); CalculateExplosiveDamageForce( &di, vecAim, tr.endpos, 4.5f );
	RadiusDamage( di, tr.endpos, 290.0f, CLASS_NONE, pPlayer );
	UTIL_ScreenShake( tr.endpos, 24.0f, 150.0f, 1.4f, 1300.0f, SHAKE_START );
}
""")
txt = txt.rstrip() + "\n\n" + warp_toggle_code + "\n"
with open(cpp_path, "w", encoding="utf-8") as f:
    f.write(txt)
print("1/8 weapon_ar2 V24 ok.")

# =====================================================================
# 2) INFINITE AMMO 1 & 2 + BLOQUEIO DE TIRO NO ESCUDO
# =====================================================================
bcc_path = "game/server/basecombatcharacter.cpp"
with open(bcc_path, "r", encoding="utf-8", errors="ignore") as f:
    bcc_txt = f.read()
if "ConVar mod_infinite_ammo" not in bcc_txt:
    ammo_cvars = textwrap.dedent(r"""
    ConVar mod_infinite_ammo( "mod_infinite_ammo", "0", FCVAR_REPLICATED, "Municao infinita sem recarregar" );
    ConVar mod_infinite_ammo2( "mod_infinite_ammo2", "0", FCVAR_REPLICATED, "Apenas reserva infinita" );
    """)
    bcc_txt = bcc_txt.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"\n' + ammo_cvars, 1) if '#include "tier0/memdbgon.h"' in bcc_txt else ammo_cvars + bcc_txt
bcc_txt = re.sub(r'(void\s+CBaseCombatCharacter::RemoveAmmo\s*\([^)]*\)\s*\{)', r'\1\n\tif ( IsPlayer() && ( mod_infinite_ammo.GetBool() || mod_infinite_ammo2.GetBool() ) ) return;\n', bcc_txt)
with open(bcc_path, "w", encoding="utf-8") as f:
    f.write(bcc_txt)

wep_h_path = "game/shared/basecombatweapon_shared.h"
with open(wep_h_path, "r", encoding="utf-8", errors="ignore") as f:
    wep_h = f.read()
if "ModRefillInfiniteAmmo" not in wep_h:
    wep_h = re.sub(r'(virtual\s+void\s+ItemPostFrame\s*\()', '#ifdef GAME_DLL\n\tvoid\t\t\tModRefillInfiniteAmmo( void );\n\tvoid\t\t\tModBlockWeaponFire( void );\n#endif\n\t\\1', wep_h, count=1)
    with open(wep_h_path, "w", encoding="utf-8") as f:
        f.write(wep_h)

has_studiohdr2_szname = False
for sp in glob.glob("**/studio.h", recursive=True):
    with open(sp, "r", encoding="utf-8", errors="ignore") as sf:
        stxt = sf.read()
        if "studiohdr2index" in stxt and re.search(r'struct\s+studiohdr2_t[\s\S]*?int\s+sznameindex\s*;', stxt):
            has_studiohdr2_szname = True
            break

wep_cpp_path = "game/shared/basecombatweapon_shared.cpp"
with open(wep_cpp_path, "r", encoding="utf-8", errors="ignore") as f:
    wep_cpp = f.read()

wep_req_incs = ('#include "filesystem.h"', '#include "utlbuffer.h"', '#include "studio.h"')
miss_wep_inc = [inc for inc in wep_req_incs if inc not in wep_cpp]
if miss_wep_inc:
    inc_w = "\n".join(miss_wep_inc) + "\n"
    wep_cpp = wep_cpp.replace('#include "tier0/memdbgon.h"', inc_w + '#include "tier0/memdbgon.h"', 1) if '#include "tier0/memdbgon.h"' in wep_cpp else inc_w + wep_cpp

if "SC_ResolveEliteViewModel" not in wep_cpp:
    hdr2_patch_line = (
        'if ( pHdr->studiohdr2index > 0 && pHdr->studiohdr2index + (int)sizeof(studiohdr2_t) <= buf.TellPut() ) '
        '{ studiohdr2_t *pHdr2 = (studiohdr2_t *)( (unsigned char *)pHdr + pHdr->studiohdr2index ); if ( pHdr2->sznameindex != 0 ) { pHdr2->sznameindex = 0; bNeedPatch = true; } }'
        if has_studiohdr2_szname else ''
    )
    elite_vm_code = textwrap.dedent(r"""
    #ifdef GAME_DLL
    extern ConVar mod_super_combine;
    ConVar mod_sc_elite_arms( "mod_sc_elite_arms", "1", FCVAR_REPLICATED, "Usa viewmodels 3D em models/weapons/sc_elite/ no Modo Super Combine" );
    #endif

    #define SC_ELITE_VM_CACHE_SIZE 32
    struct SCEliteVMCacheEntry_t
    {
    	char szOrig[128];
    	char szElite[128];
    	bool bExists;
    	bool bPrecached;
    };
    static SCEliteVMCacheEntry_t g_SCEliteVMCache[SC_ELITE_VM_CACHE_SIZE];
    static int g_iSCEliteVMCacheCount = 0;

    static bool SC_IsEliteArmsEnabled( void )
    {
    #ifdef GAME_DLL
    	return mod_super_combine.GetBool() && mod_sc_elite_arms.GetBool();
    #else
    	static ConVar *s_pSC = NULL, *s_pEA = NULL;
    	if ( !s_pSC && cvar ) s_pSC = cvar->FindVar( "mod_super_combine" );
    	if ( !s_pEA && cvar ) s_pEA = cvar->FindVar( "mod_sc_elite_arms" );
    	return s_pSC && s_pSC->GetBool() && ( !s_pEA || s_pEA->GetBool() );
    #endif
    }

    static const char *SC_ExtractFileName( const char *szPath )
    {
    	if ( !szPath ) return "";
    	const char *pSlash = strrchr( szPath, '/' );
    	const char *pBack  = strrchr( szPath, '\\' );
    	const char *pBest  = ( pSlash > pBack ) ? pSlash : pBack;
    	return pBest ? ( pBest + 1 ) : szPath;
    }

    static bool SC_BuildEliteVMPath( const char *szOrigVM, char *szOutPath, int nOutSize, char *szOutFile, int nFileSize )
    {
    	if ( !szOrigVM || !szOrigVM[0] ) return false;
    	if ( Q_stristr( szOrigVM, "sc_elite" ) != NULL ) return false;
    	const char *szFile = SC_ExtractFileName( szOrigVM );
    	if ( !szFile || !szFile[0] || !Q_stristr( szFile, ".mdl" ) ) return false;
    	Q_strncpy( szOutFile, szFile, nFileSize );
    	Q_snprintf( szOutPath, nOutSize, "models/weapons/sc_elite/%s", szFile );
    	return true;
    }

    static bool SC_EliteVMFilesExist( const char *szEliteMdlPath )
    {
    	if ( !filesystem || !szEliteMdlPath || !szEliteMdlPath[0] ) return false;
    	if ( !filesystem->FileExists( szEliteMdlPath, "GAME" ) ) return false;
    	char szVvd[160];
    	Q_strncpy( szVvd, szEliteMdlPath, sizeof( szVvd ) );
    	char *pExt = Q_stristr( szVvd, ".mdl" );
    	if ( pExt )
    	{
    		Q_strncpy( pExt, ".vvd", sizeof( szVvd ) - (int)( pExt - szVvd ) );
    		if ( !filesystem->FileExists( szVvd, "GAME" ) ) return false;
    	}
    	return true;
    }

    #ifdef GAME_DLL
    static void SC_PatchEliteMDLHeaderIfNeeded( const char *szEliteMdlPath, const char *szFileName )
    {
    	if ( !filesystem || !szEliteMdlPath || !szFileName ) return;
    	CUtlBuffer buf( 0, 0, 0 );
    	if ( !filesystem->ReadFile( szEliteMdlPath, "GAME", buf ) ) return;
    	if ( buf.TellPut() < (int)sizeof( studiohdr_t ) ) return;

    	studiohdr_t *pHdr = (studiohdr_t *)buf.Base();
    	if ( !pHdr || pHdr->id != 0x54534449 ) return;

    	char szExpected[64];
    	Q_snprintf( szExpected, sizeof( szExpected ), "weapons/sc_elite/%s", szFileName );

    	bool bNeedPatch = ( Q_stricmp( pHdr->name, szExpected ) != 0 );
    	__HDR2_PATCH_LINE__

    	if ( bNeedPatch )
    	{
    		memset( pHdr->name, 0, sizeof( pHdr->name ) );
    		Q_strncpy( pHdr->name, szExpected, sizeof( pHdr->name ) );
    		filesystem->CreateDirHierarchy( "models/weapons/sc_elite", "MOD" );
    		filesystem->WriteFile( szEliteMdlPath, "MOD", buf );
    	}
    }
    #endif

    void SC_ClearEliteVMCache( void )
    {
    	g_iSCEliteVMCacheCount = 0;
    }

    const char *SC_ResolveEliteViewModel( const char *szOrigVM )
    {
    	if ( !szOrigVM || !szOrigVM[0] || !SC_IsEliteArmsEnabled() )
    		return szOrigVM;
    	if ( Q_stristr( szOrigVM, "sc_elite" ) != NULL )
    		return szOrigVM;

    	for ( int i = 0; i < g_iSCEliteVMCacheCount; i++ )
    	{
    		if ( !Q_stricmp( g_SCEliteVMCache[i].szOrig, szOrigVM ) )
    		{
    			if ( !g_SCEliteVMCache[i].bExists ) return szOrigVM;
    #ifdef GAME_DLL
    			if ( !g_SCEliteVMCache[i].bPrecached )
    			{
    				bool bOld = CBaseEntity::IsPrecacheAllowed();
    				CBaseEntity::SetAllowPrecache( true );
    				CBaseEntity::PrecacheModel( g_SCEliteVMCache[i].szElite );
    				CBaseEntity::SetAllowPrecache( bOld );
    				g_SCEliteVMCache[i].bPrecached = true;
    			}
    #endif
    			return g_SCEliteVMCache[i].szElite;
    		}
    	}

    	char szElite[128], szFile[64];
    	if ( !SC_BuildEliteVMPath( szOrigVM, szElite, sizeof( szElite ), szFile, sizeof( szFile ) ) )
    		return szOrigVM;

    	bool bExists = SC_EliteVMFilesExist( szElite );
    	bool bPrecached = false;
    #ifdef GAME_DLL
    	if ( bExists )
    	{
    		SC_PatchEliteMDLHeaderIfNeeded( szElite, szFile );
    		bool bOld = CBaseEntity::IsPrecacheAllowed();
    		CBaseEntity::SetAllowPrecache( true );
    		CBaseEntity::PrecacheModel( szElite );
    		CBaseEntity::SetAllowPrecache( bOld );
    		bPrecached = true;
    	}
    #endif
    	if ( g_iSCEliteVMCacheCount < SC_ELITE_VM_CACHE_SIZE )
    	{
    		SCEliteVMCacheEntry_t &e = g_SCEliteVMCache[g_iSCEliteVMCacheCount++];
    		Q_strncpy( e.szOrig, szOrigVM, sizeof( e.szOrig ) );
    		Q_strncpy( e.szElite, szElite, sizeof( e.szElite ) );
    		e.bExists = bExists;
    		e.bPrecached = bPrecached;
    		return bExists ? e.szElite : szOrigVM;
    	}
    	return szOrigVM;
    }

    #ifdef GAME_DLL
    void SC_PrecacheAllEliteViewModels( void )
    {
    	SC_ClearEliteVMCache();
    	if ( !filesystem ) return;
    	static const char *s_szKnownVMs[] = {
    		"models/weapons/v_irifle.mdl",
    		"models/weapons/v_smg1.mdl",
    		"models/weapons/v_pistol.mdl",
    		"models/weapons/v_357.mdl",
    		"models/weapons/v_shotgun.mdl",
    		"models/weapons/v_crossbow.mdl",
    		"models/weapons/v_rpg.mdl",
    		"models/weapons/v_grenade.mdl",
    		"models/weapons/v_crowbar.mdl",
    		"models/weapons/v_stunbaton.mdl",
    		"models/weapons/v_physcannon.mdl",
    		"models/weapons/v_superphyscannon.mdl",
    		"models/weapons/v_bugbait.mdl",
    		"models/weapons/v_alyxgun.mdl",
    		"models/weapons/v_annabelle.mdl",
    		"models/weapons/v_hands.mdl"
    	};
    	const int nKnown = (int)( sizeof( s_szKnownVMs ) / sizeof( s_szKnownVMs[0] ) );
    	bool bOldPrec = CBaseEntity::IsPrecacheAllowed();
    	CBaseEntity::SetAllowPrecache( true );
    	for ( int i = 0; i < nKnown; i++ )
    	{
    		char szElite[128], szFile[64];
    		if ( !SC_BuildEliteVMPath( s_szKnownVMs[i], szElite, sizeof( szElite ), szFile, sizeof( szFile ) ) )
    			continue;
    		if ( !SC_EliteVMFilesExist( szElite ) )
    			continue;
    		SC_PatchEliteMDLHeaderIfNeeded( szElite, szFile );
    		CBaseEntity::PrecacheModel( szElite );
    		if ( g_iSCEliteVMCacheCount < SC_ELITE_VM_CACHE_SIZE )
    		{
    			SCEliteVMCacheEntry_t &e = g_SCEliteVMCache[g_iSCEliteVMCacheCount++];
    			Q_strncpy( e.szOrig, s_szKnownVMs[i], sizeof( e.szOrig ) );
    			Q_strncpy( e.szElite, szElite, sizeof( e.szElite ) );
    			e.bExists = true;
    			e.bPrecached = true;
    		}
    	}
    	CBaseEntity::SetAllowPrecache( bOldPrec );
    }
    #endif
    """).replace("__HDR2_PATCH_LINE__", hdr2_patch_line)

    if '#include "tier0/memdbgon.h"' in wep_cpp:
        wep_cpp = wep_cpp.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"\n' + elite_vm_code, 1)
    else:
        wep_cpp = elite_vm_code + "\n" + wep_cpp

    m_gvm = re.search(r'(const\s+char\s*\*\s*CBaseCombatWeapon::GetViewModel\s*\([^)]*\)\s*(?:const\s*)?\{)', wep_cpp)
    if m_gvm:
        b_s = wep_cpp.find("{", m_gvm.end() - 1)
        depth, idx = 0, b_s
        while idx < len(wep_cpp):
            if wep_cpp[idx] == "{": depth += 1
            elif wep_cpp[idx] == "}":
                depth -= 1
                if depth == 0:
                    body = wep_cpp[b_s + 1:idx]
                    new_body = re.sub(
                        r'return\s+([^;]+);',
                        r'{ const char *_scVm = (\1); CBaseCombatCharacter *_scOwn = m_hOwner.Get(); return ( _scOwn && _scOwn->IsPlayer() ) ? SC_ResolveEliteViewModel( _scVm ) : _scVm; }',
                        body
                    )
                    wep_cpp = wep_cpp[:b_s + 1] + new_body + wep_cpp[idx:]
                    break
            idx += 1

if "CBaseCombatWeapon::ModRefillInfiniteAmmo" not in wep_cpp:
    wep_cpp += textwrap.dedent(r"""

    #ifdef GAME_DLL
    extern ConVar mod_infinite_ammo;
    extern ConVar mod_infinite_ammo2;
    void CBaseCombatWeapon::ModRefillInfiniteAmmo( void )
    {
    	bool bFull = mod_infinite_ammo.GetBool(), bRes = mod_infinite_ammo2.GetBool();
    	if ( !bFull && !bRes ) return;
    	CBaseCombatCharacter *pOwner = GetOwner();
    	if ( !pOwner || !pOwner->IsPlayer() ) return;
    	if ( bFull )
    	{
    		if ( UsesClipsForAmmo1() && !FClassnameIs( this, "weapon_crossbow" ) ) { int m1 = GetMaxClip1(); if ( m1 > 0 && m_iClip1 < m1 ) m_iClip1 = m1; }
    		if ( UsesClipsForAmmo2() ) { int m2 = GetMaxClip2(); if ( m2 > 0 && m_iClip2 < m2 ) m_iClip2 = m2; }
    	}
    	if ( m_iPrimaryAmmoType >= 0 )
    	{
    		int iMin = ( bRes && !bFull && UsesClipsForAmmo1() && GetMaxClip1() > 0 ) ? GetMaxClip1() : 1;
    		int iCur = pOwner->GetAmmoCount( m_iPrimaryAmmoType );
    		if ( iCur < iMin ) pOwner->GiveAmmo( iMin - iCur, m_iPrimaryAmmoType, true );
    	}
    	if ( m_iSecondaryAmmoType >= 0 && pOwner->GetAmmoCount( m_iSecondaryAmmoType ) <= 0 )
    		pOwner->GiveAmmo( 1, m_iSecondaryAmmoType, true );
    }
    void CBaseCombatWeapon::ModBlockWeaponFire( void )
    {
    	float flLock = gpGlobals->curtime + 0.20f;
    	if ( m_flNextPrimaryAttack < flLock ) m_flNextPrimaryAttack = flLock;
    	if ( m_flNextSecondaryAttack < flLock ) m_flNextSecondaryAttack = flLock;
    }
    #endif
    """)
with open(wep_cpp_path, "w", encoding="utf-8") as f:
    f.write(wep_cpp)
print("2/8 Infinite Ammo + Bracos 3D Elite ok.")

# =====================================================================
# 3) BATERIAS (30 / MAX 200), NVG E PRECACHE DE SONS/EFEITOS
# =====================================================================
hl2p_path = "game/server/hl2/hl2_player.cpp"
with open(hl2p_path, "r", encoding="utf-8", errors="ignore") as f:
    hl2p_txt = f.read()
if '#include "engine/IEngineSound.h"' not in hl2p_txt:
    hl2p_txt = hl2p_txt.replace('#include "tier0/memdbgon.h"', '#include "engine/IEngineSound.h"\n#include "tier0/memdbgon.h"', 1) if '#include "tier0/memdbgon.h"' in hl2p_txt else '#include "engine/IEngineSound.h"\n' + hl2p_txt
if "extern ConVar mod_super_combine;" not in hl2p_txt:
    ext_blk = "\nextern ConVar mod_super_combine;\nextern ConVar mod_sc_campaign_mode;\nextern ConVar mod_sc_nvg;\nextern void SC_PrecacheAllEliteViewModels( void );\nextern const char *SC_ResolveEliteViewModel( const char *szOrigVM );\n"
    hl2p_txt = hl2p_txt.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"' + ext_blk, 1) if '#include "tier0/memdbgon.h"' in hl2p_txt else ext_blk + hl2p_txt

if "iMaxSuperArmor = 200" not in hl2p_txt:
    def apply_bat_repl(m):
        param = m.group(2)
        return m.group(1) + "\n" + textwrap.dedent(f"""
        	if ( mod_super_combine.GetBool() )
        	{{
        		const int iMaxSuperArmor = 200;
        		if ( ( ArmorValue() < iMaxSuperArmor ) && IsSuitEquipped() )
        		{{
        			int iAdd = (int)( 30.0f * {param} );
        			if ( iAdd < 30 ) iAdd = 30;
        			int iNew = ArmorValue() + iAdd;
        			if ( iNew > iMaxSuperArmor ) iNew = iMaxSuperArmor;
        			SetArmorValue( iNew );
        			CPASAttenuationFilter filter( this, "ItemBattery.Touch" );
        			EmitSound( filter, entindex(), "ItemBattery.Touch" );
        			CSingleUserRecipientFilter user( this );
        			user.MakeReliable();
        			UserMessageBegin( user, "ItemPickup" );
        				WRITE_STRING( "item_battery" );
        			MessageEnd();
        			return true;
        		}}
        		return false;
        	}}
        """)
    hl2p_txt, _ = re.subn(r'(bool\s+CHL2_Player::ApplyBattery\s*\(\s*float\s+(\w+)[^)]*\)\s*\{)', apply_bat_repl, hl2p_txt, count=1)

if "mod_sc_nvg.SetValue(" not in hl2p_txt:
    nvg_hook = textwrap.dedent(r"""
    	if ( mod_super_combine.GetBool() )
    	{
    		if ( FlashlightIsOn() ) FlashlightTurnOff();
    		bool bEn = !mod_sc_nvg.GetBool();
    		mod_sc_nvg.SetValue( bEn ? 1 : 0 );
    		EmitSound( bEn ? "HL2Player.FlashLightOn" : "HL2Player.FlashLightOff" );
    		return;
    	}
    """)
    hl2p_txt, _ = re.subn(r'(void\s+CHL2_Player::FlashlightTurnOn\s*\([^)]*\)\s*\{)', r'\1\n' + nvg_hook, hl2p_txt, count=1)

if "ambient/energy/powerdown2.wav" not in hl2p_txt:
    hl2p_txt = re.sub(
        r'(void\s+CHL2_Player::Precache\s*\([^)]*\)\s*\{)',
        r'\1\n\tPrecacheModel( "models/combine_super_soldier.mdl" );\n\tPrecacheModel( "effects/combineshield/comshieldwall2.vmt" );\n\tPrecacheModel( "effects/blueblacklargebeam.vmt" );\n\tPrecacheModel( "effects/strider_muzzle.vmt" );\n\tPrecacheModel( "effects/strider_pinch_dudv.vmt" );\n\tPrecacheModel( "effects/strider_bulge_dudv.vmt" );\n\tPrecacheModel( "sprites/strider_blackball.vmt" );\n\tPrecacheModel( "sprites/steam1.vmt" );\n\tPrecacheModel( "sprites/physbeam.vmt" );\n\tPrecacheModel( "sprites/laserbeam.vmt" );\n\tPrecacheModel( "sprites/glow01.vmt" );\n\tenginesound->PrecacheSound( "ambient/energy/powerdown2.wav", true );\n\tenginesound->PrecacheSound( "ambient/energy/zap7.wav", true );\n\tenginesound->PrecacheSound( "items/suitchargeok1.wav", true );\n\tenginesound->PrecacheSound( "npc/strider/charging.wav", true );\n\tenginesound->PrecacheSound( "npc/strider/fire.wav", true );\n\tSC_PrecacheAllEliteViewModels();\n',
        hl2p_txt, count=1
    )
m_adm = re.search(r'(void\s+CHL2_Player::StartAdmireGlovesAnimation\s*\([^)]*\)\s*\{)', hl2p_txt)
if m_adm and 'SC_ResolveEliteViewModel( "models/weapons/v_hands.mdl" )' not in hl2p_txt:
    b_s = hl2p_txt.find("{", m_adm.end() - 1)
    depth, idx = 0, b_s
    while idx < len(hl2p_txt):
        if hl2p_txt[idx] == "{": depth += 1
        elif hl2p_txt[idx] == "}":
            depth -= 1
            if depth == 0:
                adm_body = hl2p_txt[b_s + 1:idx]
                adm_prefix = (
                    '\n\tif ( mod_sc_campaign_mode.GetInt() == 2 && !mod_super_combine.GetBool() )\n'
                    '\t{\n'
                    '\t\tmod_super_combine.SetValue( 1 );\n'
                    '\t\tif ( FlashlightIsOn() ) FlashlightTurnOff();\n'
                    '\t}\n'
                )
                adm_body = re.sub(
                    r'"models/weapons/[Vv]_hands\.mdl"',
                    'SC_ResolveEliteViewModel( "models/weapons/v_hands.mdl" )',
                    adm_body
                )
                hl2p_txt = hl2p_txt[:b_s + 1] + adm_prefix + adm_body + hl2p_txt[idx:]
                print("3.5/8 StartAdmireGlovesAnimation -> Elite v_hands.mdl ok.")
                break
        idx += 1

with open(hl2p_path, "w", encoding="utf-8") as f:
    f.write(hl2p_txt)
print("3/8 hl2_player ok.")

# =====================================================================
# 4) SUIT CHARGERS (CURA HP + TRAJE ATE 200 IGUAL CIDADELA)
# =====================================================================
charger_files = []
for pat in ("game/server/**/*suitcharger*.cpp", "game/server/**/*recharge*.cpp"):
    charger_files.extend(glob.glob(pat, recursive=True))
for ch_path in sorted(set(charger_files)):
    with open(ch_path, "r", encoding="utf-8", errors="ignore") as f:
        ch_txt = f.read()
    changed = False
    if "SF_CITADEL_RECHARGER" in ch_txt:
        if "extern ConVar mod_super_combine;" not in ch_txt:
            ch_txt = ch_txt.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"\nextern ConVar mod_super_combine;\n', 1) if '#include "tier0/memdbgon.h"' in ch_txt else 'extern ConVar mod_super_combine;\n' + ch_txt
        ch_txt = re.sub(r'HasSpawnFlags\s*\(\s*SF_CITADEL_RECHARGER\s*\)', '( HasSpawnFlags( SF_CITADEL_RECHARGER ) || mod_super_combine.GetBool() )', ch_txt)
        if "m_iJuice" in ch_txt:
            ch_txt = re.sub(r'(void\s+\w+::Use\s*\([^)]*\)\s*\{)', r'\1\n\tif ( mod_super_combine.GetBool() && m_iJuice > 0 && m_iJuice < 250 ) m_iJuice = 500;\n', ch_txt, count=1)
        changed = True
    elif "MAX_NORMAL_BATTERY" in ch_txt and "m_iJuice" in ch_txt:
        if "extern ConVar mod_super_combine;" not in ch_txt:
            ch_txt = ch_txt.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"\nextern ConVar mod_super_combine;\n', 1) if '#include "tier0/memdbgon.h"' in ch_txt else 'extern ConVar mod_super_combine;\n' + ch_txt
        ch_txt = re.sub(r'\bMAX_NORMAL_BATTERY\b', '( mod_super_combine.GetBool() ? 200 : 100 )', ch_txt)
        changed = True
    if changed:
        with open(ch_path, "w", encoding="utf-8") as f:
            f.write(ch_txt)
        print("4/8 Suit Charger ok:", ch_path)

# =====================================================================
# 4.5) HOOK SEGURO PARA APC/TORRETAS EM npc_strider.cpp E npc_combinegunship.cpp (V21)
# =====================================================================
strider_cpp = "game/server/hl2/npc_strider.cpp"
if os.path.exists(strider_cpp):
    with open(strider_cpp, "r", encoding="utf-8", errors="ignore") as f:
        st_txt = f.read()
    if "sc_summon_strider" not in st_txt:
        def _st_valid_repl(m):
            p = m.group(2)
            return (
                m.group(1) + "\n"
                f'\tif ( FStrEq( STRING( GetEntityName() ), "sc_summon_strider" ) && {p} && {p} != this && !{p}->IsPlayer() && {p}->IsAlive() && {p}->m_takedamage != DAMAGE_NO && IRelationType( {p} ) == D_HT )\n'
                '\t{\n'
                f'\t\tif ( FClassnameIs( {p}, "prop_vehicle_apc" ) || Q_strnicmp( {p}->GetClassname(), "func_tank", 9 ) == 0 ) return true;\n'
                '\t}\n'
            )
        st_new, n_st = re.subn(
            r'(bool\s+CNPC_Strider::IsValidEnemy\s*\(\s*CBaseEntity\s*\*\s*(\w+)\s*\)\s*\{)',
            _st_valid_repl, st_txt, count=1
        )
        if n_st > 0:
            with open(strider_cpp, "w", encoding="utf-8") as f:
                f.write(st_new)
            print("4.5/8 npc_strider.cpp IsValidEnemy (APC/Tank only) hook ok.")

gunship_cpp = "game/server/hl2/npc_combinegunship.cpp"
if os.path.exists(gunship_cpp):
    with open(gunship_cpp, "r", encoding="utf-8", errors="ignore") as f:
        gs_txt = f.read()
    if "sc_summon_gunship" not in gs_txt:
        def _gs_valid_repl(m):
            p = m.group(2)
            return (
                m.group(1) + "\n"
                f'\tif ( FStrEq( STRING( GetEntityName() ), "sc_summon_gunship" ) && {p} && {p} != this && !{p}->IsPlayer() && {p}->IsAlive() && {p}->m_takedamage != DAMAGE_NO && IRelationType( {p} ) == D_HT )\n'
                '\t{\n'
                f'\t\tif ( FClassnameIs( {p}, "prop_vehicle_apc" ) || Q_strnicmp( {p}->GetClassname(), "func_tank", 9 ) == 0 ) return true;\n'
                '\t}\n'
            )
        gs_new, n_gs = re.subn(
            r'(bool\s+CNPC_CombineGunship::IsValidEnemy\s*\(\s*CBaseEntity\s*\*\s*(\w+)\s*\)\s*\{)',
            _gs_valid_repl, gs_txt, count=1
        )
        if n_gs > 0:
            with open(gunship_cpp, "w", encoding="utf-8") as f:
                f.write(gs_new)
            print("4.5/8 npc_combinegunship.cpp IsValidEnemy (APC/Tank only) hook ok.")

# =====================================================================
# 5) SERVIDOR: IA REBELDE (SEGUIR + SAIR DA FRENTE) + RECALL + ESCUDO V9
# =====================================================================
has_blocks_los = os.path.exists("game/server/baseentity.h") and ("SetBlocksLOS(" in open("game/server/baseentity.h", "r", encoding="utf-8", errors="ignore").read())

be_path = "game/server/baseentity.cpp"
with open(be_path, "r", encoding="utf-8", errors="ignore") as f:
    be_txt = f.read()
if "SC_ShouldBlockSummonDamage" not in be_txt:
    ext_ff = '\nextern bool SC_ShouldBlockSummonDamage( CBaseEntity *pVictim, const CTakeDamageInfo &info );\n'
    be_txt = be_txt.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"' + ext_ff, 1) if '#include "tier0/memdbgon.h"' in be_txt else ext_ff + be_txt
    be_txt, _ = re.subn(r'(void\s+CBaseEntity::TakeDamage\s*\(\s*const\s+CTakeDamageInfo\s*&\s*(\w+)\s*\)\s*\{)', r'\1\n\tif ( SC_ShouldBlockSummonDamage( this, \2 ) ) return;\n', be_txt, count=1)
    be_txt, _ = re.subn(r'(void\s+CBaseEntity::DispatchTraceAttack\s*\(\s*const\s+CTakeDamageInfo\s*&\s*(\w+)[^)]*\)\s*\{)', r'\1\n\tif ( SC_ShouldBlockSummonDamage( this, \2 ) ) return;\n', be_txt, count=1)
    with open(be_path, "w", encoding="utf-8") as f:
        f.write(be_txt)

pl_path = "game/server/player.cpp"
with open(pl_path, "r", encoding="utf-8", errors="ignore") as f:
    pl_txt = f.read()

dissolve_inc = None
for dp in glob.glob("game/server/**/[Ee]ntity[Dd]issolve.h", recursive=True):
    dissolve_inc = os.path.basename(dp)
    break

pl_needed_inc = ['#include "ai_basenpc.h"', '#include "te_effect_dispatch.h"', '#include "beam_shared.h"', '#include "vphysics_interface.h"', '#include "engine/IEngineSound.h"', '#include "igamesystem.h"', '#include "globalstate.h"', '#include "baseviewmodel_shared.h"', '#include "filesystem.h"', '#include "shake.h"', '#include "takedamageinfo.h"', f'#include "{sprite_inc}"']
if dissolve_inc:
    pl_needed_inc.append(f'#include "{dissolve_inc}"')
missing_pl_inc = [inc for inc in pl_needed_inc if inc not in pl_txt]
if missing_pl_inc:
    inc_blk = "\n".join(missing_pl_inc) + "\n"
    pl_txt = pl_txt.replace('#include "tier0/memdbgon.h"', inc_blk + '#include "tier0/memdbgon.h"', 1) if '#include "tier0/memdbgon.h"' in pl_txt else inc_blk + pl_txt

if "ConVar mod_super_combine" not in pl_txt:
    pl_cvars = textwrap.dedent(r"""
    ConVar mod_infinite_armor( "mod_infinite_armor", "0", FCVAR_REPLICATED, "Impede o Suit de diminuir ao tomar dano" );
    ConVar mod_super_combine( "mod_super_combine", "0", FCVAR_REPLICATED, "Ativa o Modo Super Combine" );
    ConVar mod_sc_campaign_mode( "mod_sc_campaign_mode", "-1", FCVAR_REPLICATED, "Modo salvo da campanha (-1=aguardando, 0=escolher, 1=Gordon Normal, 2=Super Combine)" );
    ConVar mod_sc_shield( "mod_sc_shield", "0", FCVAR_REPLICATED, "Ativa o Escudo frontal Combine" );
    ConVar mod_sc_nvg( "mod_sc_nvg", "0", FCVAR_REPLICATED, "Ativa a Visao Noturna Combine" );
    ConVar mod_sc_shield_hit( "mod_sc_shield_hit", "0", FCVAR_REPLICATED, "Timestamp do ultimo impacto bloqueado pelo Escudo" );
    ConVar mod_sc_shield_energy( "mod_sc_shield_energy", "100", FCVAR_REPLICATED, "Energia atual do Escudo Combine (0 a 100)" );
    ConVar mod_sc_shield_depleted( "mod_sc_shield_depleted", "0", FCVAR_REPLICATED, "1 quando o escudo zerou e exige carga completa" );
    ConVar mod_sc_summon_count( "mod_sc_summon_count", "0", FCVAR_REPLICATED, "Quantidade atual de grupos invocados (0 a 2)" );
    extern ConVar mod_infinite_ammo;
    extern ConVar mod_infinite_ammo2;
    extern const char *SC_ResolveEliteViewModel( const char *szOrigVM );
    extern void SC_ClearEliteVMCache( void );
    extern void SC_PrecacheAllEliteViewModels( void );

    static void SC_RecordPlayerAttacker( CBaseEntity *pAttacker );
    static void SC_RemovePhysicalShield( void );
    static void SC_DrainShieldEnergy( CBasePlayer *pPlayer, float flDrain );
    static void SC_PostThinkUpdate( CBasePlayer *pPlayer );
    static void SC_SyncPlayerEliteViewModel( CBasePlayer *pPlayer );
    static void SC_DissolveAllSummons( CBasePlayer *pPlayer, bool bPlaySound );
    """)
    pl_txt = pl_txt.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"\n' + pl_cvars, 1) if '#include "tier0/memdbgon.h"' in pl_txt else pl_cvars + pl_txt

if "CModInfiniteArmorGuard" not in pl_txt:
    guard_def = textwrap.dedent(r"""
    struct CModInfiniteArmorGuard
    {
    	CBasePlayer *m_pPlayer; int m_iSavedArmor;
    	CModInfiniteArmorGuard( CBasePlayer *p ) : m_pPlayer( p ), m_iSavedArmor( p ? p->ArmorValue() : 0 ) {}
    	~CModInfiniteArmorGuard() { if ( m_pPlayer && mod_infinite_armor.GetBool() && m_pPlayer->ArmorValue() < m_iSavedArmor ) m_pPlayer->SetArmorValue( m_iSavedArmor ); }
    };
    """)
    shield_block_code = textwrap.dedent(r"""
    	if ( inputInfo.GetAttacker() && inputInfo.GetAttacker() != this )
    		SC_RecordPlayerAttacker( inputInfo.GetAttacker() );

    	if ( mod_super_combine.GetBool() && mod_sc_shield.GetBool() )
    	{
    		int iDmgType = inputInfo.GetDamageType();
    		const int iNonBlockable = DMG_FALL | DMG_DROWN | DMG_RADIATION | DMG_POISON | DMG_NERVEGAS | DMG_DROWNRECOVER;
    		if ( !( iDmgType & iNonBlockable ) )
    		{
    			Vector vecFwd; EyeVectors( &vecFwd );
    			Vector vecThreat = inputInfo.GetDamagePosition();
    			if ( vecThreat == vec3_origin && inputInfo.GetInflictor() ) vecThreat = inputInfo.GetInflictor()->WorldSpaceCenter();
    			if ( vecThreat == vec3_origin && inputInfo.GetAttacker() ) vecThreat = inputInfo.GetAttacker()->WorldSpaceCenter();
    			Vector vecToThreat = vecThreat - EyePosition();
    			if ( vecToThreat.NormalizeInPlace() > 0.01f && DotProduct( vecFwd, vecToThreat ) > 0.16f )
    			{
    				CEffectData shieldFx;
    				shieldFx.m_vOrigin = EyePosition() + ( vecFwd * 34.0f );
    				shieldFx.m_vNormal = -vecFwd;
    				DispatchEffect( "StunstickImpact", shieldFx );
    				EmitSound( "weapons/physcannon/energy_bounce1.wav" );
    				ViewPunch( QAngle( random->RandomFloat( -0.6f, 0.6f ), random->RandomFloat( -0.6f, 0.6f ), 0.0f ) );
    				mod_sc_shield_hit.SetValue( gpGlobals->curtime );
    				SC_DrainShieldEnergy( this, clamp( inputInfo.GetDamage() * 0.70f, 5.0f, 35.0f ) );
    				return 0;
    			}
    		}
    	}
    """)
    pl_txt = re.sub(
        r'(int\s+CBasePlayer::OnTakeDamage\s*\(\s*const\s+CTakeDamageInfo\s*&\s*(\w+)\s*\)\s*\{)',
        lambda m: guard_def + m.group(1) + "\n\tCModInfiniteArmorGuard _modArmorGuard( this );\n" + shield_block_code.replace("inputInfo", m.group(2)),
        pl_txt, count=1
    )

if "mod_infinite_armor.GetBool() ) return;" not in pl_txt:
    pl_txt = re.sub(r'(void\s+CBasePlayer::IncrementArmorValue\s*\(\s*int\s+(\w+)[^)]*\)\s*\{)', r'\1\n\tif ( \2 < 0 && mod_infinite_armor.GetBool() ) return;\n', pl_txt, count=1)

if "SC_PostThinkUpdate( this );" not in pl_txt:
    pl_txt = re.sub(
        r'(void\s+CBasePlayer::PostThink\s*\([^)]*\)\s*\{)',
        r'\1\n\tif ( mod_infinite_ammo.GetBool() || mod_infinite_ammo2.GetBool() )\n\t{\n\t\tCBaseCombatWeapon *pModWep = GetActiveWeapon();\n\t\tif ( pModWep ) pModWep->ModRefillInfiniteAmmo();\n\t}\n\tSC_PostThinkUpdate( this );\n',
        pl_txt, count=1
    )

dissolve_call = 'CEntityDissolve::Create( pEnt, "", gpGlobals->curtime, ENTITY_DISSOLVE_NORMAL );' if dissolve_inc else ''
blocks_los_call = 'SetBlocksLOS( false );' if has_blocks_los else ''
has_set_playback = os.path.exists("game/server/baseanimating.h") and ("SetPlaybackRate(" in open("game/server/baseanimating.h", "r", encoding="utf-8", errors="ignore").read())
suit_playback_call = 'pAnim->SetPlaybackRate( 0.0f );' if has_set_playback else 'pAnim->m_flPlaybackRate = 0.0f;'

# Apenas entidades individuais recebem D_HT/D_LI em SC_SyncSummonRelations para nunca fazer Strider/Gunship odiarem a propria classe
sc_class_rel_lines = ""
sc_concussive_decl = (
    "#define SC_HAS_NATIVE_CONCUSSIVE_BLAST 1\n"
    "extern void CreateConcussiveBlast( const Vector &origin, const Vector &surfaceNormal, CBaseEntity *pOwner, float magnitude );"
    if has_native_concussive
    else "#define SC_HAS_NATIVE_CONCUSSIVE_BLAST 0"
)

sc_server_impl = textwrap.dedent(r"""
// =========================================================================
// SUPER COMBINE V21 SERVER: FIX COMBATE STRIDER/GUNSHIP + APC + BELLY CANNON + OLHO CIANO
// =========================================================================
__SC_CONCUSSIVE_DECL__

#define SC_MAX_SUMMON_ENTS   32
#define SC_MAX_ATTACKERS     32
#define SC_MAX_SUMMON_SLOTS  2
#define SC_NUM_GS_TRACKS     6
#define SC_NUM_ST_TRACKS     4

#define GS_BELLY_IDLE        0
#define GS_BELLY_ADVANCING   1
#define GS_BELLY_CHARGING    2
#define GS_BELLY_CHARGE_TIME 1.65f

struct CSCNpcMoveHelper : public CAI_BaseNPC
{
	void SC_ForceGoTo( const Vector &vGoal ) { m_vecLastPosition = vGoal; SetSchedule( SCHED_FORCED_GO_RUN ); }
	bool SC_IsInAttackSchedule( void )
	{
		return IsCurSchedule( SCHED_RANGE_ATTACK1 ) || IsCurSchedule( SCHED_RANGE_ATTACK2 ) || IsCurSchedule( SCHED_RELOAD );
	}
};

struct SCSummonEntry_t
{
	EHANDLE hEnt;
	int     iType;
	Vector  vecLastGoal;
	Vector  vecLastPos;
	float   flNextMoveTime;
	float   flStuckTime;
	float   flNextYieldTime;
	int     iTrackIdx;
};

struct SCGunshipBelly_t
{
	int     iState;
	EHANDLE hTarget;
	Vector  vecAimPos;
	float   flStateStart;
	float   flCooldownEnd;
	float   flNextSteerTime;
	EHANDLE hPinch;
	EHANDLE hBlack;
	EHANDLE hHalo;
	EHANDLE hMuzzle;
	EHANDLE hGuideBeam;
	bool    bBlueStarted;
};

static const char *s_szSCGsTrackNames[SC_NUM_GS_TRACKS] = {
	"sc_gs_pt_0", "sc_gs_pt_1", "sc_gs_pt_2", "sc_gs_pt_3", "sc_gs_pt_4", "sc_gs_pt_5"
};
static const char *s_szSCStTrackNames[SC_NUM_ST_TRACKS] = {
	"sc_st_pt_0", "sc_st_pt_1", "sc_st_pt_2", "sc_st_pt_3"
};

static SCSummonEntry_t  g_SCSummons[SC_MAX_SUMMON_ENTS];
static SCGunshipBelly_t g_SCBelly[SC_MAX_SUMMON_ENTS];
static EHANDLE          g_SCGunshipTracks[SC_NUM_GS_TRACKS];
static EHANDLE          g_hSCGunshipDiveTrack = NULL;
static Vector           g_vecSCGunshipCenter = vec3_origin;
static float            g_flSCGunshipOrbitYaw = 0.0f;
static EHANDLE          g_SCStriderTracks[SC_NUM_ST_TRACKS];
static Vector           g_vecSCStriderCenter = vec3_origin;
static float            g_flSCStriderPatrolYaw = 0.0f;
static EHANDLE          g_SCPlayerAttackers[SC_MAX_ATTACKERS];
static EHANDLE          g_hSCPhysicalShield = NULL;
static int              g_iSCSummonSlotsUsed = 0;
static float            g_flSCNextAiUpdate = 0.0f;
static float            g_flSCNextFollowUpdate = 0.0f;
static float            g_flSCNextYieldUpdate = 0.0f;
static float            g_flSCNextManhackUpdate = 0.0f;
static float            g_flSCNextBellyScan = 0.0f;
static float            g_flSCNextPhysBlock = 0.0f;
static float            g_flSCNextPushSound = 0.0f;
static bool             g_bSCWasActive = false;
static bool             g_bSCAllowSummonDissolve = false;
static bool             g_bSCNeedSummonRescan = true;
static bool             g_bSCCampaignSynced = false;
static bool             g_bSCEliteSuitNotified = false;
static float            g_flSCLastServerTime = -1.0f;
static float            g_flSCNextSuitCheck = 0.0f;
static EHANDLE          g_hSCEliteSuitLight = NULL;

static float           g_flSCShieldEnergy = 100.0f;
static bool            g_bSCShieldDepleted = false;
static float           g_flSCShieldLastThink = 0.0f;

static bool            g_bSCHasOrder = false;
static Vector          g_vecSCOrderPos = vec3_origin;
static EHANDLE         g_hSCOrderTarget = NULL;
static float           g_flSCLastOrderTime = -10.0f;

static int SC_GetSummonTypeByName( CBaseEntity *pEnt )
{
	if ( !pEnt ) return 0;
	const char *szName = STRING( pEnt->GetEntityName() );
	if ( !szName || !szName[0] ) return 0;
	if ( !Q_stricmp( szName, "sc_summon_elite" ) )   return 1;
	if ( !Q_stricmp( szName, "sc_summon_strider" ) ) return 2;
	if ( !Q_stricmp( szName, "sc_summon_gunship" ) ) return 3;
	if ( !Q_stricmp( szName, "sc_summon_manhack" ) ) return 4;
	return 0;
}

static bool SC_IsInSummonArray( CBaseEntity *pEnt )
{
	if ( !pEnt ) return false;
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
		if ( g_SCSummons[i].hEnt.Get() == pEnt ) return true;
	return false;
}

static bool SC_IsSummonEntity( CBaseEntity *pEnt )
{
	return SC_IsInSummonArray( pEnt ) || ( SC_GetSummonTypeByName( pEnt ) > 0 );
}

static void SC_SendEntityInputStr( CBaseEntity *pEnt, CBasePlayer *pPlayer, const char *szInput, const char *szVal )
{
	if ( !pEnt ) return;
	variant_t v;
	if ( szVal && szVal[0] ) v.SetString( MAKE_STRING( szVal ) );
	pEnt->AcceptInput( szInput, pPlayer ? (CBaseEntity*)pPlayer : pEnt, pEnt, v, 0 );
}

static void SC_StopBellyEffects( int idx, bool bResetCooldown = false )
{
	if ( idx < 0 || idx >= SC_MAX_SUMMON_ENTS ) return;
	SCGunshipBelly_t &b = g_SCBelly[idx];
	EHANDLE *hs[5] = { &b.hPinch, &b.hBlack, &b.hHalo, &b.hMuzzle, &b.hGuideBeam };
	for ( int k = 0; k < 5; k++ )
	{
		if ( hs[k]->Get() ) { UTIL_Remove( hs[k]->Get() ); *(hs[k]) = NULL; }
	}
	b.iState = GS_BELLY_IDLE;
	b.hTarget = NULL;
	b.bBlueStarted = false;
	b.flStateStart = 0.0f;
	b.flNextSteerTime = 0.0f;
	if ( bResetCooldown ) b.flCooldownEnd = 0.0f;
}

static void SC_ResetSummonTimers( void )
{
	g_flSCNextAiUpdate = 0.0f;
	g_flSCNextFollowUpdate = 0.0f;
	g_flSCNextYieldUpdate = 0.0f;
	g_flSCNextManhackUpdate = 0.0f;
	g_flSCNextBellyScan = 0.0f;
	g_flSCNextPhysBlock = 0.0f;
	g_flSCNextPushSound = 0.0f;
	g_flSCLastOrderTime = -10.0f;
	g_flSCShieldLastThink = 0.0f;
	g_flSCNextSuitCheck = 0.0f;
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		g_SCSummons[i].flNextMoveTime = 0.0f;
		g_SCSummons[i].flStuckTime = 0.0f;
		g_SCSummons[i].flNextYieldTime = 0.0f;
		g_SCBelly[i].flCooldownEnd = 0.0f;
		g_SCBelly[i].flNextSteerTime = 0.0f;
	}
}

static void SC_ClearTrackingArrays( void )
{
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		g_SCSummons[i].hEnt = NULL;
		g_SCSummons[i].iType = 0;
		g_SCSummons[i].vecLastGoal = vec3_origin;
		g_SCSummons[i].vecLastPos = vec3_origin;
		g_SCSummons[i].flNextMoveTime = 0.0f;
		g_SCSummons[i].flStuckTime = 0.0f;
		g_SCSummons[i].flNextYieldTime = 0.0f;
		g_SCSummons[i].iTrackIdx = 0;
		g_SCBelly[i].iState = GS_BELLY_IDLE;
		g_SCBelly[i].hTarget = NULL;
		g_SCBelly[i].vecAimPos = vec3_origin;
		g_SCBelly[i].flStateStart = 0.0f;
		g_SCBelly[i].flCooldownEnd = 0.0f;
		g_SCBelly[i].flNextSteerTime = 0.0f;
		g_SCBelly[i].hPinch = NULL;
		g_SCBelly[i].hBlack = NULL;
		g_SCBelly[i].hHalo = NULL;
		g_SCBelly[i].hMuzzle = NULL;
		g_SCBelly[i].hGuideBeam = NULL;
		g_SCBelly[i].bBlueStarted = false;
	}
	for ( int i = 0; i < SC_NUM_GS_TRACKS; i++ ) g_SCGunshipTracks[i] = NULL;
	g_hSCGunshipDiveTrack = NULL;
	for ( int i = 0; i < SC_NUM_ST_TRACKS; i++ ) g_SCStriderTracks[i] = NULL;
	for ( int i = 0; i < SC_MAX_ATTACKERS; i++ ) g_SCPlayerAttackers[i] = NULL;
	g_hSCPhysicalShield = NULL;
	g_iSCSummonSlotsUsed = 0;
	g_bSCHasOrder = false;
	g_hSCOrderTarget = NULL;
	g_bSCWasActive = false;
	g_bSCNeedSummonRescan = true;
	g_bSCCampaignSynced = false;
	g_bSCEliteSuitNotified = false;
	g_flSCLastServerTime = -1.0f;
	g_flSCNextSuitCheck = 0.0f;
	g_hSCEliteSuitLight = NULL;
	SC_ResetSummonTimers();
}

static void SC_DrainShieldEnergy( CBasePlayer *pPlayer, float flDrain )
{
	if ( !mod_super_combine.GetBool() || !mod_sc_shield.GetBool() || flDrain <= 0.0f )
		return;

	g_flSCShieldEnergy -= flDrain;
	if ( g_flSCShieldEnergy <= 0.0f )
	{
		g_flSCShieldEnergy = 0.0f;
		g_bSCShieldDepleted = true;
		mod_sc_shield_energy.SetValue( 0.0f );
		mod_sc_shield_depleted.SetValue( 1 );
		mod_sc_shield.SetValue( 0 );
		SC_RemovePhysicalShield();

		if ( pPlayer )
		{
			Vector vecFwd; pPlayer->EyeVectors( &vecFwd );
			CEffectData fx;
			fx.m_vOrigin = pPlayer->EyePosition() + ( vecFwd * 34.0f );
			fx.m_vNormal = -vecFwd;
			DispatchEffect( "cball_explode", fx );

			enginesound->PrecacheSound( "ambient/energy/powerdown2.wav", true );
			enginesound->PrecacheSound( "ambient/energy/zap7.wav", true );
			pPlayer->EmitSound( "ambient/energy/powerdown2.wav" );
			pPlayer->EmitSound( "ambient/energy/zap7.wav" );
			pPlayer->ViewPunch( QAngle( -3.5f, random->RandomFloat( -2.5f, 2.5f ), 0.0f ) );
		}
	}
	else
	{
		mod_sc_shield_energy.SetValue( g_flSCShieldEnergy );
	}
}

class CSCPhysicalShield : public CBaseEntity
{
	DECLARE_CLASS( CSCPhysicalShield, CBaseEntity );
public:
	virtual void Spawn( void )
	{
		SetSolid( SOLID_OBB );
		SetSolidFlags( FSOLID_NOT_STANDABLE );
		SetMoveType( MOVETYPE_NONE );
		UTIL_SetSize( this, Vector( -6.0f, -35.0f, -28.0f ), Vector( 6.0f, 35.0f, 28.0f ) );
		SetCollisionGroup( COLLISION_GROUP_NONE );
		AddEffects( EF_NODRAW );
		__BLOCKS_LOS_CALL__
		m_takedamage = DAMAGE_YES;
		SetMaxHealth( 999999 );
		SetHealth( 999999 );
	}

	virtual bool ShouldCollide( int collisionGroup, int contentsMask ) const
	{
		if ( collisionGroup == COLLISION_GROUP_PLAYER || collisionGroup == COLLISION_GROUP_PLAYER_MOVEMENT )
			return false;
		return BaseClass::ShouldCollide( collisionGroup, contentsMask );
	}

	virtual int OnTakeDamage( const CTakeDamageInfo &info )
	{
		CBaseEntity *pOwner = GetOwnerEntity();
		CBaseEntity *pAttacker = info.GetAttacker();
		if ( pAttacker == pOwner || SC_IsSummonEntity( pAttacker ) ) { SetHealth( 999999 ); return 0; }
		if ( pAttacker && pAttacker != this ) SC_RecordPlayerAttacker( pAttacker );

		Vector vecHit = info.GetDamagePosition();
		if ( vecHit == vec3_origin ) vecHit = WorldSpaceCenter();
		Vector vecFwd; AngleVectors( GetAbsAngles(), &vecFwd );

		CEffectData fx; fx.m_vOrigin = vecHit; fx.m_vNormal = vecFwd;
		DispatchEffect( "StunstickImpact", fx );
		EmitSound( "weapons/physcannon/energy_bounce1.wav" );

		CBasePlayer *pPl = ToBasePlayer( pOwner );
		if ( !pPl ) pPl = UTIL_PlayerByIndex( 1 );
		if ( pPl ) pPl->ViewPunch( QAngle( random->RandomFloat( -0.55f, 0.55f ), random->RandomFloat( -0.55f, 0.55f ), 0.0f ) );

		mod_sc_shield_hit.SetValue( gpGlobals->curtime );
		SetHealth( 999999 );
		SC_DrainShieldEnergy( pPl, clamp( info.GetDamage() * 0.70f, 5.0f, 35.0f ) );
		return 0;
	}
};
LINK_ENTITY_TO_CLASS( sc_physical_shield, CSCPhysicalShield );

static void SC_RemovePhysicalShield( void )
{
	if ( g_hSCPhysicalShield.Get() ) { UTIL_Remove( g_hSCPhysicalShield.Get() ); g_hSCPhysicalShield = NULL; }
}

static void SC_UpdatePhysicalShield( CBasePlayer *pPlayer )
{
	bool bNeed = pPlayer && pPlayer->IsAlive() && mod_super_combine.GetBool() && mod_sc_shield.GetBool();
	if ( !bNeed ) { SC_RemovePhysicalShield(); return; }

	CBaseEntity *pShield = g_hSCPhysicalShield.Get();
	if ( !pShield )
	{
		pShield = CreateEntityByName( "sc_physical_shield" );
		if ( pShield ) { pShield->SetOwnerEntity( pPlayer ); DispatchSpawn( pShield ); pShield->Activate(); g_hSCPhysicalShield = pShield; }
	}
	if ( !pShield ) return;

	QAngle angShield( clamp( pPlayer->EyeAngles().x, -55.0f, 55.0f ), pPlayer->EyeAngles().y, 0.0f );
	Vector vecFwd, vecRight, vecUp;
	AngleVectors( angShield, &vecFwd, &vecRight, &vecUp );
	Vector vecEye = pPlayer->EyePosition();

	float flDist = 38.0f;
	trace_t trWall;
	UTIL_TraceLine( vecEye, vecEye + ( vecFwd * 38.0f ), MASK_SOLID_BRUSHONLY, pPlayer, COLLISION_GROUP_NONE, &trWall );
	if ( trWall.fraction < 1.0f )
		flDist = clamp( trWall.fraction * 38.0f - 5.0f, 18.0f, 38.0f );

	Vector vecShieldPos = vecEye + ( vecFwd * flDist ) - ( vecUp * 5.5f );
	pShield->SetOwnerEntity( pPlayer );
	pShield->SetAbsOrigin( vecShieldPos );
	pShield->SetAbsAngles( angShield );

	if ( gpGlobals->curtime < g_flSCNextPhysBlock ) return;
	g_flSCNextPhysBlock = gpGlobals->curtime + 0.04f;

	CBaseEntity *pList[32];
	int nFound = UTIL_EntitiesInSphere( pList, 32, vecShieldPos, 64.0f, 0 );
	for ( int i = 0; i < nFound; i++ )
	{
		if ( !mod_sc_shield.GetBool() ) break;
		CBaseEntity *pEnt = pList[i];
		if ( !pEnt || pEnt == pPlayer || pEnt == pShield || SC_IsSummonEntity( pEnt ) ) continue;
		if ( pEnt->GetOwnerEntity() == pPlayer || pEnt->GetMoveParent() == pPlayer ) continue;
		if ( pEnt->IsWorld() || pEnt->GetSolid() == SOLID_NONE ) continue;

		Vector vecToEnt = pEnt->WorldSpaceCenter() - vecEye;
		if ( vecToEnt.NormalizeInPlace() < 0.01f || DotProduct( vecFwd, vecToEnt ) < 0.16f ) continue;

		CAI_BaseNPC *pNpc = pEnt->MyNPCPointer();
		if ( pNpc && pNpc->IsAlive() )
		{
			if ( pNpc->IRelationType( pPlayer ) == D_LI ) continue;
			pNpc->SetGroundEntity( NULL );
			pNpc->ApplyAbsVelocityImpulse( ( vecFwd * 290.0f ) + Vector( 0, 0, 95.0f ) );
			if ( gpGlobals->curtime >= g_flSCNextPushSound )
			{
				g_flSCNextPushSound = gpGlobals->curtime + 0.22f;
				CEffectData fx; fx.m_vOrigin = pEnt->WorldSpaceCenter(); fx.m_vNormal = vecFwd;
				DispatchEffect( "StunstickImpact", fx );
				pShield->EmitSound( "weapons/physcannon/energy_bounce1.wav" );
				mod_sc_shield_hit.SetValue( gpGlobals->curtime );
				SC_DrainShieldEnergy( pPlayer, 10.0f );
			}
			continue;
		}

		IPhysicsObject *pPhys = pEnt->VPhysicsGetObject();
		int iMove = pEnt->GetMoveType();
		if ( pPhys || iMove == MOVETYPE_FLY || iMove == MOVETYPE_FLYGRAVITY || iMove == MOVETYPE_VPHYSICS )
		{
			if ( pPhys && !pPhys->IsMoveable() ) continue;
			Vector vecVel = vec3_origin;
			if ( pPhys ) pPhys->GetVelocity( &vecVel, NULL ); else vecVel = pEnt->GetAbsVelocity();
			if ( DotProduct( vecVel, vecFwd ) < -15.0f )
			{
				float flSpd = vecVel.Length() * 0.95f; if ( flSpd < 400.0f ) flSpd = 400.0f;
				Vector vecRefl = ( vecFwd * flSpd ) + Vector( 0, 0, 75.0f );
				if ( pPhys ) pPhys->SetVelocityInstantaneous( &vecRefl, NULL ); else pEnt->SetAbsVelocity( vecRefl );
				if ( gpGlobals->curtime >= g_flSCNextPushSound )
				{
					g_flSCNextPushSound = gpGlobals->curtime + 0.16f;
					CEffectData fx; fx.m_vOrigin = pEnt->WorldSpaceCenter(); fx.m_vNormal = vecFwd;
					DispatchEffect( "StunstickImpact", fx );
					pShield->EmitSound( "weapons/physcannon/energy_bounce1.wav" );
					mod_sc_shield_hit.SetValue( gpGlobals->curtime );
					SC_DrainShieldEnergy( pPlayer, 12.0f );
				}
			}
		}
	}
}

static bool SC_HasAliveSummons( void )
{
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
		if ( g_SCSummons[i].hEnt.Get() && g_SCSummons[i].hEnt.Get()->IsAlive() ) return true;
	return false;
}

bool SC_ShouldBlockSummonDamage( CBaseEntity *pVictim, const CTakeDamageInfo &info )
{
	if ( g_bSCAllowSummonDissolve || !pVictim ) return false;
	CBaseEntity *pAttacker = info.GetAttacker(), *pInf = info.GetInflictor();
	CBaseEntity *pInfOwner = pInf ? pInf->GetOwnerEntity() : NULL;
	bool bFromSummon = SC_IsSummonEntity( pAttacker ) || SC_IsSummonEntity( pInf ) || SC_IsSummonEntity( pInfOwner );

	if ( bFromSummon )
	{
		if ( pVictim->IsPlayer() ) return true;
		if ( pVictim->MyNPCPointer() && !SC_IsSummonEntity( pVictim ) )
		{
			CBasePlayer *pPl = UTIL_PlayerByIndex( 1 );
			if ( pPl && pVictim->MyNPCPointer()->IRelationType( pPl ) == D_LI ) return true;
		}
	}

	if ( !SC_IsSummonEntity( pVictim ) ) return false;
	if ( pAttacker && pAttacker->IsPlayer() ) return true;
	if ( pInf )
	{
		if ( pInf->IsPlayer() ) return true;
		if ( pInfOwner && ( pInfOwner->IsPlayer() || SC_IsSummonEntity( pInfOwner ) ) ) return true;
	}
	if ( bFromSummon ) return true;
	if ( pAttacker && pAttacker->MyNPCPointer() )
	{
		CBasePlayer *pPl = UTIL_PlayerByIndex( 1 );
		if ( pPl && pAttacker->MyNPCPointer()->IRelationType( pPl ) == D_LI ) return true;
	}
	return false;
}

static void SC_AddSummonHandle( CBaseEntity *pEnt, int iType )
{
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		if ( !g_SCSummons[i].hEnt.Get() )
		{
			g_SCSummons[i].hEnt = pEnt;
			g_SCSummons[i].iType = iType;
			g_SCSummons[i].vecLastGoal = vec3_origin;
			g_SCSummons[i].vecLastPos = pEnt->GetAbsOrigin();
			g_SCSummons[i].flNextMoveTime = 0.0f;
			g_SCSummons[i].flStuckTime = 0.0f;
			g_SCSummons[i].flNextYieldTime = 0.0f;
			return;
		}
	}
}

static CBaseEntity *SC_FindAPCForDriver( CBaseEntity *pDriver )
{
	if ( !pDriver ) return NULL;
	CBaseEntity *pBest = NULL;
	float flBestD2 = 220.0f * 220.0f;
	for ( CBaseEntity *pEnt = gEntList.FirstEnt(); pEnt != NULL; pEnt = gEntList.NextEnt( pEnt ) )
	{
		if ( !pEnt || !pEnt->IsAlive() || !FClassnameIs( pEnt, "prop_vehicle_apc" ) ) continue;
		float flD2 = ( pEnt->GetAbsOrigin() - pDriver->GetAbsOrigin() ).LengthSqr();
		if ( flD2 < flBestD2 ) { flBestD2 = flD2; pBest = pEnt; }
	}
	return pBest;
}

static bool SC_HasAliveAPCDriverNear( CBaseEntity *pApc )
{
	if ( !pApc ) return false;
	for ( CBaseEntity *pEnt = gEntList.FirstEnt(); pEnt != NULL; pEnt = gEntList.NextEnt( pEnt ) )
	{
		if ( !pEnt || !pEnt->IsAlive() || !FClassnameIs( pEnt, "npc_apcdriver" ) ) continue;
		if ( ( pEnt->GetAbsOrigin() - pApc->GetAbsOrigin() ).LengthSqr() < ( 220.0f * 220.0f ) )
			return true;
	}
	return false;
}

static bool SC_IsEnemyVehicleOrTank( CBaseEntity *pEnt )
{
	if ( !pEnt || !pEnt->IsAlive() || pEnt->GetHealth() <= 0 || pEnt->m_takedamage == DAMAGE_NO ) return false;
	if ( FClassnameIs( pEnt, "prop_vehicle_apc" ) ) return true;
	if ( Q_strnicmp( pEnt->GetClassname(), "func_tank", 9 ) == 0 ) return true;
	return false;
}

static void SC_RecordPlayerAttacker( CBaseEntity *pAttacker )
{
	if ( !pAttacker || SC_IsSummonEntity( pAttacker ) ) return;
	if ( FClassnameIs( pAttacker, "npc_apcdriver" ) )
	{
		CBaseEntity *pApc = SC_FindAPCForDriver( pAttacker );
		if ( pApc ) pAttacker = pApc;
	}
	if ( !pAttacker->MyNPCPointer() && !SC_IsEnemyVehicleOrTank( pAttacker ) ) return;
	for ( int i = 0; i < SC_MAX_ATTACKERS; i++ ) if ( g_SCPlayerAttackers[i].Get() == pAttacker ) return;
	for ( int i = 0; i < SC_MAX_ATTACKERS; i++ ) if ( !g_SCPlayerAttackers[i].Get() || !g_SCPlayerAttackers[i].Get()->IsAlive() ) { g_SCPlayerAttackers[i] = pAttacker; return; }
}

static bool SC_IsRecordedAttacker( CBaseEntity *pEnt )
{
	if ( !pEnt ) return false;
	for ( int i = 0; i < SC_MAX_ATTACKERS; i++ ) if ( g_SCPlayerAttackers[i].Get() == pEnt ) return true;
	return false;
}

static void SC_RemoveGunshipTracks( void )
{
	for ( int i = 0; i < SC_NUM_GS_TRACKS; i++ ) if ( g_SCGunshipTracks[i].Get() ) { UTIL_Remove( g_SCGunshipTracks[i].Get() ); g_SCGunshipTracks[i] = NULL; }
	if ( g_hSCGunshipDiveTrack.Get() ) { UTIL_Remove( g_hSCGunshipDiveTrack.Get() ); g_hSCGunshipDiveTrack = NULL; }
}

static void SC_RemoveStriderTracks( void )
{
	for ( int i = 0; i < SC_NUM_ST_TRACKS; i++ ) if ( g_SCStriderTracks[i].Get() ) { UTIL_Remove( g_SCStriderTracks[i].Get() ); g_SCStriderTracks[i] = NULL; }
}

static Vector SC_FindClearAirPoint( CBaseEntity *pIgnore, const Vector &vecCenter, float flYawRad, float flRadius, float flDesiredZ )
{
	trace_t trUp;
	UTIL_TraceLine( vecCenter + Vector( 0, 0, 48.0f ), vecCenter + Vector( 0, 0, flDesiredZ + 64.0f ), MASK_SOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &trUp );
	float flCeilZ = ( trUp.fraction < 1.0f ) ? ( trUp.endpos.z - 68.0f ) : ( vecCenter.z + flDesiredZ );
	float flStartZ = clamp( flCeilZ, vecCenter.z + 96.0f, vecCenter.z + flDesiredZ );

	Vector vecOrigin( vecCenter.x, vecCenter.y, flStartZ );
	Vector vecDir( cosf( flYawRad ), sinf( flYawRad ), 0.0f );
	Vector vecEnd = vecOrigin + ( vecDir * flRadius );

	trace_t trH;
	UTIL_TraceLine( vecOrigin, vecEnd, MASK_SOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &trH );
	Vector vecPos = ( trH.fraction < 1.0f ) ? ( trH.endpos + trH.plane.normal * 96.0f ) : vecEnd;

	trace_t trDown, trSky;
	UTIL_TraceLine( vecPos, vecPos - Vector( 0, 0, 512.0f ), MASK_SOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &trDown );
	UTIL_TraceLine( vecPos, vecPos + Vector( 0, 0, 140.0f ), MASK_SOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &trSky );
	float flFloorZ = ( trDown.fraction < 1.0f ) ? trDown.endpos.z : vecCenter.z;
	float flMinZ = flFloorZ + 120.0f;
	float flTopZ = ( trSky.fraction < 1.0f ) ? ( trSky.endpos.z - 68.0f ) : ( flFloorZ + flDesiredZ );
	if ( flTopZ < flMinZ ) flTopZ = flMinZ;
	vecPos.z = clamp( flFloorZ + flDesiredZ, flMinZ, flTopZ );
	return vecPos;
}

static void SC_UpdateGunshipTracksAt( CBasePlayer *pPlayer, const Vector &vecCenter )
{
	const float flBaseStep = 6.2831853f / (float)SC_NUM_GS_TRACKS;
	for ( int i = 0; i < SC_NUM_GS_TRACKS; i++ )
	{
		CBaseEntity *pT = g_SCGunshipTracks[i].Get();
		if ( !pT ) continue;
		float flYaw = g_flSCGunshipOrbitYaw + ( flBaseStep * (float)i );
		float flRadius = ( i % 2 == 0 ) ? 540.0f : 440.0f;
		float flAlt = ( i % 2 == 0 ) ? 320.0f : 250.0f;
		pT->SetAbsOrigin( SC_FindClearAirPoint( pPlayer, vecCenter, flYaw, flRadius, flAlt ) );
	}
	g_vecSCGunshipCenter = vecCenter;
}

static void SC_EnsureGunshipTracks( CBasePlayer *pPlayer )
{
	bool bAllValid = ( g_hSCGunshipDiveTrack.Get() != NULL );
	if ( bAllValid )
	{
		for ( int i = 0; i < SC_NUM_GS_TRACKS; i++ )
			if ( !g_SCGunshipTracks[i].Get() ) { bAllValid = false; break; }
	}
	if ( bAllValid ) return;

	SC_RemoveGunshipTracks();
	Vector vecInit = pPlayer ? ( pPlayer->GetAbsOrigin() + Vector( 0, 0, 260.0f ) ) : vec3_origin;

	// Pass 1: spawn todos os path_tracks antes de Activate para linkar o loop completo
	for ( int i = 0; i < SC_NUM_GS_TRACKS; i++ )
	{
		CBaseEntity *pT = CreateEntityByName( "path_track" );
		if ( pT )
		{
			pT->KeyValue( "targetname", s_szSCGsTrackNames[i] );
			pT->KeyValue( "target", s_szSCGsTrackNames[( i + 1 ) % SC_NUM_GS_TRACKS] );
			pT->KeyValue( "speed", "680" );
			pT->SetAbsOrigin( vecInit );
			DispatchSpawn( pT );
			g_SCGunshipTracks[i] = pT;
		}
	}
	CBaseEntity *pDive = CreateEntityByName( "path_track" );
	if ( pDive )
	{
		pDive->KeyValue( "targetname", "sc_gs_pt_dive" );
		pDive->KeyValue( "target", s_szSCGsTrackNames[0] );
		pDive->KeyValue( "speed", "760" );
		pDive->SetAbsOrigin( vecInit );
		DispatchSpawn( pDive );
		g_hSCGunshipDiveTrack = pDive;
	}

	// Pass 2: agora todos existem em gEntList -> Activate liga m_pnext corretamente
	for ( int i = 0; i < SC_NUM_GS_TRACKS; i++ )
		if ( g_SCGunshipTracks[i].Get() ) g_SCGunshipTracks[i].Get()->Activate();
	if ( g_hSCGunshipDiveTrack.Get() ) g_hSCGunshipDiveTrack.Get()->Activate();

	if ( pPlayer )
		SC_UpdateGunshipTracksAt( pPlayer, g_bSCHasOrder ? g_vecSCOrderPos : pPlayer->GetAbsOrigin() );
}

static Vector SC_FindClearStriderPoint( CBaseEntity *pIgnore, const Vector &vecCenter, float flYawRad, float flRadius )
{
	Vector vecStart = vecCenter + Vector( 0, 0, 128.0f );
	Vector vecDir( cosf( flYawRad ), sinf( flYawRad ), 0.0f );
	trace_t trH;
	UTIL_TraceLine( vecStart, vecStart + ( vecDir * flRadius ), MASK_NPCSOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &trH );
	Vector vecSpot = ( trH.fraction < 1.0f ) ? ( trH.endpos + trH.plane.normal * 78.0f ) : trH.endpos;

	trace_t trD;
	UTIL_TraceLine( vecSpot + Vector( 0, 0, 64.0f ), vecSpot - Vector( 0, 0, 384.0f ), MASK_NPCSOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &trD );
	Vector vecFloor = ( trD.fraction < 1.0f ) ? trD.endpos : vecCenter;

	trace_t trC;
	UTIL_TraceLine( vecFloor + Vector( 0, 0, 24.0f ), vecFloor + Vector( 0, 0, 340.0f ), MASK_SOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &trC );
	float flMinZ = vecFloor.z + 115.0f;
	float flMaxZ = ( trC.fraction < 1.0f ) ? ( trC.endpos.z - 54.0f ) : ( vecFloor.z + 280.0f );
	if ( flMaxZ < flMinZ ) flMaxZ = flMinZ;
	float flFinalZ = clamp( vecFloor.z + 275.0f, flMinZ, flMaxZ );
	return Vector( vecFloor.x, vecFloor.y, flFinalZ );
}

static void SC_UpdateStriderTracksAt( CBasePlayer *pPlayer, const Vector &vecCenter )
{
	const float flBaseStep = 6.2831853f / (float)SC_NUM_ST_TRACKS;
	for ( int i = 0; i < SC_NUM_ST_TRACKS; i++ )
	{
		CBaseEntity *pT = g_SCStriderTracks[i].Get();
		if ( !pT ) continue;
		float flYaw = g_flSCStriderPatrolYaw + ( flBaseStep * (float)i );
		float flRad = ( i % 2 == 0 ) ? 320.0f : 230.0f;
		pT->SetAbsOrigin( SC_FindClearStriderPoint( pPlayer, vecCenter, flYaw, flRad ) );
	}
	g_vecSCStriderCenter = vecCenter;
}

static void SC_EnsureStriderTracks( CBasePlayer *pPlayer )
{
	bool bAllValid = true;
	for ( int i = 0; i < SC_NUM_ST_TRACKS; i++ )
		if ( !g_SCStriderTracks[i].Get() ) { bAllValid = false; break; }
	if ( bAllValid ) return;

	SC_RemoveStriderTracks();
	Vector vecInit = pPlayer ? ( pPlayer->GetAbsOrigin() + Vector( 0, 0, 260.0f ) ) : vec3_origin;

	for ( int i = 0; i < SC_NUM_ST_TRACKS; i++ )
	{
		CBaseEntity *pT = CreateEntityByName( "path_track" );
		if ( pT )
		{
			pT->KeyValue( "targetname", s_szSCStTrackNames[i] );
			pT->KeyValue( "target", s_szSCStTrackNames[( i + 1 ) % SC_NUM_ST_TRACKS] );
			pT->SetAbsOrigin( vecInit );
			DispatchSpawn( pT );
			g_SCStriderTracks[i] = pT;
		}
	}
	for ( int i = 0; i < SC_NUM_ST_TRACKS; i++ )
		if ( g_SCStriderTracks[i].Get() ) g_SCStriderTracks[i].Get()->Activate();

	if ( pPlayer )
		SC_UpdateStriderTracksAt( pPlayer, g_bSCHasOrder ? g_vecSCOrderPos : pPlayer->GetAbsOrigin() );
}

static Vector SC_GetGunshipBellyPos( CBaseEntity *pGunship )
{
	if ( !pGunship ) return vec3_origin;
	CBaseAnimating *pAnim = pGunship->GetBaseAnimating();
	if ( pAnim )
	{
		int iAtt = pAnim->LookupAttachment( "BellyGun" );
		if ( iAtt > 0 )
		{
			Vector vecPos; QAngle angPos;
			if ( pAnim->GetAttachment( iAtt, vecPos, angPos ) )
				return vecPos;
		}
	}
	return pGunship->GetAbsOrigin() - Vector( 0, 0, 42.0f );
}

static void SC_ApplySummonClassRelations( CAI_BaseNPC *pSum, CBasePlayer *pPlayer )
{
	if ( !pSum ) return;
	pSum->AddEntityRelationship( pSum, D_LI, 99 );
	if ( pPlayer ) pSum->AddEntityRelationship( pPlayer, D_LI, 99 );
__SC_CLASS_REL_LINES__
}

static bool SC_IsHeavyTarget( CBaseEntity *pEnt )
{
	if ( !pEnt ) return false;
	return FClassnameIs( pEnt, "prop_vehicle_apc" )
		|| FClassnameIs( pEnt, "npc_helicopter" )
		|| FClassnameIs( pEnt, "npc_strider" )
		|| FClassnameIs( pEnt, "npc_combinegunship" )
		|| FClassnameIs( pEnt, "npc_antlionguard" )
		|| ( Q_strnicmp( pEnt->GetClassname(), "func_tank", 9 ) == 0 );
}

static bool SC_IsTargetStillAlive( CBaseEntity *pEnt )
{
	if ( !pEnt || !pEnt->IsAlive() ) return false;
	if ( !pEnt->MyNPCPointer() && ( pEnt->GetHealth() <= 0 || pEnt->m_takedamage == DAMAGE_NO ) ) return false;
	return true;
}

static bool SC_CanSummonSeeTarget( CAI_BaseNPC *pSum, CBaseEntity *pTarget )
{
	if ( !pSum || !pTarget ) return false;
	if ( pSum->FVisible( pTarget ) ) return true;
	Vector vecSrc = pSum->EyePosition();
	Vector vecDst = pTarget->WorldSpaceCenter();
	trace_t tr;
	UTIL_TraceLine( vecSrc, vecDst, MASK_SOLID_BRUSHONLY, pSum, COLLISION_GROUP_NONE, &tr );
	if ( tr.fraction >= 0.90f || tr.m_pEnt == pTarget ) return true;
	UTIL_TraceLine( pSum->WorldSpaceCenter(), pTarget->EyePosition(), MASK_SOLID_BRUSHONLY, pSum, COLLISION_GROUP_NONE, &tr );
	return ( tr.fraction >= 0.90f || tr.m_pEnt == pTarget );
}

static bool SC_IsHostileVehicleOrTank( CBasePlayer *pPlayer, CBaseEntity *pEnt )
{
	if ( !pPlayer || !SC_IsEnemyVehicleOrTank( pEnt ) || SC_IsSummonEntity( pEnt ) ) return false;
	if ( pEnt->GetOwnerEntity() == pPlayer ) return false;
	CBaseEntity *pOrderTarget = g_hSCOrderTarget.Get();
	if ( pEnt == pOrderTarget || SC_IsRecordedAttacker( pEnt ) ) return true;
	if ( FClassnameIs( pEnt, "prop_vehicle_apc" ) )
		return ( pEnt->Classify() == CLASS_COMBINE ) || SC_HasAliveAPCDriverNear( pEnt );
	return ( pEnt->Classify() == CLASS_COMBINE );
}

static bool SC_IsHostileToPlayer( CBasePlayer *pPlayer, CBaseEntity *pEnt )
{
	if ( !pPlayer || !SC_IsTargetStillAlive( pEnt ) || SC_IsSummonEntity( pEnt ) ) return false;
	if ( FClassnameIs( pEnt, "npc_apcdriver" ) ) return false;
	if ( SC_IsHostileVehicleOrTank( pPlayer, pEnt ) ) return true;
	CAI_BaseNPC *pNpc = pEnt->MyNPCPointer();
	if ( !pNpc || pNpc->IsEffectActive( EF_NODRAW ) ) return false;
	CBaseEntity *pOrderTarget = g_hSCOrderTarget.Get();
	CBaseEntity *pNpcEn = pNpc->GetEnemy();
	return ( pNpc->IRelationType( pPlayer ) == D_HT )
		|| ( pNpcEn == pPlayer )
		|| SC_IsSummonEntity( pNpcEn )
		|| SC_IsRecordedAttacker( pNpc )
		|| ( pEnt == pOrderTarget );
}

static Vector SC_ComputeGunshipHoverPos( CBaseEntity *pIgnore, CBaseEntity *pTarget )
{
	Vector vecBase = pTarget->WorldSpaceCenter();
	trace_t trUp;
	UTIL_TraceLine( vecBase + Vector( 0, 0, 24.0f ), vecBase + Vector( 0, 0, 320.0f ), MASK_SOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &trUp );
	float flMinZ = vecBase.z + 115.0f;
	float flCeilZ = ( trUp.fraction < 1.0f ) ? ( trUp.endpos.z - 64.0f ) : ( vecBase.z + 255.0f );
	if ( flCeilZ < flMinZ ) flCeilZ = flMinZ;
	float flZ = clamp( vecBase.z + 245.0f, flMinZ, flCeilZ );
	return Vector( vecBase.x, vecBase.y, flZ );
}

static void SC_FireGunshipBellyCannon( CBaseEntity *pGunship, CBasePlayer *pPlayer, int idx )
{
	SCGunshipBelly_t &b = g_SCBelly[idx];
	Vector vecBelly = SC_GetGunshipBellyPos( pGunship );
	Vector vecTargetPos = b.vecAimPos;

	CBaseEntity *pTarget = b.hTarget.Get();
	if ( pTarget && pTarget->IsAlive() )
	{
		Vector vecDelta = pTarget->WorldSpaceCenter() - vecBelly;
		if ( vecDelta.Length2D() < 320.0f && vecDelta.z < -25.0f )
			vecTargetPos = pTarget->WorldSpaceCenter();
	}

	Vector vecDir = vecTargetPos - vecBelly;
	if ( vecDir.z > -30.0f || vecDir.LengthSqr() < 100.0f )
		vecDir = Vector( 0.0f, 0.0f, -1.0f );
	else
		vecDir.NormalizeInPlace();

	trace_t tr;
	UTIL_TraceLine( vecBelly, vecBelly + ( vecDir * 2400.0f ), MASK_SHOT, pGunship, COLLISION_GROUP_NONE, &tr );

	bool bOldPrec = CBaseEntity::IsPrecacheAllowed(); CBaseEntity::SetAllowPrecache( true );
	CBaseEntity::PrecacheModel( "effects/blueblacklargebeam.vmt" );
	CBaseEntity::PrecacheModel( "sprites/physbeam.vmt" );
	CBaseEntity::PrecacheModel( "sprites/laserbeam.vmt" );
	CBaseEntity::PrecacheModel( "sprites/glow01.vmt" );
	CBaseEntity::PrecacheModel( "effects/strider_bulge_dudv.vmt" );
	enginesound->PrecacheSound( "npc/strider/fire.wav", true );
	CBaseEntity::SetAllowPrecache( bOldPrec );

	pGunship->EmitSound( "npc/strider/fire.wav" );

	CBeam *pO = CBeam::BeamCreate( "effects/blueblacklargebeam.vmt", 9.0f );
	if ( pO ) { pO->PointsInit( vecBelly, tr.endpos ); pO->SetColor( 75, 165, 255 ); pO->SetBrightness( 255 ); pO->SetNoise( 0.9f ); pO->SetEndWidth( 24.0f ); pO->LiveForTime( 0.36f ); }
	CBeam *pM = CBeam::BeamCreate( "sprites/physbeam.vmt", 5.2f );
	if ( pM ) { pM->PointsInit( vecBelly, tr.endpos ); pM->SetColor( 55, 145, 255 ); pM->SetBrightness( 255 ); pM->SetNoise( 1.2f ); pM->SetEndWidth( 14.0f ); pM->LiveForTime( 0.30f ); }
	CBeam *pC = CBeam::BeamCreate( "sprites/laserbeam.vmt", 2.6f );
	if ( pC ) { pC->PointsInit( vecBelly, tr.endpos ); pC->SetColor( 255, 255, 255 ); pC->SetBrightness( 255 ); pC->SetNoise( 0.1f ); pC->SetEndWidth( 6.8f ); pC->LiveForTime( 0.24f ); }

#if SC_HAS_NATIVE_CONCUSSIVE_BLAST
	CreateConcussiveBlast( tr.endpos, tr.plane.normal, pGunship, 1.0f );
#endif
	CBaseEntity *pPE = CreateEntityByName( "env_physexplosion" );
	if ( pPE )
	{
		pPE->SetAbsOrigin( tr.endpos + tr.plane.normal * 10.0f );
		pPE->KeyValue( "magnitude", "520" );
		pPE->KeyValue( "radius", "360" );
		pPE->KeyValue( "spawnflags", "1" );
		DispatchSpawn( pPE ); pPE->Activate();
		pPE->AcceptInput( "Explode", pGunship, pGunship, variant_t(), 0 );
		pPE->SetThink( &CBaseEntity::SUB_Remove );
		pPE->SetNextThink( gpGlobals->curtime + 0.5f );
	}

	UTIL_DecalTrace( &tr, "Scorch" );
	CEffectData data; data.m_vOrigin = tr.endpos; data.m_vNormal = tr.plane.normal;
	DispatchEffect( "cball_explode", data );
	DispatchEffect( "AR2Explosion", data );

	CSprite *pBg = CSprite::SpriteCreate( "effects/strider_bulge_dudv.vmt", tr.endpos + tr.plane.normal * 16.0f, false );
	if ( pBg ) { pBg->SetTransparency( kRenderTransAlpha, 255, 255, 255, 255, kRenderFxNone ); pBg->SetScale( 0.7f ); pBg->Expand( 20.0f, 820.0f ); }
	CSprite *pIG = CSprite::SpriteCreate( "sprites/glow01.vmt", tr.endpos + tr.plane.normal * 12.0f, false );
	if ( pIG ) { pIG->SetTransparency( kRenderTransAdd, 50, 145, 255, 255, kRenderFxNoDissipation ); pIG->SetScale( 3.0f ); pIG->Expand( 16.0f, 760.0f ); }

	if ( tr.m_pEnt && tr.m_pEnt != pGunship && !tr.m_pEnt->IsPlayer() && !SC_IsSummonEntity( tr.m_pEnt ) )
	{
		CTakeDamageInfo dd( pGunship, pGunship, 600.0f, DMG_DISSOLVE | DMG_BLAST | DMG_ENERGYBEAM );
		CalculateExplosiveDamageForce( &dd, vecDir, tr.endpos, 4.5f );
		tr.m_pEnt->TakeDamage( dd );
	}
	CTakeDamageInfo di( pGunship, pGunship, 340.0f, DMG_DISSOLVE | DMG_BLAST | DMG_ENERGYBEAM );
	CalculateExplosiveDamageForce( &di, vecDir, tr.endpos, 4.5f );
	RadiusDamage( di, tr.endpos, 310.0f, CLASS_NONE, pGunship );
	UTIL_ScreenShake( tr.endpos, 22.0f, 150.0f, 1.3f, 1200.0f, SHAKE_START );

	SC_StopBellyEffects( idx, false );
	b.flCooldownEnd = gpGlobals->curtime + 12.0f;
	int iNextTr = ( g_SCSummons[idx].iTrackIdx + 1 ) % SC_NUM_GS_TRACKS;
	g_SCSummons[idx].iTrackIdx = iNextTr;
	SC_SendEntityInputStr( pGunship, pPlayer, "SetTrack", s_szSCGsTrackNames[iNextTr] );
}

static void SC_StartGunshipBellyCharge( CBaseEntity *pGunship, CBasePlayer *pPlayer, int idx, CBaseEntity *pTarget )
{
	SC_StopBellyEffects( idx, false );
	SCGunshipBelly_t &b = g_SCBelly[idx];
	b.iState = GS_BELLY_CHARGING;
	b.hTarget = pTarget;
	b.vecAimPos = pTarget ? pTarget->WorldSpaceCenter() : ( pGunship->GetAbsOrigin() - Vector( 0, 0, 320.0f ) );
	b.flStateStart = gpGlobals->curtime;
	b.bBlueStarted = false;

	bool bOldPrec = CBaseEntity::IsPrecacheAllowed(); CBaseEntity::SetAllowPrecache( true );
	CBaseEntity::PrecacheModel( "effects/strider_pinch_dudv.vmt" );
	CBaseEntity::PrecacheModel( "sprites/strider_blackball.vmt" );
	CBaseEntity::PrecacheModel( "effects/strider_muzzle.vmt" );
	CBaseEntity::PrecacheModel( "sprites/glow01.vmt" );
	CBaseEntity::PrecacheModel( "sprites/laserbeam.vmt" );
	enginesound->PrecacheSound( "npc/strider/charging.wav", true );
	CBaseEntity::SetAllowPrecache( bOldPrec );

	Vector vecBelly = SC_GetGunshipBellyPos( pGunship );
	pGunship->EmitSound( "npc/strider/charging.wav" );

	CSprite *pPinch = CSprite::SpriteCreate( "effects/strider_pinch_dudv.vmt", vecBelly, false );
	if ( pPinch ) { pPinch->SetMoveType( MOVETYPE_NONE ); pPinch->AddEFlags( EFL_FORCE_CHECK_TRANSMIT ); pPinch->SetTransparency( kRenderTransAlpha, 255, 255, 255, 255, kRenderFxNone ); pPinch->SetScale( 0.22f ); b.hPinch = pPinch; }

	CSprite *pBlack = CSprite::SpriteCreate( "sprites/strider_blackball.vmt", vecBelly, false );
	if ( pBlack ) { pBlack->SetMoveType( MOVETYPE_NONE ); pBlack->AddEFlags( EFL_FORCE_CHECK_TRANSMIT ); pBlack->SetTransparency( kRenderTransTexture, 4, 8, 22, 40, kRenderFxNone ); pBlack->SetBrightness( 40 ); pBlack->SetScale( 0.12f ); b.hBlack = pBlack; }

	if ( g_hSCGunshipDiveTrack.Get() && pTarget )
	{
		g_hSCGunshipDiveTrack.Get()->SetAbsOrigin( SC_ComputeGunshipHoverPos( pGunship, pTarget ) );
		SC_SendEntityInputStr( pGunship, pPlayer, "SetTrack", "sc_gs_pt_dive" );
	}
}

static void SC_UpdateGunshipBellyPerFrame( CBasePlayer *pPlayer )
{
	if ( !pPlayer ) return;
	float flNow = gpGlobals->curtime;

	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		if ( g_SCSummons[i].iType != 3 ) continue;
		CBaseEntity *pGunship = g_SCSummons[i].hEnt.Get();
		SCGunshipBelly_t &b = g_SCBelly[i];
		if ( !pGunship || !pGunship->IsAlive() )
		{
			if ( b.iState != GS_BELLY_IDLE || b.hPinch.Get() || b.hBlack.Get() || b.hHalo.Get() || b.hMuzzle.Get() || b.hGuideBeam.Get() )
				SC_StopBellyEffects( i, true );
			continue;
		}
		if ( b.iState != GS_BELLY_CHARGING ) continue;

		float flEl = flNow - b.flStateStart;
		Vector vecBelly = SC_GetGunshipBellyPos( pGunship );
		CBaseEntity *pTarget = b.hTarget.Get();
		if ( pTarget && pTarget->IsAlive() )
		{
			Vector vecD = pTarget->WorldSpaceCenter() - vecBelly;
			if ( vecD.Length2D() < 320.0f && vecD.z < -25.0f )
				b.vecAimPos = pTarget->WorldSpaceCenter();
		}

		// Estabiliza o Gunship em pairado sobre o alvo durante o carregamento
		if ( flNow >= b.flNextSteerTime )
		{
			b.flNextSteerTime = flNow + 0.08f;
			Vector vecVel = pGunship->GetAbsVelocity();
			Vector vecHover = ( pTarget && pTarget->IsAlive() ) ? SC_ComputeGunshipHoverPos( pGunship, pTarget ) : ( b.vecAimPos + Vector( 0, 0, 220.0f ) );
			if ( g_hSCGunshipDiveTrack.Get() ) g_hSCGunshipDiveTrack.Get()->SetAbsOrigin( vecHover );
			Vector vecPull = vecHover - pGunship->GetAbsOrigin();
			vecPull.z *= 0.4f;
			if ( vecPull.Length2D() > 32.0f )
			{
				vecPull.NormalizeInPlace();
				pGunship->SetAbsVelocity( vecVel * 0.80f + vecPull * 65.0f );
			}
			else
			{
				pGunship->SetAbsVelocity( Vector( vecVel.x * 0.78f, vecVel.y * 0.78f, vecVel.z * 0.85f ) );
			}
		}

		if ( b.hPinch.Get() )
		{
			if ( flEl >= 0.65f ) { UTIL_Remove( b.hPinch.Get() ); b.hPinch = NULL; }
			else { CSprite *p = static_cast<CSprite*>( b.hPinch.Get() ); p->SetAbsOrigin( vecBelly ); p->SetScale( 0.22f - clamp( flEl / 0.65f, 0.0f, 1.0f ) * 0.17f ); }
		}
		if ( b.hBlack.Get() )
		{
			if ( flEl >= 1.15f ) { UTIL_Remove( b.hBlack.Get() ); b.hBlack = NULL; }
			else
			{
				float fS = ( flEl <= 0.75f ) ? ( 0.12f + ( flEl / 0.75f ) * 0.36f ) : ( 0.48f - ( ( flEl - 0.75f ) / 0.40f ) * 0.32f );
				int iA = ( flEl <= 0.75f ) ? (int)( 40.0f + ( flEl / 0.75f ) * 190.0f ) : clamp( (int)( 230.0f * ( 1.0f - ( flEl - 0.75f ) / 0.40f ) ), 1, 230 );
				CSprite *p = static_cast<CSprite*>( b.hBlack.Get() );
				p->SetAbsOrigin( vecBelly ); p->SetScale( fS );
				p->SetTransparency( kRenderTransTexture, 4, 8, 22, iA, kRenderFxNone ); p->SetBrightness( iA );
			}
		}
		if ( flEl >= 0.85f )
		{
			float f = clamp( ( flEl - 0.85f ) / ( GS_BELLY_CHARGE_TIME - 0.85f ), 0.0f, 1.0f );
			Vector vecAimDir = b.vecAimPos - vecBelly;
			if ( vecAimDir.z > -30.0f || vecAimDir.LengthSqr() < 100.0f ) vecAimDir = Vector( 0, 0, -1 );
			else vecAimDir.NormalizeInPlace();
			trace_t trG;
			UTIL_TraceLine( vecBelly, vecBelly + vecAimDir * 2400.0f, MASK_SHOT, pGunship, COLLISION_GROUP_NONE, &trG );

			if ( !b.bBlueStarted )
			{
				b.bBlueStarted = true;
				CSprite *pH = CSprite::SpriteCreate( "sprites/glow01.vmt", vecBelly, false );
				if ( pH ) { pH->SetMoveType( MOVETYPE_NONE ); pH->AddEFlags( EFL_FORCE_CHECK_TRANSMIT ); pH->SetTransparency( kRenderTransAdd, 45, 130, 255, 160, kRenderFxNoDissipation ); pH->SetBrightness( 160 ); pH->SetScale( 1.1f ); b.hHalo = pH; }
				CSprite *pMz = CSprite::SpriteCreate( "effects/strider_muzzle.vmt", vecBelly, false );
				if ( pMz ) { pMz->SetMoveType( MOVETYPE_NONE ); pMz->AddEFlags( EFL_FORCE_CHECK_TRANSMIT ); pMz->SetTransparency( kRenderTransAdd, 130, 200, 255, 255, kRenderFxNoDissipation ); pMz->SetBrightness( 255 ); pMz->SetScale( 0.30f ); b.hMuzzle = pMz; }
				CBeam *pG = CBeam::BeamCreate( "sprites/laserbeam.vmt", 0.6f );
				if ( pG ) { pG->PointsInit( vecBelly, trG.endpos ); pG->SetColor( 120, 210, 255 ); pG->SetBrightness( 210 ); pG->SetNoise( 0.0f ); pG->SetEndWidth( 0.8f ); b.hGuideBeam = pG; }
			}
			if ( b.hHalo.Get() ) { CSprite *p = static_cast<CSprite*>( b.hHalo.Get() ); p->SetAbsOrigin( vecBelly ); p->SetScale( 1.1f + f * 2.4f ); p->SetBrightness( (int)( 160.0f + f * 95.0f ) ); }
			if ( b.hMuzzle.Get() ) { CSprite *p = static_cast<CSprite*>( b.hMuzzle.Get() ); p->SetAbsOrigin( vecBelly ); p->SetScale( 0.30f + f * 0.65f ); }
			if ( b.hGuideBeam.Get() ) { CBeam *pG = static_cast<CBeam*>( b.hGuideBeam.Get() ); pG->SetStartPos( vecBelly ); pG->SetEndPos( trG.endpos ); pG->SetWidth( 0.6f + f * 0.8f ); pG->SetEndWidth( 0.8f + f * 1.1f ); }
		}
		if ( flEl >= GS_BELLY_CHARGE_TIME )
		{
			SC_FireGunshipBellyCannon( pGunship, pPlayer, i );
		}
	}
}

static void SC_UpdateGunshipBellyAI( CBasePlayer *pPlayer )
{
	if ( !pPlayer ) return;
	float flNow = gpGlobals->curtime;

	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		if ( g_SCSummons[i].iType != 3 ) continue;
		CBaseEntity *pGunship = g_SCSummons[i].hEnt.Get();
		CAI_BaseNPC *pNpc = ( pGunship && pGunship->IsAlive() ) ? pGunship->MyNPCPointer() : NULL;
		if ( !pNpc ) continue;

		SCGunshipBelly_t &b = g_SCBelly[i];
		if ( b.iState == GS_BELLY_CHARGING ) continue;

		Vector vecGsPos = pGunship->GetAbsOrigin();
		Vector vecBelly = SC_GetGunshipBellyPos( pGunship );

		// Se ja esta avancando para ficar em cima do alvo
		if ( b.iState == GS_BELLY_ADVANCING )
		{
			CBaseEntity *pTgt = b.hTarget.Get();
			if ( !SC_IsTargetStillAlive( pTgt ) || ( flNow - b.flStateStart ) > 6.5f )
			{
				SC_StopBellyEffects( i, false );
				b.flCooldownEnd = flNow + 3.0f;
				SC_SendEntityInputStr( pGunship, pPlayer, "SetTrack", s_szSCGsTrackNames[g_SCSummons[i].iTrackIdx % SC_NUM_GS_TRACKS] );
				continue;
			}

			Vector vecTgt = pTgt->WorldSpaceCenter();
			Vector vecHover = SC_ComputeGunshipHoverPos( pGunship, pTgt );
			if ( g_hSCGunshipDiveTrack.Get() )
				g_hSCGunshipDiveTrack.Get()->SetAbsOrigin( vecHover );

			Vector vecDelta = vecTgt - vecGsPos;
			float flDist2D = vecDelta.Length2D();
			float flDz = vecGsPos.z - vecTgt.z;

			if ( flDist2D < 230.0f && flDz > 55.0f && flDz < 1350.0f )
			{
				trace_t trLos;
				UTIL_TraceLine( vecBelly, vecTgt, MASK_SOLID_BRUSHONLY, pGunship, COLLISION_GROUP_NONE, &trLos );
				if ( trLos.fraction >= 0.92f )
				{
					SC_StartGunshipBellyCharge( pGunship, pPlayer, i, pTgt );
					continue;
				}
			}

			// Assistencia de voo suave para garantir que o Gunship avance sobre o alvo
			Vector vecToHover = vecHover - vecGsPos;
			float flHoverDist = vecToHover.Length();
			if ( flHoverDist > 85.0f )
			{
				trace_t trPath;
				UTIL_TraceLine( vecGsPos, vecHover, MASK_SOLID_BRUSHONLY, pGunship, COLLISION_GROUP_NONE, &trPath );
				if ( trPath.fraction > 0.45f )
				{
					vecToHover.NormalizeInPlace();
					Vector vecVel = pGunship->GetAbsVelocity();
					float flAlong = DotProduct( vecVel, vecToHover );
					if ( flAlong < 300.0f )
						pGunship->ApplyAbsVelocityImpulse( vecToHover * clamp( 300.0f - flAlong, 45.0f, 150.0f ) );
				}
			}
			continue;
		}

		// Estado IDLE: se ja houver inimigo EMBAIXO, dispara Belly Cannon imediatamente
		if ( flNow < b.flCooldownEnd ) continue;

		CBaseEntity *pUnderTarget = NULL;
		float flBestUnderD2 = 275.0f * 275.0f;
		CBaseEntity *pAdvanceTarget = NULL;
		float flBestAdvD2 = 1350.0f * 1350.0f;

		CBaseEntity *pOrderTgt = g_hSCOrderTarget.Get();
		CBaseEntity *pCurEnemy = pNpc->GetEnemy();

		for ( CBaseEntity *pEnt = gEntList.FirstEnt(); pEnt != NULL; pEnt = gEntList.NextEnt( pEnt ) )
		{
			if ( !SC_IsHostileToPlayer( pPlayer, pEnt ) ) continue;
			Vector vecEnPos = pEnt->WorldSpaceCenter();
			Vector vecDiff = vecEnPos - vecGsPos;
			float flD2 = vecDiff.x * vecDiff.x + vecDiff.y * vecDiff.y;
			float flDz = vecGsPos.z - vecEnPos.z;

			if ( flD2 < flBestUnderD2 && flDz > 45.0f && flDz < 1450.0f )
			{
				trace_t trDown;
				UTIL_TraceLine( vecBelly, vecEnPos, MASK_SOLID_BRUSHONLY, pGunship, COLLISION_GROUP_NONE, &trDown );
				if ( trDown.fraction >= 0.90f || trDown.m_pEnt == pEnt )
				{
					flBestUnderD2 = flD2;
					pUnderTarget = pEnt;
				}
			}

			if ( flD2 < flBestAdvD2 && flDz > -240.0f && flDz < 1400.0f )
			{
				// Verifica se ha teto livre acima do alvo para o Gunship pairar
				trace_t trHead;
				UTIL_TraceLine( vecEnPos + Vector( 0, 0, 32.0f ), vecEnPos + Vector( 0, 0, 220.0f ), MASK_SOLID_BRUSHONLY, pEnt, COLLISION_GROUP_NONE, &trHead );
				if ( trHead.fraction >= 0.68f )
				{
					float flScore = flD2;
					if ( pEnt == pOrderTgt ) flScore *= 0.22f;
					else if ( SC_IsHeavyTarget( pEnt ) ) flScore *= 0.35f;
					else if ( pEnt == pCurEnemy ) flScore *= 0.55f;
					if ( flScore < flBestAdvD2 )
					{
						flBestAdvD2 = flScore;
						pAdvanceTarget = pEnt;
					}
				}
			}
		}

		if ( pUnderTarget )
		{
			SC_StartGunshipBellyCharge( pGunship, pPlayer, i, pUnderTarget );
		}
		else if ( pAdvanceTarget && g_hSCGunshipDiveTrack.Get() )
		{
			b.iState = GS_BELLY_ADVANCING;
			b.hTarget = pAdvanceTarget;
			b.vecAimPos = pAdvanceTarget->WorldSpaceCenter();
			b.flStateStart = flNow;
			g_hSCGunshipDiveTrack.Get()->SetAbsOrigin( SC_ComputeGunshipHoverPos( pGunship, pAdvanceTarget ) );
			SC_SendEntityInputStr( pGunship, pPlayer, "SetTrack", "sc_gs_pt_dive" );
		}
	}
}

static Vector SC_FindGroundSpawnPos( CBasePlayer *pPlayer, float flForward, float flRight, float flExtraZ )
{
	Vector vecFwd, vecRight, vecUp; pPlayer->EyeVectors( &vecFwd, &vecRight, &vecUp );
	vecFwd.z = 0.0f; if ( vecFwd.LengthSqr() < 0.01f ) vecFwd = Vector( 1, 0, 0 ); else vecFwd.NormalizeInPlace();
	vecRight.z = 0.0f; vecRight.NormalizeInPlace();
	Vector vecStart = pPlayer->GetAbsOrigin() + Vector( 0, 0, 48.0f );
	trace_t trH, trD;
	UTIL_TraceLine( vecStart, vecStart + ( vecFwd * flForward ) + ( vecRight * flRight ), MASK_NPCSOLID_BRUSHONLY, pPlayer, COLLISION_GROUP_NONE, &trH );
	Vector vecSpot = trH.endpos - ( trH.fraction < 1.0f ? vecFwd * 32.0f : vec3_origin );
	UTIL_TraceLine( vecSpot, vecSpot - Vector( 0, 0, 256.0f ), MASK_NPCSOLID_BRUSHONLY, pPlayer, COLLISION_GROUP_NONE, &trD );
	Vector vecFloor = trD.endpos + Vector( 0, 0, 12.0f + flExtraZ );
	if ( flExtraZ > 24.0f ) { trace_t trC; UTIL_TraceLine( trD.endpos + Vector( 0, 0, 24.0f ), vecFloor, MASK_NPCSOLID_BRUSHONLY, pPlayer, COLLISION_GROUP_NONE, &trC ); if ( trC.fraction < 1.0f ) vecFloor = trC.endpos - Vector( 0, 0, 40.0f ); }
	return vecFloor;
}

static Vector SC_FindClearFollowSpot( CBaseEntity *pIgnore, const Vector &vecAnchor, const Vector &vecFwdFlat, const Vector &vecRightFlat, int iSlotIdx, bool bBehind )
{
	float flSideSign = ( iSlotIdx % 2 == 0 ) ? -1.0f : 1.0f;
	float flBack = bBehind ? -82.0f : 0.0f;
	Vector candidates[4] = {
		vecAnchor + ( vecFwdFlat * flBack ) + ( vecRightFlat * ( 66.0f * flSideSign ) ),
		vecAnchor + ( vecFwdFlat * flBack ) - ( vecRightFlat * ( 66.0f * flSideSign ) ),
		vecAnchor + ( vecFwdFlat * ( flBack - 24.0f ) ),
		vecAnchor
	};

	Vector hullMin( -16.0f, -16.0f, 8.0f ), hullMax( 16.0f, 16.0f, 68.0f );
	Vector vecStart = vecAnchor + Vector( 0, 0, 12.0f );

	for ( int c = 0; c < 4; c++ )
	{
		trace_t tr;
		UTIL_TraceHull( vecStart, candidates[c] + Vector( 0, 0, 12.0f ), hullMin, hullMax, MASK_NPCSOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &tr );
		if ( tr.fraction >= 0.85f || c == 3 )
		{
			trace_t trFloor;
			UTIL_TraceLine( tr.endpos + Vector( 0, 0, 16.0f ), tr.endpos - Vector( 0, 0, 192.0f ), MASK_NPCSOLID_BRUSHONLY, pIgnore, COLLISION_GROUP_NONE, &trFloor );
			if ( trFloor.fraction < 1.0f )
				return trFloor.endpos + Vector( 0, 0, 4.0f );
			return tr.endpos;
		}
	}
	return vecAnchor;
}

static void SC_UpdatePlayerYield( CBasePlayer *pPlayer )
{
	if ( !pPlayer || !pPlayer->IsAlive() ) return;

	Vector vecPlPos = pPlayer->GetAbsOrigin();
	Vector vecPlVel = pPlayer->GetAbsVelocity();
	vecPlVel.z = 0.0f;
	float flPlSpeed2D = vecPlVel.Length2D();

	Vector vecFwd, vecRight, vecUp;
	pPlayer->EyeVectors( &vecFwd, &vecRight, &vecUp );
	vecFwd.z = 0.0f; if ( vecFwd.LengthSqr() < 0.01f ) vecFwd = Vector( 1, 0, 0 ); else vecFwd.NormalizeInPlace();

	Vector vecPushDir = ( flPlSpeed2D > 20.0f ) ? vecPlVel : vecFwd;
	vecPushDir.NormalizeInPlace();
	Vector vecSide( -vecPushDir.y, vecPushDir.x, 0.0f );

	Vector hullMin( -16.0f, -16.0f, 8.0f ), hullMax( 16.0f, 16.0f, 68.0f );

	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		if ( g_SCSummons[i].iType != 1 ) continue;
		CBaseEntity *pEnt = g_SCSummons[i].hEnt.Get();
		CAI_BaseNPC *pNPC = ( pEnt && pEnt->IsAlive() ) ? pEnt->MyNPCPointer() : NULL;
		if ( !pNPC ) continue;

		Vector vecDelta = pNPC->GetAbsOrigin() - vecPlPos;
		if ( fabsf( vecDelta.z ) > 58.0f ) continue;
		Vector vecToNpc2D( vecDelta.x, vecDelta.y, 0.0f );
		float flDist2D = vecToNpc2D.NormalizeInPlace();
		bool bTouching = ( flDist2D < 44.0f );
		bool bWalkingInto = ( flDist2D < 64.0f && flPlSpeed2D > 40.0f && DotProduct( vecPushDir, vecToNpc2D ) > 0.45f );

		if ( ( bTouching || bWalkingInto ) && gpGlobals->curtime >= g_SCSummons[i].flNextYieldTime )
		{
			g_SCSummons[i].flNextYieldTime = gpGlobals->curtime + 0.55f;

			float flPrefSide = ( DotProduct( vecDelta, vecSide ) >= 0.0f ) ? 1.0f : -1.0f;
			Vector dirs[4] = {
				vecSide * flPrefSide + vecPushDir * 0.45f,
				vecSide * -flPrefSide + vecPushDir * 0.45f,
				vecPushDir,
				vecDelta
			};

			Vector vecBestGoal = pNPC->GetAbsOrigin();
			float flBestFrac = -1.0f;
			Vector vecStart = pNPC->GetAbsOrigin() + Vector( 0, 0, 12.0f );

			for ( int d = 0; d < 4; d++ )
			{
				Vector vDir = dirs[d]; vDir.z = 0.0f;
				if ( vDir.NormalizeInPlace() < 0.01f ) continue;

				trace_t tr;
				UTIL_TraceHull( vecStart, vecStart + ( vDir * 115.0f ), hullMin, hullMax, MASK_NPCSOLID_BRUSHONLY, pNPC, COLLISION_GROUP_NONE, &tr );
				if ( tr.fraction > flBestFrac )
				{
					flBestFrac = tr.fraction;
					trace_t trF;
					UTIL_TraceLine( tr.endpos + Vector( 0, 0, 16.0f ), tr.endpos - Vector( 0, 0, 128.0f ), MASK_NPCSOLID_BRUSHONLY, pNPC, COLLISION_GROUP_NONE, &trF );
					vecBestGoal = ( trF.fraction < 1.0f ) ? ( trF.endpos + Vector( 0, 0, 4.0f ) ) : tr.endpos;
					if ( flBestFrac >= 0.90f ) break;
				}
			}

			if ( flBestFrac > 0.25f )
			{
				static_cast<CSCNpcMoveHelper*>( pNPC )->SC_ForceGoTo( vecBestGoal );
				g_SCSummons[i].vecLastGoal = vecBestGoal;
				g_SCSummons[i].flNextMoveTime = gpGlobals->curtime + 0.9f;
			}

			if ( flDist2D < 44.0f )
			{
				Vector vAway = vecDelta; vAway.z = 0.0f;
				if ( vAway.NormalizeInPlace() < 0.01f ) vAway = vecPushDir;
				pNPC->ApplyAbsVelocityImpulse( vAway * 95.0f );
			}
		}
	}
}

static void SC_RecalcSummonSlots( void )
{
	int nElites = 0, nStriders = 0, nGunships = 0, nManhacks = 0;
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		CBaseEntity *pEnt = g_SCSummons[i].hEnt.Get();
		if ( !pEnt || !pEnt->IsAlive() )
		{
			if ( g_SCSummons[i].iType == 3 ) SC_StopBellyEffects( i, true );
			g_SCSummons[i].hEnt = NULL;
			g_SCSummons[i].iType = 0;
			continue;
		}
		if ( g_SCSummons[i].iType == 1 )      nElites++;
		else if ( g_SCSummons[i].iType == 2 ) nStriders++;
		else if ( g_SCSummons[i].iType == 3 ) nGunships++;
		else if ( g_SCSummons[i].iType == 4 ) nManhacks++;
	}
	int iSlots = ( ( nElites + 1 ) / 2 ) + nStriders + nGunships + ( ( nManhacks + 3 ) / 4 );
	if ( iSlots > SC_MAX_SUMMON_SLOTS ) iSlots = SC_MAX_SUMMON_SLOTS;
	g_iSCSummonSlotsUsed = iSlots;
	mod_sc_summon_count.SetValue( iSlots );
	if ( nStriders == 0 ) SC_RemoveStriderTracks();
	if ( nGunships == 0 ) SC_RemoveGunshipTracks();
}

static void SC_SyncSummonRelations( CBasePlayer *pPlayer )
{
	if ( !pPlayer ) return;
	SC_RecalcSummonSlots();
	bool bHasAlive = false;
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		CBaseEntity *pEnt = g_SCSummons[i].hEnt.Get(); CAI_BaseNPC *pSum = pEnt ? pEnt->MyNPCPointer() : NULL;
		if ( !pSum || !pSum->IsAlive() ) continue;
		bHasAlive = true;
		SC_ApplySummonClassRelations( pSum, pPlayer );
		for ( int j = 0; j < SC_MAX_SUMMON_ENTS; j++ ) { CBaseEntity *pO = g_SCSummons[j].hEnt.Get(); if ( pO && pO != pEnt && pO->IsAlive() ) pSum->AddEntityRelationship( pO, D_LI, 99 ); }
	}
	if ( !bHasAlive ) return;

	CBaseEntity *pOrderTarget = g_hSCOrderTarget.Get();
	if ( pOrderTarget && !SC_IsTargetStillAlive( pOrderTarget ) ) { g_hSCOrderTarget = NULL; pOrderTarget = NULL; }

	CBaseEntity *bestVisNpc[SC_MAX_SUMMON_ENTS];
	float bestVisNpcD2[SC_MAX_SUMMON_ENTS];
	CBaseEntity *bestVisVeh[SC_MAX_SUMMON_ENTS];
	float bestVisVehD2[SC_MAX_SUMMON_ENTS];
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		float flMaxR = ( g_SCSummons[i].iType == 2 || g_SCSummons[i].iType == 3 ) ? 3600.0f : 2200.0f;
		bestVisNpc[i] = NULL; bestVisNpcD2[i] = flMaxR * flMaxR;
		bestVisVeh[i] = NULL; bestVisVehD2[i] = ( 2800.0f * 2800.0f );
	}

	for ( CBaseEntity *pEnt = gEntList.FirstEnt(); pEnt != NULL; pEnt = gEntList.NextEnt( pEnt ) )
	{
		if ( !pEnt || pEnt == pPlayer || SC_IsSummonEntity( pEnt ) ) continue;

		CAI_BaseNPC *pOther = pEnt->MyNPCPointer();
		bool bIsVehTank = ( !pOther ) && SC_IsEnemyVehicleOrTank( pEnt );
		if ( !pOther && !bIsVehTank ) continue;
		if ( !SC_IsTargetStillAlive( pEnt ) ) continue;

		if ( pOther && FClassnameIs( pEnt, "npc_apcdriver" ) )
		{
			for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
			{
				CBaseEntity *pSE = g_SCSummons[i].hEnt.Get(); CAI_BaseNPC *pSum = pSE ? pSE->MyNPCPointer() : NULL;
				if ( pSum && pSum->IsAlive() )
				{
					pSum->AddEntityRelationship( pOther, D_NU, 99 );
					if ( pSum->GetEnemy() == pOther ) pSum->SetEnemy( NULL );
				}
			}
			continue;
		}

		bool bHostile = SC_IsHostileToPlayer( pPlayer, pEnt );
		Vector vecTargetPos = pEnt->WorldSpaceCenter();

		for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
		{
			CBaseEntity *pSE = g_SCSummons[i].hEnt.Get(); CAI_BaseNPC *pSum = pSE ? pSE->MyNPCPointer() : NULL;
			if ( !pSum || !pSum->IsAlive() ) continue;
			if ( bHostile )
			{
				pSum->AddEntityRelationship( pEnt, D_HT, 99 );
				if ( pOther ) pOther->AddEntityRelationship( pSum, D_HT, 85 );

				float flMaxR = ( g_SCSummons[i].iType == 2 || g_SCSummons[i].iType == 3 ) ? 3600.0f : 2200.0f;
				float flD2 = ( pSum->GetAbsOrigin() - vecTargetPos ).LengthSqr();
				if ( pEnt == pOrderTarget || flD2 < ( flMaxR * flMaxR ) )
				{
					pSum->UpdateEnemyMemory( pEnt, vecTargetPos );
					if ( pOther )
					{
						if ( flD2 < bestVisNpcD2[i] && ( pSum->FVisible( pOther ) || SC_CanSummonSeeTarget( pSum, pOther ) ) )
						{
							bestVisNpcD2[i] = flD2;
							bestVisNpc[i] = pOther;
						}
					}
					else if ( bIsVehTank && flD2 < bestVisVehD2[i] && SC_CanSummonSeeTarget( pSum, pEnt ) )
					{
						bestVisVehD2[i] = flD2;
						bestVisVeh[i] = pEnt;
					}
				}
			}
			else if ( pOther )
			{
				pSum->AddEntityRelationship( pOther, D_NU, 99 ); pOther->AddEntityRelationship( pSum, D_NU, 99 );
				if ( pOther->GetEnemy() == pSum ) pOther->SetEnemy( NULL );
				if ( pSum->GetEnemy() == pOther ) pSum->SetEnemy( NULL );
			}
		}
	}

	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		CBaseEntity *pSE = g_SCSummons[i].hEnt.Get(); CAI_BaseNPC *pSum = pSE ? pSE->MyNPCPointer() : NULL;
		if ( !pSum || !pSum->IsAlive() ) continue;
		CBaseEntity *pCurEn = pSum->GetEnemy();
		if ( pCurEn && ( !SC_IsTargetStillAlive( pCurEn ) || pCurEn == pSE || pCurEn == pPlayer ) )
		{
			pSum->SetEnemy( NULL );
			pCurEn = NULL;
		}

		CBaseEntity *pBestVis = bestVisNpc[i] ? bestVisNpc[i] : bestVisVeh[i];

		if ( pOrderTarget )
		{
			CBaseEntity *pDesired = ( SC_CanSummonSeeTarget( pSum, pOrderTarget ) || !pBestVis ) ? pOrderTarget : pBestVis;
			if ( pCurEn != pDesired )
			{
				pSum->SetEnemy( pDesired );
				pSum->UpdateEnemyMemory( pDesired, pDesired->WorldSpaceCenter() );
				pCurEn = pDesired;
			}
		}
		else if ( pBestVis )
		{
			if ( !pCurEn || ( pCurEn != pBestVis && !SC_CanSummonSeeTarget( pSum, pCurEn ) ) )
			{
				pSum->SetEnemy( pBestVis );
				pSum->UpdateEnemyMemory( pBestVis, pBestVis->WorldSpaceCenter() );
				pCurEn = pBestVis;
			}
		}

		// Se o Strider estiver mirando um alvo pesado (APC/Helicoptero/Strider/Gunship) com nome no mapa, usa o Warp Cannon nativo
		if ( g_SCSummons[i].iType == 2 && pCurEn && SC_IsHeavyTarget( pCurEn ) && SC_CanSummonSeeTarget( pSum, pCurEn ) )
		{
			const char *szTgtName = STRING( pCurEn->GetEntityName() );
			if ( szTgtName && szTgtName[0] && gpGlobals->curtime >= g_SCSummons[i].flNextYieldTime )
			{
				g_SCSummons[i].flNextYieldTime = gpGlobals->curtime + 8.0f;
				SC_SendEntityInputStr( pSE, pPlayer, "SetCannonTarget", szTgtName );
			}
		}
	}
}

static void SC_UpdateManhackSteering( CBasePlayer *pPlayer )
{
	if ( !pPlayer ) return;
	Vector vecAnchor = g_bSCHasOrder ? g_vecSCOrderPos : pPlayer->GetAbsOrigin();
	float flMinDist = g_bSCHasOrder ? 130.0f : 185.0f;

	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		if ( g_SCSummons[i].iType != 4 ) continue;
		CBaseEntity *pEnt = g_SCSummons[i].hEnt.Get();
		CAI_BaseNPC *pNPC = ( pEnt && pEnt->IsAlive() ) ? pEnt->MyNPCPointer() : NULL;
		if ( !pNPC ) continue;

		CBaseEntity *pEnemy = pNPC->GetEnemy();
		if ( pEnemy && ( !pEnemy->IsAlive() || ( pEnemy->GetAbsOrigin() - vecAnchor ).Length() > 1200.0f ) )
		{
			pNPC->SetEnemy( NULL );
			pEnemy = NULL;
		}

		float flDist = ( pNPC->GetAbsOrigin() - vecAnchor ).Length();
		if ( ( !pEnemy && flDist > flMinDist ) || flDist > 520.0f )
		{
			Vector vecTarget = vecAnchor + Vector( 0, 0, 74.0f );
			Vector vecDir = vecTarget - pNPC->GetAbsOrigin();
			if ( vecDir.NormalizeInPlace() > 1.0f )
			{
				float flBoost = ( flDist > 420.0f ) ? 240.0f : 165.0f;
				pNPC->ApplyAbsVelocityImpulse( vecDir * flBoost );
			}
		}
	}
}

static void SC_UpdateSummonFollow( CBasePlayer *pPlayer, bool bImmediateOrder = false )
{
	if ( !pPlayer ) return;
	if ( g_bSCHasOrder && g_hSCOrderTarget.Get() && SC_IsTargetStillAlive( g_hSCOrderTarget.Get() ) ) g_vecSCOrderPos = g_hSCOrderTarget.Get()->WorldSpaceCenter();
	Vector vecAnchor = g_bSCHasOrder ? g_vecSCOrderPos : pPlayer->GetAbsOrigin();

	bool bHasGunship = false, bHasStrider = false;
	Vector vecGsCenter = vecAnchor, vecStCenter = vecAnchor;
	Vector vecFwd, vecRight, vecUp; pPlayer->EyeVectors( &vecFwd, &vecRight, &vecUp );
	vecFwd.z = 0.0f; if ( vecFwd.LengthSqr() < 0.01f ) vecFwd = Vector( 1, 0, 0 ); else vecFwd.NormalizeInPlace();
	vecRight.z = 0.0f; if ( vecRight.LengthSqr() < 0.01f ) vecRight = Vector( 0, 1, 0 ); else vecRight.NormalizeInPlace();

	int iEliteIdx = 0;
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		CBaseEntity *pEnt = g_SCSummons[i].hEnt.Get(); CAI_BaseNPC *pNPC = ( pEnt && pEnt->IsAlive() ) ? pEnt->MyNPCPointer() : NULL;
		if ( !pNPC ) continue;

		CBaseEntity *pEn = pNPC->GetEnemy();
		if ( pEn )
		{
			float flKeepR = ( g_SCSummons[i].iType == 2 || g_SCSummons[i].iType == 3 ) ? 4400.0f : 2500.0f;
			bool bClearEnemy = !SC_IsTargetStillAlive( pEn ) || ( pEn->WorldSpaceCenter() - pNPC->GetAbsOrigin() ).Length() > flKeepR;
			if ( bImmediateOrder && !g_bSCHasOrder && ( pEn->WorldSpaceCenter() - pPlayer->GetAbsOrigin() ).Length() > 450.0f )
				bClearEnemy = true;
			if ( bClearEnemy )
			{
				pNPC->SetEnemy( NULL );
				pEn = NULL;
			}
		}

		float flDist = ( pNPC->GetAbsOrigin() - vecAnchor ).Length();

		if ( g_SCSummons[i].iType == 1 )
		{
			bool bHasOrderTarget = g_bSCHasOrder && g_hSCOrderTarget.Get() && g_hSCOrderTarget.Get()->IsAlive();
			bool bRecallNow = bImmediateOrder && !g_bSCHasOrder;
			bool bVisibleEnemy = ( pEn != NULL && pEn->IsAlive() && ( pEn->GetAbsOrigin() - pNPC->GetAbsOrigin() ).Length() < 1800.0f && pNPC->FVisible( pEn ) );
			bool bInAttackSched = static_cast<CSCNpcMoveHelper*>( pNPC )->SC_IsInAttackSchedule();

			float flMinDist = g_bSCHasOrder ? 115.0f : 175.0f;
			float flMaxDist = g_bSCHasOrder ? ( bHasOrderTarget ? 900.0f : 420.0f ) : 620.0f;

			float flMoved = ( pNPC->GetAbsOrigin() - g_SCSummons[i].vecLastPos ).Length2D();
			g_SCSummons[i].vecLastPos = pNPC->GetAbsOrigin();

			bool bAllowCombatHold = bVisibleEnemy && !bRecallNow && ( bHasOrderTarget || ( !g_bSCHasOrder && flDist < 900.0f ) );
			bool bNeedsMove = !bAllowCombatHold && ( bImmediateOrder || ( !pEn && flDist > flMinDist ) || ( flDist > flMaxDist ) );
			if ( bNeedsMove )
			{
				if ( !bImmediateOrder && flMoved < 10.0f && flDist > 220.0f )
					g_SCSummons[i].flStuckTime += 0.45f;
				else
					g_SCSummons[i].flStuckTime = 0.0f;

				if ( !g_bSCHasOrder && g_SCSummons[i].flStuckTime >= 4.0f && flDist > 760.0f )
				{
					Vector vecToNpc = pNPC->GetAbsOrigin() - pPlayer->GetAbsOrigin();
					vecToNpc.z = 0.0f; vecToNpc.NormalizeInPlace();
					if ( DotProduct( vecFwd, vecToNpc ) < 0.25f )
					{
						Vector vecCatch = SC_FindClearFollowSpot( pPlayer, vecAnchor, vecFwd, vecRight, iEliteIdx, true );
						pNPC->Teleport( &vecCatch, NULL, &vec3_origin );
						g_SCSummons[i].flStuckTime = 0.0f;
						g_SCSummons[i].vecLastPos = vecCatch;
						g_SCSummons[i].vecLastGoal = vecCatch;
						iEliteIdx++;
						continue;
					}
				}

				bool bNotMoving = ( pNPC->GetAbsVelocity().Length2D() < 15.0f );
				bool bAnchorShifted = ( vecAnchor - g_SCSummons[i].vecLastGoal ).Length() > 110.0f;
				bool bCooldownReady = ( gpGlobals->curtime >= g_SCSummons[i].flNextMoveTime );

				if ( bImmediateOrder || ( bCooldownReady && !bInAttackSched && ( bNotMoving || bAnchorShifted ) ) )
				{
					Vector vecGoal = ( g_SCSummons[i].flStuckTime >= 2.0f )
						? SC_FindClearFollowSpot( pPlayer, vecAnchor, vecFwd, vecRight, 3, false )
						: SC_FindClearFollowSpot( pPlayer, vecAnchor, vecFwd, vecRight, iEliteIdx, !g_bSCHasOrder );

					static_cast<CSCNpcMoveHelper*>( pNPC )->SC_ForceGoTo( vecGoal );
					g_SCSummons[i].vecLastGoal = vecGoal;
					g_SCSummons[i].flNextMoveTime = gpGlobals->curtime + ( g_SCSummons[i].flStuckTime >= 1.8f ? 3.0f : 1.65f );
				}
			}
			else
			{
				g_SCSummons[i].flStuckTime = 0.0f;
			}
			iEliteIdx++;
		}
		else if ( g_SCSummons[i].iType == 2 )
		{
			bHasStrider = true;
			bool bVisCombat = ( pEn != NULL && SC_IsTargetStillAlive( pEn ) && SC_CanSummonSeeTarget( pNPC, pEn ) );
			if ( !g_bSCHasOrder && pEn && SC_IsTargetStillAlive( pEn ) )
			{
				Vector vecToEn = pEn->WorldSpaceCenter() - vecAnchor;
				if ( vecToEn.Length2D() < 2200.0f )
					vecStCenter = vecAnchor + vecToEn * 0.35f;
			}
			float flVel2D = pNPC->GetAbsVelocity().Length2D();
			float flMoved = ( pNPC->GetAbsOrigin() - g_SCSummons[i].vecLastPos ).Length2D();
			g_SCSummons[i].vecLastPos = pNPC->GetAbsOrigin();
			if ( !bVisCombat && flVel2D < 14.0f && flMoved < 10.0f ) g_SCSummons[i].flStuckTime += 0.45f;
			else g_SCSummons[i].flStuckTime = 0.0f;

			float flAnchorDist = ( pNPC->GetAbsOrigin() - vecStCenter ).Length2D();
			bool bFarFromAnchor = bVisCombat ? ( flAnchorDist > 1600.0f ) : ( flAnchorDist > 550.0f );
			bool bNeedPathKick = bImmediateOrder || ( gpGlobals->curtime >= g_SCSummons[i].flNextMoveTime && ( ( !bVisCombat && g_SCSummons[i].flStuckTime >= 3.2f ) || bFarFromAnchor ) );
			if ( bNeedPathKick )
			{
				SC_EnsureStriderTracks( pPlayer );
				g_flSCStriderPatrolYaw = atan2f( vecFwd.y, vecFwd.x );
				SC_UpdateStriderTracksAt( pPlayer, vecStCenter );
				int iNextTr = bImmediateOrder ? ( g_SCSummons[i].iTrackIdx % SC_NUM_ST_TRACKS ) : ( ( g_SCSummons[i].iTrackIdx + 1 ) % SC_NUM_ST_TRACKS );
				g_SCSummons[i].iTrackIdx = iNextTr;
				SC_SendEntityInputStr( pEnt, pPlayer, "SetTargetPath", s_szSCStTrackNames[iNextTr] );
				g_SCSummons[i].vecLastGoal = vecStCenter;
				g_SCSummons[i].flStuckTime = 0.0f;
				g_SCSummons[i].flNextMoveTime = gpGlobals->curtime + 5.0f;
			}
		}
		else if ( g_SCSummons[i].iType == 3 )
		{
			bHasGunship = true;
			bool bVisCombat = ( pEn != NULL && SC_IsTargetStillAlive( pEn ) && SC_CanSummonSeeTarget( pNPC, pEn ) );
			if ( !g_bSCHasOrder && pEn && SC_IsTargetStillAlive( pEn ) )
			{
				Vector vecToEn = pEn->WorldSpaceCenter() - vecAnchor;
				if ( vecToEn.Length2D() < 2400.0f )
					vecGsCenter = vecAnchor + vecToEn * 0.45f;
			}
			if ( g_SCBelly[i].iState == GS_BELLY_IDLE )
			{
				float flVel2D = pEnt->GetAbsVelocity().Length2D();
				if ( flVel2D < 35.0f ) g_SCSummons[i].flStuckTime += 0.45f;
				else g_SCSummons[i].flStuckTime = 0.0f;

				float flStuckLimit = bVisCombat ? 4.5f : 2.6f;
				if ( bImmediateOrder || ( g_SCSummons[i].flStuckTime >= flStuckLimit && gpGlobals->curtime >= g_SCSummons[i].flNextMoveTime ) )
				{
					SC_EnsureGunshipTracks( pPlayer );
					int iNextTr = ( g_SCSummons[i].iTrackIdx + 1 ) % SC_NUM_GS_TRACKS;
					g_SCSummons[i].iTrackIdx = iNextTr;
					SC_SendEntityInputStr( pEnt, pPlayer, "SetTrack", s_szSCGsTrackNames[iNextTr] );
					g_SCSummons[i].flStuckTime = 0.0f;
					g_SCSummons[i].flNextMoveTime = gpGlobals->curtime + ( bVisCombat ? 5.0f : 3.0f );
				}
			}
		}
		else if ( g_SCSummons[i].iType == 4 && bImmediateOrder )
		{
			Vector vecDir = ( vecAnchor + Vector( 0, 0, 75.0f ) ) - pNPC->GetAbsOrigin();
			if ( vecDir.NormalizeInPlace() > 1.0f )
				pNPC->ApplyAbsVelocityImpulse( vecDir * 340.0f );
		}
	}

	if ( bHasStrider && ( bImmediateOrder || ( vecStCenter - g_vecSCStriderCenter ).Length2D() > 170.0f ) )
	{
		SC_EnsureStriderTracks( pPlayer );
		g_flSCStriderPatrolYaw = atan2f( vecFwd.y, vecFwd.x );
		SC_UpdateStriderTracksAt( pPlayer, vecStCenter );
	}
	if ( bHasGunship && ( bImmediateOrder || ( vecGsCenter - g_vecSCGunshipCenter ).Length2D() > 180.0f ) )
	{
		SC_EnsureGunshipTracks( pPlayer );
		g_flSCGunshipOrbitYaw += 0.35f;
		SC_UpdateGunshipTracksAt( pPlayer, vecGsCenter );
	}
}

static void SC_SpawnOrderMarker( const Vector &vecPos, bool bIsHostile )
{
	int r = bIsHostile ? 255 : 0, g = bIsHostile ? 95 : 225, b = bIsHostile ? 60 : 255;
	CBeam *pB = CBeam::BeamCreate( "sprites/laserbeam.vmt", bIsHostile ? 3.5f : 2.8f );
	if ( pB ) { pB->PointsInit( vecPos, vecPos + Vector( 0, 0, bIsHostile ? 150.0f : 115.0f ) ); pB->SetColor( r, g, b ); pB->SetBrightness( 235 ); pB->SetNoise( 0.0f ); pB->SetEndWidth( 0.6f ); pB->LiveForTime( 2.0f ); }
	CSprite *pG = CSprite::SpriteCreate( "sprites/glow01.vmt", vecPos + Vector( 0, 0, 14.0f ), false );
	if ( pG ) { pG->SetTransparency( kRenderTransAdd, r, g, b, 240, kRenderFxNoDissipation ); pG->SetScale( 0.45f ); pG->Expand( 1.2f, 220.0f ); }
}

static void SC_RecallSummonsToPlayer( CBasePlayer *pPlayer )
{
	g_bSCHasOrder = false;
	g_hSCOrderTarget = NULL;
	g_flSCLastOrderTime = -10.0f;
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		if ( g_SCSummons[i].iType == 3 && g_SCBelly[i].iState == GS_BELLY_ADVANCING ) SC_StopBellyEffects( i, false );
		g_SCSummons[i].flNextMoveTime = 0.0f;
		g_SCSummons[i].flStuckTime = 0.0f;
		g_SCSummons[i].vecLastGoal = vec3_origin;
	}
	SC_UpdateSummonFollow( pPlayer, true );
	if ( pPlayer )
	{
		enginesound->PrecacheSound( "buttons/blip2.wav", true );
		pPlayer->EmitSound( "buttons/blip2.wav" );
	}
}

static void SC_DissolveAllSummons( CBasePlayer *pPlayer, bool bPlaySound )
{
	bool bAny = false; g_bSCAllowSummonDissolve = true;
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		CBaseEntity *pEnt = g_SCSummons[i].hEnt.Get();
		if ( pEnt )
		{
			bAny = true; CEffectData fx; fx.m_vOrigin = pEnt->WorldSpaceCenter(); fx.m_vNormal = Vector( 0, 0, 1 );
			DispatchEffect( "cball_explode", fx );
			__DISSOLVE_CALL__
			if ( g_SCSummons[i].iType == 2 || g_SCSummons[i].iType == 3 ) { pEnt->SetThink( &CBaseEntity::SUB_Remove ); pEnt->SetNextThink( gpGlobals->curtime + 0.35f ); }
			else
			{
				if ( pEnt->IsAlive() ) { CTakeDamageInfo dmg( pPlayer ? pPlayer : pEnt, pPlayer ? pPlayer : pEnt, 99999.0f, DMG_DISSOLVE ); pEnt->TakeDamage( dmg ); }
				if ( pEnt->IsAlive() ) { pEnt->SetThink( &CBaseEntity::SUB_Remove ); pEnt->SetNextThink( gpGlobals->curtime + 0.45f ); }
			}
		}
		SC_StopBellyEffects( i, true );
		g_SCSummons[i].hEnt = NULL; g_SCSummons[i].iType = 0;
		g_SCSummons[i].flStuckTime = 0.0f; g_SCSummons[i].flNextMoveTime = 0.0f; g_SCSummons[i].flNextYieldTime = 0.0f;
	}
	g_bSCAllowSummonDissolve = false;
	SC_RemoveStriderTracks();
	SC_RemoveGunshipTracks();
	g_iSCSummonSlotsUsed = 0; g_bSCHasOrder = false; g_hSCOrderTarget = NULL;
	mod_sc_summon_count.SetValue( 0 );
	if ( bPlaySound && pPlayer ) pPlayer->EmitSound( bAny ? "weapons/physcannon/energy_disintegrate4.wav" : "buttons/button10.wav" );
}

static void SC_RecoverRestoredSummons( CBasePlayer *pPlayer )
{
	g_bSCNeedSummonRescan = false;
	if ( !pPlayer ) return;

	bool bFoundGunship = false, bFoundStrider = false;
	bool bFoundAny = false;
	for ( CBaseEntity *pEnt = gEntList.FirstEnt(); pEnt != NULL; pEnt = gEntList.NextEnt( pEnt ) )
	{
		if ( !pEnt ) continue;
		if ( FClassnameIs( pEnt, "sc_physical_shield" ) && pEnt != g_hSCPhysicalShield.Get() )
		{
			UTIL_Remove( pEnt );
			continue;
		}
		const char *szName = STRING( pEnt->GetEntityName() );
		if ( szName && szName[0] )
		{
			for ( int t = 0; t < SC_NUM_GS_TRACKS; t++ )
				if ( !Q_stricmp( szName, s_szSCGsTrackNames[t] ) ) g_SCGunshipTracks[t] = pEnt;
			if ( !Q_stricmp( szName, "sc_gs_pt_dive" ) ) g_hSCGunshipDiveTrack = pEnt;
			for ( int t = 0; t < SC_NUM_ST_TRACKS; t++ )
				if ( !Q_stricmp( szName, s_szSCStTrackNames[t] ) ) g_SCStriderTracks[t] = pEnt;
		}
		int iType = SC_GetSummonTypeByName( pEnt );
		if ( iType <= 0 || !pEnt->IsAlive() ) continue;
		if ( !SC_IsInSummonArray( pEnt ) )
		{
			SC_AddSummonHandle( pEnt, iType );
			bFoundAny = true;
		}
		if ( iType == 2 ) bFoundStrider = true;
		if ( iType == 3 ) bFoundGunship = true;
	}

	if ( bFoundStrider ) SC_EnsureStriderTracks( pPlayer );
	if ( bFoundGunship ) SC_EnsureGunshipTracks( pPlayer );

	SC_RecalcSummonSlots();
	if ( bFoundAny || SC_HasAliveSummons() )
	{
		SC_SyncSummonRelations( pPlayer );
		SC_UpdateSummonFollow( pPlayer, true );
	}
}

static void SC_SetGlobalState( const char *szName, GLOBALESTATE state )
{
	int idx = GlobalEntity_GetIndex( szName );
	if ( idx == -1 )
		GlobalEntity_Add( szName, STRING( gpGlobals->mapname ), state );
	else
		GlobalEntity_SetState( idx, state );
}

static void SC_RemoveEliteSuitLight( void )
{
	if ( g_hSCEliteSuitLight.Get() ) { UTIL_Remove( g_hSCEliteSuitLight.Get() ); g_hSCEliteSuitLight = NULL; }
}

static void SC_UpdateEliteSuitDisplay( CBasePlayer *pPlayer )
{
	if ( mod_sc_campaign_mode.GetInt() != 2 )
	{
		SC_RemoveEliteSuitLight();
		return;
	}

	CBaseEntity *pFoundSuit = NULL;
	for ( CBaseEntity *pEnt = gEntList.FirstEnt(); pEnt != NULL; pEnt = gEntList.NextEnt( pEnt ) )
	{
		if ( !pEnt || !FClassnameIs( pEnt, "item_suit" ) ) continue;
		pFoundSuit = pEnt;

		const char *szCurMdl = STRING( pEnt->GetModelName() );
		if ( !szCurMdl || Q_stricmp( szCurMdl, "models/combine_super_soldier.mdl" ) != 0 )
		{
			SolidType_t eSolid = pEnt->GetSolid();
			int iSolidFlags = pEnt->GetSolidFlags();
			int iColGroup = pEnt->GetCollisionGroup();

			bool bOldPrec = CBaseEntity::IsPrecacheAllowed();
			CBaseEntity::SetAllowPrecache( true );
			CBaseEntity::PrecacheModel( "models/combine_super_soldier.mdl" );
			CBaseEntity::PrecacheModel( "sprites/glow01.vmt" );
			CBaseEntity::SetAllowPrecache( bOldPrec );

			pEnt->SetModel( "models/combine_super_soldier.mdl" );
			pEnt->SetSolid( eSolid );
			pEnt->SetSolidFlags( iSolidFlags );
			pEnt->SetCollisionGroup( iColGroup );
			UTIL_SetSize( pEnt, Vector( -16.0f, -16.0f, 0.0f ), Vector( 16.0f, 16.0f, 72.0f ) );

			CBaseAnimating *pAnim = pEnt->GetBaseAnimating();
			if ( pAnim )
			{
				int iSeq = pAnim->LookupSequence( "Idle_Unarmed" );
				if ( iSeq < 0 ) iSeq = pAnim->LookupSequence( "idle_subtle" );
				if ( iSeq < 0 ) iSeq = pAnim->LookupSequence( "Idle1" );
				if ( iSeq < 0 ) iSeq = pAnim->SelectWeightedSequence( ACT_IDLE );
				if ( iSeq >= 0 )
				{
					pAnim->ResetSequence( iSeq );
					pAnim->SetCycle( 0.0f );
					__SUIT_PLAYBACK_CALL__
				}
				pAnim->SetBodygroup( 0, 0 );
			}
		}
		// Marca exclusiva para o cliente aplicar o shader de olho azul-ciano somente no Traje Elite
		pEnt->SetRenderColor( 254, 255, 255 );
	}

	if ( pFoundSuit && !pFoundSuit->IsEffectActive( EF_NODRAW ) )
	{
		if ( !g_hSCEliteSuitLight.Get() )
		{
			CBaseEntity *pL = CreateEntityByName( "light_dynamic" );
			if ( pL )
			{
				pL->SetAbsOrigin( pFoundSuit->GetAbsOrigin() + Vector( 0.0f, 0.0f, 46.0f ) );
				pL->KeyValue( "_light", "35 190 255 180" );
				pL->KeyValue( "distance", "110" );
				pL->KeyValue( "brightness", "1" );
				pL->KeyValue( "style", "0" );
				DispatchSpawn( pL );
				pL->Activate();
				pL->AcceptInput( "TurnOn", pFoundSuit, pFoundSuit, variant_t(), 0 );
				g_hSCEliteSuitLight = pL;
			}
		}
		else
		{
			g_hSCEliteSuitLight.Get()->SetAbsOrigin( pFoundSuit->GetAbsOrigin() + Vector( 0.0f, 0.0f, 46.0f ) );
		}


	}
	else
	{
		SC_RemoveEliteSuitLight();
	}
}

static void SC_SyncCampaignMode( CBasePlayer *pPlayer )
{
	g_bSCCampaignSynced = true;
	if ( !pPlayer || ( gpGlobals && gpGlobals->eLoadType == MapLoad_Background ) )
	{
		mod_sc_campaign_mode.SetValue( -1 );
		mod_super_combine.SetValue( 0 );
		return;
	}

	bool bSavedCombine = ( GlobalEntity_GetState( "sc_save_combine" ) == GLOBAL_ON );
	bool bSavedNormal  = ( GlobalEntity_GetState( "sc_save_normal" ) == GLOBAL_ON );

	if ( !bSavedCombine && !bSavedNormal && SC_HasAliveSummons() )
	{
		SC_SetGlobalState( "sc_save_combine", GLOBAL_ON );
		SC_SetGlobalState( "sc_save_normal", GLOBAL_OFF );
		bSavedCombine = true;
	}

	if ( bSavedCombine )
	{
		mod_sc_campaign_mode.SetValue( 2 );
		bool bHasSuit = pPlayer->IsSuitEquipped();
		mod_super_combine.SetValue( bHasSuit ? 1 : 0 );
		g_bSCEliteSuitNotified = bHasSuit;
		if ( !bHasSuit )
		{
			mod_sc_shield.SetValue( 0 );
			mod_sc_nvg.SetValue( 0 );
			SC_RemovePhysicalShield();
		}
		SC_UpdateEliteSuitDisplay( pPlayer );
	}
	else if ( bSavedNormal )
	{
		mod_sc_campaign_mode.SetValue( 1 );
		mod_super_combine.SetValue( 0 );
		mod_sc_shield.SetValue( 0 );
		mod_sc_nvg.SetValue( 0 );
		SC_RemovePhysicalShield();
		SC_RemoveEliteSuitLight();
	}
	else
	{
		mod_sc_campaign_mode.SetValue( 0 );
		mod_super_combine.SetValue( 0 );
		mod_sc_shield.SetValue( 0 );
		mod_sc_nvg.SetValue( 0 );
		SC_RemovePhysicalShield();
	}
}

class CSCSummonServerSystem : public CAutoGameSystem
{
public:
	CSCSummonServerSystem() : CAutoGameSystem( "SCSummonServerSystem" ) {}
	virtual void LevelInitPreEntity( void )
	{
		SC_ClearTrackingArrays();
		SC_ClearEliteVMCache();
		mod_sc_summon_count.SetValue( 0 );
		mod_sc_campaign_mode.SetValue( -1 );
		mod_sc_shield.SetValue( 0 );
		if ( cvar ) { ConVar *pWfx = cvar->FindVar( "mod_warp_fx_state" ); if ( pWfx ) pWfx->SetValue( 0 ); }
		if ( gpGlobals && gpGlobals->eLoadType == MapLoad_Background )
		{
			mod_super_combine.SetValue( 0 );
			mod_sc_nvg.SetValue( 0 );
			mod_infinite_armor.SetValue( 0 );
			if ( cvar )
			{
				static const char *s_szReset[3] = { "mod_warp_cannon", "mod_infinite_ammo", "mod_infinite_ammo2" };
				for ( int i = 0; i < 3; i++ ) { ConVar *v = cvar->FindVar( s_szReset[i] ); if ( v ) v->SetValue( 0 ); }
			}
		}
	}
	virtual void OnRestore( void )
	{
		SC_ClearTrackingArrays();
		mod_sc_campaign_mode.SetValue( -1 );
	}
	virtual void LevelShutdownPreEntity( void )
	{
		g_bSCNeedSummonRescan = true;
		g_bSCCampaignSynced = false;
	}
};
static CSCSummonServerSystem g_SCSummonServerSystem;

static void SC_PostThinkUpdate( CBasePlayer *pPlayer )
{
	if ( !pPlayer ) return;

	float flNow = gpGlobals->curtime;
	if ( g_flSCLastServerTime >= 0.0f && flNow < g_flSCLastServerTime - 0.05f )
	{
		SC_ResetSummonTimers();
		g_bSCNeedSummonRescan = true;
		g_bSCCampaignSynced = false;
	}
	g_flSCLastServerTime = flNow;

	if ( g_bSCNeedSummonRescan )
		SC_RecoverRestoredSummons( pPlayer );

	if ( !g_bSCCampaignSynced )
		SC_SyncCampaignMode( pPlayer );

	int iMode = mod_sc_campaign_mode.GetInt();
	if ( iMode == 2 )
	{
		bool bHasSuit = pPlayer->IsSuitEquipped();
		if ( bHasSuit )
		{
			if ( !mod_super_combine.GetBool() )
			{
				mod_super_combine.SetValue( 1 );
				if ( !g_bSCEliteSuitNotified )
				{
					g_bSCEliteSuitNotified = true;
					if ( pPlayer->FlashlightIsOn() ) pPlayer->FlashlightTurnOff();
					enginesound->PrecacheSound( "items/suitchargeok1.wav", true );
					pPlayer->EmitSound( "items/suitchargeok1.wav" );
				}
			}
			if ( g_hSCEliteSuitLight.Get() ) SC_RemoveEliteSuitLight();
		}
		else
		{
			if ( mod_super_combine.GetBool() ) mod_super_combine.SetValue( 0 );
			if ( mod_sc_shield.GetBool() ) { mod_sc_shield.SetValue( 0 ); SC_RemovePhysicalShield(); }
			if ( mod_sc_nvg.GetBool() ) mod_sc_nvg.SetValue( 0 );
			if ( flNow >= g_flSCNextSuitCheck )
			{
				g_flSCNextSuitCheck = flNow + 0.50f;
				SC_UpdateEliteSuitDisplay( pPlayer );
			}
		}
	}
	else if ( iMode == 1 || iMode == 0 )
	{
		if ( mod_super_combine.GetBool() ) mod_super_combine.SetValue( 0 );
		if ( mod_sc_shield.GetBool() ) { mod_sc_shield.SetValue( 0 ); SC_RemovePhysicalShield(); }
		if ( mod_sc_nvg.GetBool() ) mod_sc_nvg.SetValue( 0 );
	}

	if ( g_flSCShieldLastThink <= 0.0f || flNow < g_flSCShieldLastThink || ( flNow - g_flSCShieldLastThink ) > 1.0f )
		g_flSCShieldLastThink = flNow;
	float flDt = flNow - g_flSCShieldLastThink;
	g_flSCShieldLastThink = flNow;

	if ( !pPlayer->IsAlive() )
	{
		g_flSCShieldEnergy = 100.0f;
		g_bSCShieldDepleted = false;
		mod_sc_shield_energy.SetValue( 100.0f );
		mod_sc_shield_depleted.SetValue( 0 );
	}
	else if ( !mod_sc_shield.GetBool() && g_flSCShieldEnergy < 100.0f )
	{
		g_flSCShieldEnergy += flDt * 14.0f;
		if ( g_flSCShieldEnergy >= 100.0f )
		{
			g_flSCShieldEnergy = 100.0f;
			if ( g_bSCShieldDepleted )
			{
				g_bSCShieldDepleted = false;
				mod_sc_shield_depleted.SetValue( 0 );
				if ( mod_super_combine.GetBool() )
				{
					enginesound->PrecacheSound( "items/suitchargeok1.wav", true );
					pPlayer->EmitSound( "items/suitchargeok1.wav" );
				}
			}
		}
		mod_sc_shield_energy.SetValue( g_flSCShieldEnergy );
	}

	if ( !mod_super_combine.GetBool() )
	{
		if ( g_bSCWasActive )
		{
			g_bSCWasActive = false;
			mod_sc_shield.SetValue( 0 );
			mod_sc_nvg.SetValue( 0 );
			SC_RemovePhysicalShield();
			if ( iMode == 1 ) SC_DissolveAllSummons( pPlayer, false );
		}
	}
	else
	{
		g_bSCWasActive = true;
		if ( pPlayer->FlashlightIsOn() ) pPlayer->FlashlightTurnOff();
		if ( mod_sc_shield.GetBool() )
		{
			CBaseCombatWeapon *pWep = pPlayer->GetActiveWeapon();
			if ( pWep ) pWep->ModBlockWeaponFire();
		}
		SC_UpdatePhysicalShield( pPlayer );
	}
	SC_SyncPlayerEliteViewModel( pPlayer );

	if ( mod_super_combine.GetBool() || ( iMode != 1 && SC_HasAliveSummons() ) )
	{
		SC_UpdateGunshipBellyPerFrame( pPlayer );
		if ( flNow >= g_flSCNextBellyScan )     { g_flSCNextBellyScan = flNow + 0.15f;     SC_UpdateGunshipBellyAI( pPlayer ); }
		if ( flNow >= g_flSCNextAiUpdate )      { g_flSCNextAiUpdate = flNow + 0.35f;      SC_SyncSummonRelations( pPlayer ); }
		if ( flNow >= g_flSCNextYieldUpdate )   { g_flSCNextYieldUpdate = flNow + 0.14f;   SC_UpdatePlayerYield( pPlayer ); }
		if ( flNow >= g_flSCNextManhackUpdate ) { g_flSCNextManhackUpdate = flNow + 0.25f; SC_UpdateManhackSteering( pPlayer ); }
		if ( flNow >= g_flSCNextFollowUpdate )  { g_flSCNextFollowUpdate = flNow + 0.45f;  SC_UpdateSummonFollow( pPlayer, false ); }
	}
}

static void SC_SpawnSingleUnit( CBasePlayer *pPlayer, const char *szClass, const Vector &pos, const QAngle &ang, int iType )
{
	bool bOld = CBaseEntity::IsPrecacheAllowed(); CBaseEntity::SetAllowPrecache( true );
	int iExistingSame = 0;
	for ( int k = 0; k < SC_MAX_SUMMON_ENTS; k++ )
		if ( g_SCSummons[k].hEnt.Get() && g_SCSummons[k].hEnt.Get()->IsAlive() && g_SCSummons[k].iType == iType ) iExistingSame++;

	int iStartTr = 0;
	CBaseEntity *pEnt = CreateEntityByName( szClass );
	if ( pEnt )
	{
		if ( iType == 1 )      { pEnt->KeyValue( "targetname", "sc_summon_elite" ); pEnt->KeyValue( "model", "models/combine_super_soldier.mdl" ); pEnt->KeyValue( "additionalequipment", "weapon_ar2" ); pEnt->KeyValue( "NumGrenades", "5" ); pEnt->KeyValue( "spawnflags", "8448" ); }
		else if ( iType == 2 ) { pEnt->KeyValue( "targetname", "sc_summon_strider" ); SC_EnsureStriderTracks( pPlayer ); iStartTr = ( iExistingSame * 2 ) % SC_NUM_ST_TRACKS; pEnt->KeyValue( "target", s_szSCStTrackNames[iStartTr] ); }
		else if ( iType == 3 ) { pEnt->KeyValue( "targetname", "sc_summon_gunship" ); SC_EnsureGunshipTracks( pPlayer ); iStartTr = ( iExistingSame * 3 ) % SC_NUM_GS_TRACKS; pEnt->KeyValue( "target", s_szSCGsTrackNames[iStartTr] ); }
		else if ( iType == 4 ) { pEnt->KeyValue( "targetname", "sc_summon_manhack" ); }
		pEnt->SetAbsOrigin( pos ); pEnt->SetAbsAngles( ang ); DispatchSpawn( pEnt ); pEnt->Activate();
		if ( iType == 1 ) { pEnt->SetMaxHealth( 180 ); pEnt->SetHealth( 180 ); }
		else if ( iType == 2 )
		{
			SC_SendEntityInputStr( pEnt, pPlayer, "EnableAggressiveBehavior", NULL );
			SC_SendEntityInputStr( pEnt, pPlayer, "SetTargetPath", s_szSCStTrackNames[iStartTr] );
		}
		else if ( iType == 3 )
		{
			SC_SendEntityInputStr( pEnt, pPlayer, "OmniscientOn", NULL );
			SC_SendEntityInputStr( pEnt, pPlayer, "SetTrack", s_szSCGsTrackNames[iStartTr] );
		}
		if ( pEnt->MyNPCPointer() ) SC_ApplySummonClassRelations( pEnt->MyNPCPointer(), pPlayer );
		SC_AddSummonHandle( pEnt, iType );
		for ( int k = 0; k < SC_MAX_SUMMON_ENTS; k++ )
			if ( g_SCSummons[k].hEnt.Get() == pEnt ) { g_SCSummons[k].iTrackIdx = iStartTr; break; }
		CEffectData fx; fx.m_vOrigin = pos; fx.m_vNormal = Vector( 0, 0, 1 ); DispatchEffect( "cball_explode", fx );
	}
	CBaseEntity::SetAllowPrecache( bOld );
}

static void SC_SyncPlayerEliteViewModel( CBasePlayer *pPlayer )
{
	if ( !pPlayer || !pPlayer->IsAlive() || pPlayer->IsInAVehicle() ) return;
	CBaseCombatWeapon *pWep = pPlayer->GetActiveWeapon();
	if ( !pWep ) return;
	CBaseViewModel *pVM = pPlayer->GetViewModel( 0 );
	if ( !pVM || pVM->IsEffectActive( EF_NODRAW ) ) return;

	const char *szWant = SC_ResolveEliteViewModel( pWep->GetViewModel( 0 ) );
	if ( !szWant || !szWant[0] ) return;

	const char *szCur = STRING( pVM->GetModelName() );
	if ( !szCur || Q_stricmp( szCur, szWant ) != 0 )
	{
		pVM->SetWeaponModel( szWant, pWep );
		pWep->SendWeaponAnim( ACT_VM_IDLE );
	}
}

CON_COMMAND( sc_arms_status, "Mostra quais viewmodels 3D Elite foram encontrados em models/weapons/sc_elite/" )
{
	SC_PrecacheAllEliteViewModels();
	static const char *s_szCheck[] = {
		"v_irifle", "v_smg1", "v_pistol", "v_357", "v_shotgun", "v_crossbow",
		"v_rpg", "v_grenade", "v_crowbar", "v_stunbaton", "v_physcannon",
		"v_superphyscannon", "v_bugbait", "v_hands"
	};
	Msg( "[SuperCombine] Pasta: hl2/models/weapons/sc_elite/\n" );
	int nFound = 0;
	for ( int i = 0; i < (int)( sizeof(s_szCheck) / sizeof(s_szCheck[0]) ); i++ )
	{
		char szMdl[128], szVvd[128];
		Q_snprintf( szMdl, sizeof(szMdl), "models/weapons/sc_elite/%s.mdl", s_szCheck[i] );
		Q_snprintf( szVvd, sizeof(szVvd), "models/weapons/sc_elite/%s.vvd", s_szCheck[i] );
		bool bM = filesystem && filesystem->FileExists( szMdl, "GAME" );
		bool bV = filesystem && filesystem->FileExists( szVvd, "GAME" );
		if ( bM && bV ) { Msg( "  OK: %s.mdl\n", s_szCheck[i] ); nFound++; }
		else if ( bM && !bV ) { Msg( "  FALTA .vvd: %s.vvd\n", s_szCheck[i] ); }
	}
	if ( nFound == 0 ) Msg( "  Nenhum viewmodel 3D encontrado ainda (usando fallback de cor nos bracos).\n" );
	CBasePlayer *pPl = UTIL_GetCommandClient();
	if ( !pPl ) pPl = UTIL_PlayerByIndex( 1 );
	if ( pPl && pPl->GetViewModel( 0 ) )
		Msg( "  Viewmodel ativo: %s\n", STRING( pPl->GetViewModel( 0 )->GetModelName() ) );
}

CON_COMMAND( sc_choose_mode, "Define permanentemente o modo deste save: normal ou combine" )
{
	CBasePlayer *pPlayer = UTIL_GetCommandClient();
	if ( !pPlayer ) pPlayer = UTIL_PlayerByIndex( 1 );
	if ( !pPlayer || ( gpGlobals && gpGlobals->eLoadType == MapLoad_Background ) ) return;

	if ( GlobalEntity_GetState( "sc_save_normal" ) == GLOBAL_ON || GlobalEntity_GetState( "sc_save_combine" ) == GLOBAL_ON )
	{
		pPlayer->EmitSound( "buttons/button10.wav" );
		return;
	}
	if ( args.ArgC() < 2 ) return;

	const char *szChoice = args.Arg( 1 );
	if ( !Q_stricmp( szChoice, "normal" ) )
	{
		SC_SetGlobalState( "sc_save_normal", GLOBAL_ON );
		SC_SetGlobalState( "sc_save_combine", GLOBAL_OFF );
		mod_sc_campaign_mode.SetValue( 1 );
		mod_super_combine.SetValue( 0 );
		mod_sc_shield.SetValue( 0 );
		mod_sc_nvg.SetValue( 0 );
		SC_RemovePhysicalShield();
		SC_RemoveEliteSuitLight();
		SC_SyncPlayerEliteViewModel( pPlayer );
		pPlayer->EmitSound( "UI/buttonclick.wav" );
	}
	else if ( !Q_stricmp( szChoice, "combine" ) )
	{
		SC_SetGlobalState( "sc_save_combine", GLOBAL_ON );
		SC_SetGlobalState( "sc_save_normal", GLOBAL_OFF );
		mod_sc_campaign_mode.SetValue( 2 );
		bool bHasSuit = pPlayer->IsSuitEquipped();
		mod_super_combine.SetValue( bHasSuit ? 1 : 0 );
		g_bSCEliteSuitNotified = bHasSuit;
		if ( bHasSuit && pPlayer->FlashlightIsOn() ) pPlayer->FlashlightTurnOff();
		SC_UpdateEliteSuitDisplay( pPlayer );
		SC_SyncPlayerEliteViewModel( pPlayer );
		enginesound->PrecacheSound( "items/suitchargeok1.wav", true );
		pPlayer->EmitSound( bHasSuit ? "HL2Player.FlashLightOn" : "items/suitchargeok1.wav" );
	}
}

CON_COMMAND( sc_shield, "Liga ou desliga o Escudo Combine" )
{
	CBasePlayer *pPlayer = UTIL_GetCommandClient();
	if ( !pPlayer ) pPlayer = UTIL_PlayerByIndex( 1 );
	if ( !mod_super_combine.GetBool() ) { if ( pPlayer ) pPlayer->EmitSound( "buttons/button10.wav" ); return; }

	bool bNew = !mod_sc_shield.GetBool();
	if ( bNew && ( g_bSCShieldDepleted || g_flSCShieldEnergy <= 0.5f ) )
	{
		if ( pPlayer ) pPlayer->EmitSound( "buttons/button10.wav" );
		return;
	}

	mod_sc_shield.SetValue( bNew ? 1 : 0 );
	if ( !bNew ) SC_RemovePhysicalShield();
	if ( pPlayer ) pPlayer->EmitSound( bNew ? "weapons/physcannon/physcannon_claws_open.wav" : "weapons/physcannon/physcannon_claws_close.wav" );
}

CON_COMMAND( sc_order, "Envia tropas para o local/alvo mirado; toque duplo ou mirar na tropa/perto de voce chama de volta" )
{
	CBasePlayer *pPlayer = UTIL_GetCommandClient();
	if ( !pPlayer ) pPlayer = UTIL_PlayerByIndex( 1 );
	if ( !pPlayer ) return;
	if ( mod_sc_campaign_mode.GetInt() == 1 || !mod_super_combine.GetBool() || !SC_HasAliveSummons() ) { pPlayer->EmitSound( "buttons/button10.wav" ); return; }

	bool bOld = CBaseEntity::IsPrecacheAllowed(); CBaseEntity::SetAllowPrecache( true );
	CBaseEntity::PrecacheModel( "sprites/laserbeam.vmt" ); CBaseEntity::PrecacheModel( "sprites/glow01.vmt" );
	CBaseEntity::SetAllowPrecache( bOld );

	if ( g_bSCHasOrder && ( gpGlobals->curtime - g_flSCLastOrderTime ) < 1.25f )
	{
		SC_RecallSummonsToPlayer( pPlayer );
		return;
	}

	CBaseEntity *pShieldEnt = g_hSCPhysicalShield.Get();
	int iSavedSolidFlags = 0;
	if ( pShieldEnt )
	{
		iSavedSolidFlags = pShieldEnt->GetSolidFlags();
		pShieldEnt->AddSolidFlags( FSOLID_NOT_SOLID );
	}

	Vector vecEye = pPlayer->EyePosition(), vecFwd; pPlayer->EyeVectors( &vecFwd );
	trace_t tr; UTIL_TraceLine( vecEye, vecEye + ( vecFwd * 4096.0f ), MASK_SHOT, pPlayer, COLLISION_GROUP_NONE, &tr );

	if ( pShieldEnt )
		pShieldEnt->SetSolidFlags( iSavedSolidFlags );

	if ( ( tr.m_pEnt && SC_IsSummonEntity( tr.m_pEnt ) ) || ( ( tr.endpos - pPlayer->GetAbsOrigin() ).Length() < 180.0f ) )
	{
		SC_RecallSummonsToPlayer( pPlayer );
		return;
	}

	g_flSCLastOrderTime = gpGlobals->curtime;

	if ( tr.m_pEnt && SC_IsTargetStillAlive( tr.m_pEnt ) && !SC_IsSummonEntity( tr.m_pEnt ) )
	{
		CBaseEntity *pTargetEnt = NULL;
		if ( tr.m_pEnt->MyNPCPointer() )
		{
			CAI_BaseNPC *pNpcTgt = tr.m_pEnt->MyNPCPointer();
			if ( pNpcTgt->IRelationType( pPlayer ) != D_LI )
				pTargetEnt = pNpcTgt;
		}
		else if ( SC_IsEnemyVehicleOrTank( tr.m_pEnt ) && tr.m_pEnt->GetOwnerEntity() != pPlayer )
		{
			pTargetEnt = tr.m_pEnt;
		}
		if ( pTargetEnt )
		{
			g_bSCHasOrder = true; g_hSCOrderTarget = pTargetEnt; g_vecSCOrderPos = pTargetEnt->WorldSpaceCenter();
			for ( int k = 0; k < SC_MAX_SUMMON_ENTS; k++ )
			{
				if ( g_SCSummons[k].iType == 3 && g_SCBelly[k].iState == GS_BELLY_IDLE && g_SCBelly[k].flCooldownEnd > gpGlobals->curtime + 1.0f )
					g_SCBelly[k].flCooldownEnd = gpGlobals->curtime + 1.0f;
				if ( g_SCSummons[k].iType == 2 )
					g_SCSummons[k].flNextYieldTime = 0.0f;
			}
			SC_RecordPlayerAttacker( pTargetEnt ); SC_SyncSummonRelations( pPlayer ); SC_UpdateSummonFollow( pPlayer, true );
			SC_SpawnOrderMarker( pTargetEnt->WorldSpaceCenter(), true );
			enginesound->PrecacheSound( "buttons/blip1.wav", true );
			pPlayer->EmitSound( "buttons/blip1.wav" );
			return;
		}
	}

	Vector vecSpot = tr.endpos + tr.plane.normal * 16.0f; trace_t trF;
	UTIL_TraceLine( vecSpot + Vector( 0, 0, 24.0f ), vecSpot - Vector( 0, 0, 256.0f ), MASK_NPCSOLID_BRUSHONLY, pPlayer, COLLISION_GROUP_NONE, &trF );
	Vector vecGround = ( trF.fraction < 1.0f ) ? trF.endpos : tr.endpos;
	g_bSCHasOrder = true; g_hSCOrderTarget = NULL; g_vecSCOrderPos = vecGround;
	SC_SpawnOrderMarker( vecGround, false );
	SC_UpdateSummonFollow( pPlayer, true );
	enginesound->PrecacheSound( "buttons/blip1.wav", true );
	pPlayer->EmitSound( "buttons/blip1.wav" );
}

CON_COMMAND( sc_summon, "Invoca aliados Combine" )
{
	CBasePlayer *pPlayer = UTIL_GetCommandClient();
	if ( !pPlayer ) pPlayer = UTIL_PlayerByIndex( 1 );
	if ( !pPlayer ) return;
	if ( !mod_super_combine.GetBool() || g_iSCSummonSlotsUsed >= SC_MAX_SUMMON_SLOTS ) { pPlayer->EmitSound( "buttons/button10.wav" ); return; }
	if ( args.ArgC() < 2 ) return;

	const char *szType = args.Arg( 1 ); QAngle angFace( 0.0f, pPlayer->EyeAngles().y, 0.0f );
	if ( !Q_stricmp( szType, "elite" ) )
	{
		SC_SpawnSingleUnit( pPlayer, "npc_combine_s", SC_FindGroundSpawnPos( pPlayer, 110.0f, -48.0f, 0.0f ), angFace, 1 );
		SC_SpawnSingleUnit( pPlayer, "npc_combine_s", SC_FindGroundSpawnPos( pPlayer, 110.0f,  48.0f, 0.0f ), angFace, 1 );
		g_iSCSummonSlotsUsed++;
	}
	else if ( !Q_stricmp( szType, "strider" ) ) { SC_SpawnSingleUnit( pPlayer, "npc_strider", SC_FindGroundSpawnPos( pPlayer, 260.0f, 0.0f, 180.0f ), angFace, 2 ); g_iSCSummonSlotsUsed++; }
	else if ( !Q_stricmp( szType, "gunship" ) ) { SC_SpawnSingleUnit( pPlayer, "npc_combinegunship", SC_FindGroundSpawnPos( pPlayer, 220.0f, 0.0f, 260.0f ), angFace, 3 ); g_iSCSummonSlotsUsed++; }
	else if ( !Q_stricmp( szType, "manhacks" ) )
	{
		const float offsets[4] = { -75.0f, -25.0f, 25.0f, 75.0f };
		for ( int i = 0; i < 4; i++ ) SC_SpawnSingleUnit( pPlayer, "npc_manhack", SC_FindGroundSpawnPos( pPlayer, 115.0f, offsets[i], 68.0f + ( i * 8.0f ) ), angFace, 4 );
		g_iSCSummonSlotsUsed++;
	}
	else return;

	mod_sc_summon_count.SetValue( g_iSCSummonSlotsUsed );
	SC_SyncSummonRelations( pPlayer );
	pPlayer->EmitSound( "weapons/physcannon/energy_sing_explosion2.wav" );
}

CON_COMMAND( sc_unsummon, "Desintegra todas as invocacoes ativas" )
{
	CBasePlayer *pPlayer = UTIL_GetCommandClient();
	if ( !pPlayer ) pPlayer = UTIL_PlayerByIndex( 1 );
	SC_DissolveAllSummons( pPlayer, true );
}

CON_COMMAND( sc_summon_debug, "Mostra status de alvo e visibilidade das invocacoes" )
{
	for ( int i = 0; i < SC_MAX_SUMMON_ENTS; i++ )
	{
		CBaseEntity *pEnt = g_SCSummons[i].hEnt.Get();
		CAI_BaseNPC *pNpc = ( pEnt && pEnt->IsAlive() ) ? pEnt->MyNPCPointer() : NULL;
		if ( !pNpc ) continue;
		CBaseEntity *pEn = pNpc->GetEnemy();
		Msg( "[SC_SUMMON %d] type=%d cls=%s enemy=%s(hp=%d,vis=%d) bellyState=%d\n",
			i, g_SCSummons[i].iType, pEnt->GetClassname(),
			pEn ? pEn->GetClassname() : "NONE",
			pEn ? pEn->GetHealth() : 0,
			( pEn && SC_CanSummonSeeTarget( pNpc, pEn ) ) ? 1 : 0,
			g_SCBelly[i].iState );
	}
}
""")
sc_server_impl = sc_server_impl.replace("__DISSOLVE_CALL__", dissolve_call).replace("__BLOCKS_LOS_CALL__", blocks_los_call).replace("__SC_CONCUSSIVE_DECL__", sc_concussive_decl).replace("__SUIT_PLAYBACK_CALL__", suit_playback_call).replace("__SC_CLASS_REL_LINES__", sc_class_rel_lines)
if "CON_COMMAND( sc_choose_mode" not in pl_txt:
    pl_txt = pl_txt.rstrip() + "\n\n" + sc_server_impl + "\n"
with open(pl_path, "w", encoding="utf-8") as f:
    f.write(pl_txt)
print("5/8 Server V21 ok.")

# =====================================================================
# 6) ESCUDO DE ENERGIA 3D REAL NO MUNDO DO JOGO (LARGURA AMPLIADA)
# =====================================================================
for vmf in ("game/shared/baseviewmodel_shared.cpp", "game/client/c_baseviewmodel.cpp"):
    if not os.path.exists(vmf): continue
    with open(vmf, "r", encoding="utf-8", errors="ignore") as f:
        vmt = f.read()
    m_calc = re.search(r'(void\s+(?:CBaseViewModel|C_BaseViewModel)::CalcViewModelView\s*\([^)]*\)\s*\{)', vmt)
    if m_calc and "s_flSCShieldLerp" not in vmt:
        vm_code = textwrap.dedent(r"""
        #ifdef CLIENT_DLL
        	{
        		static float s_flSCShieldLerp = 0.0f;
        		ConVar *pSC = cvar ? cvar->FindVar( "mod_super_combine" ) : NULL;
        		ConVar *pSh = cvar ? cvar->FindVar( "mod_sc_shield" ) : NULL;
        		float flTarget = ( pSC && pSC->GetBool() && pSh && pSh->GetBool() ) ? 1.0f : 0.0f;
        		s_flSCShieldLerp += ( flTarget - s_flSCShieldLerp ) * clamp( gpGlobals->frametime * 10.0f, 0.0f, 1.0f );
        		if ( s_flSCShieldLerp > 0.01f )
        		{
        			Vector vF, vR, vU; AngleVectors( GetLocalAngles(), &vF, &vR, &vU );
        			Vector vOrig = GetLocalOrigin() - vU * ( 12.5f * s_flSCShieldLerp ) + vR * ( 8.5f * s_flSCShieldLerp );
        			QAngle qAng = GetLocalAngles(); qAng.x += 22.0f * s_flSCShieldLerp; qAng.z -= 15.0f * s_flSCShieldLerp;
        			SetLocalOrigin( vOrig ); SetLocalAngles( qAng );
        		}
        	}
        #endif
        """)
        b_start = vmt.find("{", m_calc.end() - 1)
        depth, idx = 0, b_start
        while idx < len(vmt):
            if vmt[idx] == "{": depth += 1
            elif vmt[idx] == "}":
                depth -= 1
                if depth == 0: vmt = vmt[:idx] + "\n" + vm_code + "\n" + vmt[idx:]; break
            idx += 1
        with open(vmf, "w", encoding="utf-8") as f:
            f.write(vmt)
        break

shield_3d_code = textwrap.dedent(r"""
// =========================================================================
// ESCUDO DE ENERGIA COMBINE 3D REAL NO MUNDO DO JOGO (LARGURA AMPLIADA)
// =========================================================================
static void SC_Emit3DQuad( CMeshBuilder &mb,
    const Vector &p0, float u0, float v0, const Vector &p1, float u1, float v1,
    const Vector &p2, float u2, float v2, const Vector &p3, float u3, float v3,
    unsigned char r, unsigned char g, unsigned char b, unsigned char a )
{
	mb.Position3f( p0.x, p0.y, p0.z ); mb.TexCoord2f( 0, u0, v0 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p1.x, p1.y, p1.z ); mb.TexCoord2f( 0, u1, v1 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p2.x, p2.y, p2.z ); mb.TexCoord2f( 0, u2, v2 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p0.x, p0.y, p0.z ); mb.TexCoord2f( 0, u0, v0 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p2.x, p2.y, p2.z ); mb.TexCoord2f( 0, u2, v2 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p3.x, p3.y, p3.z ); mb.TexCoord2f( 0, u3, v3 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();

	mb.Position3f( p0.x, p0.y, p0.z ); mb.TexCoord2f( 0, u0, v0 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p2.x, p2.y, p2.z ); mb.TexCoord2f( 0, u2, v2 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p1.x, p1.y, p1.z ); mb.TexCoord2f( 0, u1, v1 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p0.x, p0.y, p0.z ); mb.TexCoord2f( 0, u0, v0 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p3.x, p3.y, p3.z ); mb.TexCoord2f( 0, u3, v3 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p2.x, p2.y, p2.z ); mb.TexCoord2f( 0, u2, v2 ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
}

static Vector SC_EvalShieldSurfaceV9(
    const Vector &origin, const Vector &vFwd, const Vector &vRight, const Vector &vUp,
    float u, float v, float flScale, float flZOffset )
{
	float flHalfW = 33.5f * flScale;
	float wProfile = 1.0f - 0.13f * ( v * v ) - ( v < 0.0f ? 0.13f * ( v * v ) : 0.0f );
	float x = u * flHalfW * wProfile;

	float yTop = ( 25.0f - 4.8f * ( u * u ) ) * flScale;
	float yBot = ( -24.5f + 5.6f * ( u * u ) ) * flScale;
	float y = yBot + ( yTop - yBot ) * ( ( v + 1.0f ) * 0.5f );

	float z = ( -9.4f * ( u * u ) - 2.2f * ( v * v ) ) * flScale + flZOffset;
	return origin + ( vRight * x ) + ( vUp * y ) + ( vFwd * z );
}

static void SC_DrawWorld3DCombineShield( void )
{
	if ( !materials || !cvar || !engine ) return;
	static ConVar *s_pSC = NULL, *s_pSh = NULL, *s_pHit = NULL, *s_pEn = NULL;
	if ( !s_pSC ) s_pSC = cvar->FindVar( "mod_super_combine" );
	if ( !s_pSh ) s_pSh = cvar->FindVar( "mod_sc_shield" );
	if ( !s_pHit ) s_pHit = cvar->FindVar( "mod_sc_shield_hit" );
	if ( !s_pEn ) s_pEn = cvar->FindVar( "mod_sc_shield_energy" );

	C_BasePlayer *pLocal = C_BasePlayer::GetLocalPlayer();
	if ( !pLocal || !pLocal->IsAlive() ) return;

	bool bActive = ( s_pSC && s_pSC->GetBool() && s_pSh && s_pSh->GetBool() );
	static float s_flDeploy = 0.0f;
	static float s_flSmoothDist = 38.0f;

	float flDt = clamp( gpGlobals->frametime, 0.001f, 0.05f );
	s_flDeploy += ( ( bActive ? 1.0f : 0.0f ) - s_flDeploy ) * clamp( flDt * 10.5f, 0.0f, 1.0f );
	if ( s_flDeploy < 0.015f ) { s_flSmoothDist = 38.0f; return; }

	static IMaterial *s_pEdgeMat = NULL;
	if ( !s_pEdgeMat )
	{
		KeyValues *kvE = new KeyValues( "UnlitGeneric" );
		kvE->SetString( "$basetexture", "sprites/laserbeam" );
		kvE->SetInt( "$additive", 1 );
		kvE->SetInt( "$vertexcolor", 1 );
		kvE->SetInt( "$vertexalpha", 1 );
		kvE->SetInt( "$nocull", 1 );
		s_pEdgeMat = materials->CreateMaterial( "__sc_world_shield_edge_v9", kvE );
	}

	IMaterial *pHL2Shield = materials->FindMaterial( "effects/combineshield/comshieldwall2", TEXTURE_GROUP_CLIENT_EFFECTS, false );
	if ( pHL2Shield && pHL2Shield->IsErrorMaterial() ) pHL2Shield = NULL;

	float flEnergy = s_pEn ? s_pEn->GetFloat() : 100.0f;
	float flLowFlicker = ( flEnergy < 25.0f ) ? ( 0.65f + 0.35f * sinf( gpGlobals->curtime * 24.0f ) ) : 1.0f;

	float flHitAge = gpGlobals->curtime - ( s_pHit ? s_pHit->GetFloat() : -10.0f );
	float flHitPulse = ( flHitAge >= 0.0f && flHitAge < 0.28f ) ? ( 1.0f - ( flHitAge / 0.28f ) ) : 0.0f;
	float flSmooth = s_flDeploy * s_flDeploy * ( 3.0f - 2.0f * s_flDeploy );

	QAngle angEye;
	engine->GetViewAngles( angEye );
	QAngle shAng( clamp( angEye.x, -55.0f, 55.0f ), angEye.y, 0.0f );

	Vector shFwd, shRight, shUp;
	AngleVectors( shAng, &shFwd, &shRight, &shUp );
	Vector vecEye = pLocal->EyePosition();

	float flTargetDist = 38.0f;
	trace_t trWall;
	UTIL_TraceLine( vecEye, vecEye + ( shFwd * 38.0f ), MASK_SOLID_BRUSHONLY, pLocal, COLLISION_GROUP_NONE, &trWall );
	if ( trWall.fraction < 1.0f )
		flTargetDist = clamp( trWall.fraction * 38.0f - 5.0f, 18.0f, 38.0f );
	s_flSmoothDist += ( flTargetDist - s_flSmoothDist ) * clamp( flDt * 18.0f, 0.0f, 1.0f );

	Vector shCenter = vecEye
		+ shFwd * ( s_flSmoothDist - flHitPulse * 2.2f )
		- shUp  * ( 5.5f + ( 1.0f - flSmooth ) * 6.0f );

	if ( effects )
	{
		dlight_t *dl = effects->CL_AllocDlight( 5456690 );
		if ( dl )
		{
			dl->origin = shCenter;
			dl->color.r = (byte)( 35 + flHitPulse * 165.0f );
			dl->color.g = 220; dl->color.b = 255; dl->color.exponent = 1;
			dl->radius = 165.0f + flHitPulse * 95.0f;
			dl->die = gpGlobals->curtime + 0.08f; dl->decay = 0.0f;
		}
	}

	const int kCols = 10;
	const int kRows = 6;
	const float flScale = 0.18f + 0.82f * flSmooth;
	const float flThick = 2.4f * flSmooth;

	Vector vOuter[kRows + 1][kCols + 1];
	Vector vInner[kRows + 1][kCols + 1];
	for ( int r = 0; r <= kRows; r++ )
	{
		float vr = -1.0f + 2.0f * ( (float)r / kRows );
		for ( int c = 0; c <= kCols; c++ )
		{
			float uc = -1.0f + 2.0f * ( (float)c / kCols );
			vOuter[r][c] = SC_EvalShieldSurfaceV9( shCenter, shFwd, shRight, shUp, uc, vr, flScale, 0.0f );
			vInner[r][c] = SC_EvalShieldSurfaceV9( shCenter, shFwd, shRight, shUp, uc, vr, flScale, -flThick );
		}
	}

	CMatRenderContextPtr pRenderContext( materials );
	pRenderContext->MatrixMode( MATERIAL_MODEL );
	pRenderContext->PushMatrix();
	pRenderContext->LoadIdentity();

	if ( pHL2Shield )
	{
		float flScrollU = fmodf( gpGlobals->curtime * 0.20f, 1.0f );
		float flScrollV = fmodf( gpGlobals->curtime * 0.13f, 1.0f );
		float flWave = ( 0.84f + 0.08f * sinf( gpGlobals->curtime * 4.0f ) + flHitPulse * 0.16f ) * flLowFlicker;

		pHL2Shield->ColorModulate( 0.40f + flHitPulse * 0.60f, 0.90f + flHitPulse * 0.10f, 1.0f );
		pHL2Shield->AlphaModulate( clamp( flWave * flSmooth, 0.0f, 1.0f ) );
		pRenderContext->Bind( pHL2Shield );

		IMesh *pOuterMesh = pRenderContext->GetDynamicMesh( true );
		CMeshBuilder mbO;
		mbO.Begin( pOuterMesh, MATERIAL_TRIANGLES, kCols * kRows * 4 );
		unsigned char aO = (unsigned char)clamp( (int)( 235.0f * flSmooth * flLowFlicker ), 0, 255 );
		for ( int r = 0; r < kRows; r++ )
		{
			float fv0 = (float)r / kRows, fv1 = (float)( r + 1 ) / kRows;
			for ( int c = 0; c < kCols; c++ )
			{
				float fu0 = (float)c / kCols, fu1 = (float)( c + 1 ) / kCols;
				SC_Emit3DQuad( mbO,
					vOuter[r + 1][c],     fu0 * 1.85f + flScrollU, fv1 * 1.4f + flScrollV,
					vOuter[r + 1][c + 1], fu1 * 1.85f + flScrollU, fv1 * 1.4f + flScrollV,
					vOuter[r][c + 1],     fu1 * 1.85f + flScrollU, fv0 * 1.4f + flScrollV,
					vOuter[r][c],         fu0 * 1.85f + flScrollU, fv0 * 1.4f + flScrollV,
					120, 232, 255, aO );
			}
		}
		mbO.End(); pOuterMesh->Draw();

		pHL2Shield->AlphaModulate( clamp( ( 0.44f + flHitPulse * 0.36f ) * flSmooth * flLowFlicker, 0.0f, 1.0f ) );
		IMesh *pInnerMesh = pRenderContext->GetDynamicMesh( true );
		CMeshBuilder mbI;
		mbI.Begin( pInnerMesh, MATERIAL_TRIANGLES, kCols * kRows * 4 );
		unsigned char aI = (unsigned char)clamp( (int)( 165.0f * flSmooth * flLowFlicker ), 0, 255 );
		for ( int r = 0; r < kRows; r++ )
		{
			float fv0 = (float)r / kRows, fv1 = (float)( r + 1 ) / kRows;
			for ( int c = 0; c < kCols; c++ )
			{
				float fu0 = (float)c / kCols, fu1 = (float)( c + 1 ) / kCols;
				SC_Emit3DQuad( mbI,
					vInner[r + 1][c],     fu0 * 1.45f - flScrollU * 0.7f, 1.0f - fv1 * 1.2f - flScrollV,
					vInner[r + 1][c + 1], fu1 * 1.45f - flScrollU * 0.7f, 1.0f - fv1 * 1.2f - flScrollV,
					vInner[r][c + 1],     fu1 * 1.45f - flScrollU * 0.7f, 1.0f - fv0 * 1.2f - flScrollV,
					vInner[r][c],         fu0 * 1.45f - flScrollU * 0.7f, 1.0f - fv0 * 1.2f - flScrollV,
					85, 215, 255, aI );
			}
		}
		mbI.End(); pInnerMesh->Draw();

		pHL2Shield->ColorModulate( 1.0f, 1.0f, 1.0f );
		pHL2Shield->AlphaModulate( 1.0f );
	}

	if ( s_pEdgeMat )
	{
		pRenderContext->Bind( s_pEdgeMat );
		IMesh *pRimMesh = pRenderContext->GetDynamicMesh( true );
		CMeshBuilder mbR;
		mbR.Begin( pRimMesh, MATERIAL_TRIANGLES, ( kCols * 2 + kRows * 2 ) * 4 );

		unsigned char rB = (unsigned char)clamp( (int)( 65 + flHitPulse * 190.0f ), 0, 255 );
		unsigned char gB = 232, bB = 255;
		unsigned char aB = (unsigned char)clamp( (int)( ( 215.0f + flHitPulse * 40.0f ) * flSmooth * flLowFlicker ), 0, 255 );
		float flS = fmodf( gpGlobals->curtime * 0.50f, 1.0f );

		for ( int c = 0; c < kCols; c++ )
		{
			float f0 = (float)c / kCols, f1 = (float)( c + 1 ) / kCols;
			SC_Emit3DQuad( mbR, vOuter[kRows][c], f0 + flS, 0.0f, vOuter[kRows][c + 1], f1 + flS, 0.0f, vInner[kRows][c + 1], f1 + flS, 1.0f, vInner[kRows][c], f0 + flS, 1.0f, rB, gB, bB, aB );
			SC_Emit3DQuad( mbR, vInner[0][c],     f0 - flS, 0.0f, vInner[0][c + 1],     f1 - flS, 0.0f, vOuter[0][c + 1],     f1 - flS, 1.0f, vOuter[0][c],     f0 - flS, 1.0f, rB, gB, bB, aB );
		}
		for ( int r = 0; r < kRows; r++ )
		{
			float f0 = (float)r / kRows, f1 = (float)( r + 1 ) / kRows;
			SC_Emit3DQuad( mbR, vInner[r + 1][0],     f1 + flS, 0.0f, vOuter[r + 1][0],     f1 + flS, 1.0f, vOuter[r][0],     f0 + flS, 1.0f, vInner[r][0],     f0 + flS, 0.0f, rB, gB, bB, aB );
			SC_Emit3DQuad( mbR, vOuter[r + 1][kCols], f1 - flS, 0.0f, vInner[r + 1][kCols], f1 - flS, 1.0f, vInner[r][kCols], f0 - flS, 1.0f, vOuter[r][kCols], f0 - flS, 0.0f, rB, gB, bB, aB );
		}
		mbR.End(); pRimMesh->Draw();
	}

	pRenderContext->PopMatrix();
}
""")

view_candidates = []
for p in ["game/client/viewrender.cpp", "game/client/view_scene.cpp"] + sorted(glob.glob("game/client/view*.cpp")):
    if os.path.exists(p) and p not in view_candidates:
        view_candidates.append(p)

hook_patterns = [
    r'(void\s+(\w+)::DrawTranslucentRenderables\s*\(([^)]*)\)\s*\{)',
    r'(void\s+(\w+)::DrawWorldAndEntities\s*\(([^)]*)\)\s*\{)',
]

world_shield_patched = False
for pat in hook_patterns:
    for cand in view_candidates:
        with open(cand, "r", encoding="utf-8", errors="ignore") as f:
            vt = f.read()
        m_hook = re.search(pat, vt)
        if not m_hook:
            continue
        if "SC_DrawWorld3DCombineShield" in vt:
            world_shield_patched = True
            break

        cls_name = m_hook.group(2)
        raw_params = m_hook.group(3).strip()
        bool_params = []
        if raw_params and raw_params != "void":
            for part in raw_params.split(","):
                p_clean = part.split("=")[0].strip()
                if re.search(r'\bbool\b', p_clean):
                    tokens = re.findall(r'[A-Za-z_]\w*', p_clean)
                    if tokens:
                        bool_params.append(tokens[-1])

        if bool_params and "DrawTranslucentRenderables" in m_hook.group(1):
            cond = " && ".join(f"!{bp}" for bp in bool_params)
            call_line = f"\n\tif ( {cond} ) SC_DrawWorld3DCombineShield();\n"
        else:
            call_line = "\n\tSC_DrawWorld3DCombineShield();\n"

        req_incs = ('#include "KeyValues.h"', '#include "iefx.h"', '#include "dlight.h"', '#include "c_baseplayer.h"', '#include "materialsystem/imesh.h"', '#include "materialsystem/imaterial.h"')
        miss_v = [inc for inc in req_incs if inc not in vt]
        if miss_v:
            inc_s = "\n".join(miss_v) + "\n"
            vt = vt.replace('#include "tier0/memdbgon.h"', inc_s + '#include "tier0/memdbgon.h"', 1) if '#include "tier0/memdbgon.h"' in vt else inc_s + vt

        m_hook2 = re.search(pat, vt)
        vt = vt[:m_hook2.start()] + shield_3d_code + "\n" + vt[m_hook2.start():]
        m_hook3 = re.search(pat, vt)
        b_start = vt.find("{", m_hook3.end() - 1)
        depth, idx = 0, b_start
        while idx < len(vt):
            if vt[idx] == "{": depth += 1
            elif vt[idx] == "}":
                depth -= 1
                if depth == 0:
                    vt = vt[:idx] + call_line + vt[idx:]
                    break
            idx += 1

        with open(cand, "w", encoding="utf-8") as f:
            f.write(vt)
        print(f"6/8 Escudo 3D Mundial aplicado em {cand} -> {cls_name}({raw_params}).")
        world_shield_patched = True
        break
    if world_shield_patched:
        break

if not world_shield_patched:
    raise RuntimeError("Nenhuma funcao DrawTranslucentRenderables/DrawWorldAndEntities encontrada em game/client/view*.cpp")

cyan_helper = textwrap.dedent(r"""
static bool SC_IsHudCyanActive( void )
{
	static ConVar *s_pSC = NULL;
	if ( !s_pSC && cvar ) s_pSC = cvar->FindVar( "mod_super_combine" );
	return s_pSC && s_pSC->GetBool();
}
static Color SC_MapHudColor( Color c )
{
	if ( !SC_IsHudCyanActive() ) return c;
	if ( c.r() > 120 && c.g() > 85 && c.b() < 120 ) return Color( 0, 222, 255, c.a() );
	return c;
}
""")

def inject_hud_color_swap(filepath, paint_regex, color_vars):
    if not os.path.exists(filepath): return
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f: t = f.read()
    if "SC_IsHudCyanActive" in t: return
    decl_text = t
    h_file = filepath[:-4] + ".h"
    if os.path.exists(h_file):
        with open(h_file, "r", encoding="utf-8", errors="ignore") as hf: decl_text += "\n" + hf.read()
    declared_colors = set(re.findall(r'CPanelAnimationVar\s*\(\s*Color\s*,\s*(\w+)', decl_text))
    active_vars = [v for v in color_vars if v in declared_colors]
    t = t.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"\n' + cyan_helper, 1) if '#include "tier0/memdbgon.h"' in t else cyan_helper + "\n" + t
    scope_lines = ["struct CSCColorScope {", "\tvgui::Panel *m_pPanel; Color m_origFg;"]
    for idx, v in enumerate(active_vars): scope_lines.append(f"\tColor *m_pV{idx}, m_origV{idx};")
    ctor_params = ["vgui::Panel *p"] + [f"Color *pV{i}" for i in range(len(active_vars))]
    scope_lines.append(f"\tCSCColorScope( {', '.join(ctor_params)} ) : m_pPanel(p), m_origFg(p->GetFgColor()) {{")
    scope_lines.append("\t\tif ( SC_IsHudCyanActive() ) p->SetFgColor( SC_MapHudColor( m_origFg ) );")
    for i in range(len(active_vars)):
        scope_lines.append(f"\t\tm_pV{i} = pV{i}; m_origV{i} = *pV{i}; if ( SC_IsHudCyanActive() ) *pV{i} = SC_MapHudColor( m_origV{i} );")
    scope_lines.append("\t}")
    scope_lines.append("\t~CSCColorScope() { m_pPanel->SetFgColor( m_origFg );")
    for i in range(len(active_vars)): scope_lines.append(f"\t\t*m_pV{i} = m_origV{i};")
    scope_lines.append("\t} };")
    call_args = ["this"] + [f"&{v}" for v in active_vars]
    t_new, n_sub = re.subn(paint_regex, lambda m: "\n".join(scope_lines) + "\n" + m.group(1) + f"\n\tCSCColorScope _scHudColor( {', '.join(call_args)} );\n", t, count=1)
    if n_sub > 0:
        with open(filepath, "w", encoding="utf-8") as f: f.write(t_new)

inject_hud_color_swap("game/client/hud_numericdisplay.cpp", r'(void\s+CHudNumericDisplay::Paint\s*\([^)]*\)\s*\{)', ["m_TextColor", "m_Ammo2Color"])
inject_hud_color_swap("game/client/hl2/hud_ammo.cpp", r'(void\s+CHudAmmo::Paint\s*\([^)]*\)\s*\{)', ["m_TextColor", "m_Ammo2Color"])
inject_hud_color_swap("game/client/hl2/hud_suitpower.cpp", r'(void\s+CHudSuitPower::Paint\s*\([^)]*\)\s*\{)', ["m_AuxPowerColor"])
inject_hud_color_swap("game/client/hl2/hud_weaponselection.cpp", r'(void\s+CHudWeaponSelection::Paint\s*\([^)]*\)\s*\{)', ["m_TextColor", "m_NumberColor", "m_SelectedFgColor", "m_SelectedBoxColor", "m_BoxColor"])
# =====================================================================
# 6.5) CLIENTE: WARP CANNON V24 TODOS EFEITOS DOUBLE-SIDED 100% GRUDADOS NO CANO DA AR2
# =====================================================================
warp_vm_fx_code = textwrap.dedent(r"""
#ifdef CLIENT_DLL
static void SC_EmitWarpBillboard( CMeshBuilder &mb, const Vector &vecPos, const Vector &camRight, const Vector &camUp, float flHalfSize, float flRot, unsigned char r, unsigned char g, unsigned char b, unsigned char a )
{
	float cs = cosf( flRot ), sn = sinf( flRot );
	Vector rV = ( camRight * cs + camUp * sn ) * flHalfSize;
	Vector uV = ( -camRight * sn + camUp * cs ) * flHalfSize;
	Vector p0 = vecPos - rV + uV;
	Vector p1 = vecPos + rV + uV;
	Vector p2 = vecPos + rV - uV;
	Vector p3 = vecPos - rV - uV;

	// Emite os 2 lados (CW e CCW, 4 triangulos) para nunca ser cortado por backface culling no OpenGL ES
	mb.Position3f( p0.x, p0.y, p0.z ); mb.TexCoord2f( 0, 0.0f, 0.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p1.x, p1.y, p1.z ); mb.TexCoord2f( 0, 1.0f, 0.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p2.x, p2.y, p2.z ); mb.TexCoord2f( 0, 1.0f, 1.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p0.x, p0.y, p0.z ); mb.TexCoord2f( 0, 0.0f, 0.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p2.x, p2.y, p2.z ); mb.TexCoord2f( 0, 1.0f, 1.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p3.x, p3.y, p3.z ); mb.TexCoord2f( 0, 0.0f, 1.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();

	mb.Position3f( p0.x, p0.y, p0.z ); mb.TexCoord2f( 0, 0.0f, 0.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p2.x, p2.y, p2.z ); mb.TexCoord2f( 0, 1.0f, 1.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p1.x, p1.y, p1.z ); mb.TexCoord2f( 0, 1.0f, 0.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p0.x, p0.y, p0.z ); mb.TexCoord2f( 0, 0.0f, 0.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p3.x, p3.y, p3.z ); mb.TexCoord2f( 0, 0.0f, 1.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( p2.x, p2.y, p2.z ); mb.TexCoord2f( 0, 1.0f, 1.0f ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
}

static void SC_EmitWarpBeamRibbon( CMeshBuilder &mb, const Vector &pA, const Vector &pB, const Vector &camPos, const Vector &camRight, float wA, float wB, float flVScroll, unsigned char r, unsigned char g, unsigned char b, unsigned char a )
{
	Vector seg = pB - pA;
	float flLen = seg.Length();
	if ( flLen < 1.0f ) return;
	Vector toCam = camPos - ( ( pA + pB ) * 0.5f );
	Vector side = CrossProduct( seg, toCam );
	if ( side.NormalizeInPlace() < 0.001f ) side = camRight;

	Vector q0 = pA - side * wA;
	Vector q1 = pA + side * wA;
	Vector q2 = pB + side * wB;
	Vector q3 = pB - side * wB;
	float vTile = clamp( flLen / 128.0f, 1.0f, 12.0f );

	mb.Position3f( q0.x, q0.y, q0.z ); mb.TexCoord2f( 0, 0.0f, flVScroll );         mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q1.x, q1.y, q1.z ); mb.TexCoord2f( 0, 1.0f, flVScroll );         mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q2.x, q2.y, q2.z ); mb.TexCoord2f( 0, 1.0f, flVScroll + vTile ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q0.x, q0.y, q0.z ); mb.TexCoord2f( 0, 0.0f, flVScroll );         mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q2.x, q2.y, q2.z ); mb.TexCoord2f( 0, 1.0f, flVScroll + vTile ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q3.x, q3.y, q3.z ); mb.TexCoord2f( 0, 0.0f, flVScroll + vTile ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();

	mb.Position3f( q0.x, q0.y, q0.z ); mb.TexCoord2f( 0, 0.0f, flVScroll );         mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q2.x, q2.y, q2.z ); mb.TexCoord2f( 0, 1.0f, flVScroll + vTile ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q1.x, q1.y, q1.z ); mb.TexCoord2f( 0, 1.0f, flVScroll );         mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q0.x, q0.y, q0.z ); mb.TexCoord2f( 0, 0.0f, flVScroll );         mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q3.x, q3.y, q3.z ); mb.TexCoord2f( 0, 0.0f, flVScroll + vTile ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
	mb.Position3f( q2.x, q2.y, q2.z ); mb.TexCoord2f( 0, 1.0f, flVScroll + vTile ); mb.Color4ub( r, g, b, a ); mb.AdvanceVertex();
}

static void SC_DrawWarpBillboardMat( CMatRenderContextPtr &pRC, IMaterial *pMat, const Vector &vecPos, const Vector &camRight, const Vector &camUp, float flHalfSize, float flRot, unsigned char r, unsigned char g, unsigned char b, unsigned char a )
{
	if ( !pMat || pMat->IsErrorMaterial() || flHalfSize <= 0.005f || a == 0 ) return;
	pRC->Bind( pMat );
	IMesh *pMesh = pRC->GetDynamicMesh( true );
	CMeshBuilder mb;
	mb.Begin( pMesh, MATERIAL_TRIANGLES, 4 );
	SC_EmitWarpBillboard( mb, vecPos, camRight, camUp, flHalfSize, flRot, r, g, b, a );
	mb.End();
	pMesh->Draw();
}

static void SC_DrawWarpBeamMat( CMatRenderContextPtr &pRC, IMaterial *pMat, const Vector &pA, const Vector &pB, const Vector &camPos, const Vector &camRight, float wA, float wB, float flVScroll, unsigned char r, unsigned char g, unsigned char b, unsigned char a )
{
	if ( !pMat || pMat->IsErrorMaterial() || a == 0 ) return;
	pRC->Bind( pMat );
	IMesh *pMesh = pRC->GetDynamicMesh( true );
	CMeshBuilder mb;
	mb.Begin( pMesh, MATERIAL_TRIANGLES, 4 );
	SC_EmitWarpBeamRibbon( mb, pA, pB, camPos, camRight, wA, wB, flVScroll, r, g, b, a );
	mb.End();
	pMesh->Draw();
}

static IMaterial *SC_MakeWarpMat( const char *szMatName, const char *szTexPath, bool bAdditive )
{
	KeyValues *kv = new KeyValues( "UnlitGeneric" );
	kv->SetString( "$basetexture", szTexPath );
	if ( bAdditive ) kv->SetInt( "$additive", 1 );
	else kv->SetInt( "$translucent", 1 );
	kv->SetInt( "$vertexcolor", 1 );
	kv->SetInt( "$vertexalpha", 1 );
	kv->SetInt( "$nocull", 1 );
	IMaterial *pMat = materials->CreateMaterial( szMatName, kv );
	if ( pMat && !pMat->IsErrorMaterial() )
	{
		pMat->IncrementReferenceCount();
		pMat->SetMaterialVarFlag( MATERIAL_VAR_NOCULL, true );
	}
	return pMat;
}

static void SC_DrawAR2WarpCannonVMFX( C_BaseViewModel *pVM )
{
	if ( !pVM || !materials || !cvar || !engine || !modelinfo ) return;
	if ( pVM->IsEffectActive( EF_NODRAW ) || !pVM->GetModel() ) return;

	static int s_iLastWarpFrame = -1;
	if ( gpGlobals->framecount == s_iLastWarpFrame ) return;

	static ConVar *s_pWC = NULL, *s_pSt = NULL, *s_pTm = NULL, *s_pHx = NULL, *s_pHy = NULL, *s_pHz = NULL;
	if ( !s_pWC ) s_pWC = cvar->FindVar( "mod_warp_cannon" );
	if ( !s_pSt ) s_pSt = cvar->FindVar( "mod_warp_fx_state" );
	if ( !s_pTm ) s_pTm = cvar->FindVar( "mod_warp_fx_time" );
	if ( !s_pHx ) s_pHx = cvar->FindVar( "mod_warp_fx_hx" );
	if ( !s_pHy ) s_pHy = cvar->FindVar( "mod_warp_fx_hy" );
	if ( !s_pHz ) s_pHz = cvar->FindVar( "mod_warp_fx_hz" );

	if ( !s_pWC || !s_pWC->GetBool() || !s_pSt ) return;
	int iState = s_pSt->GetInt();
	if ( iState != 1 && iState != 2 ) return;

	C_BasePlayer *pLocal = C_BasePlayer::GetLocalPlayer();
	if ( !pLocal || !pLocal->IsAlive() || pLocal->IsInAVehicle() ) return;
	if ( pVM != pLocal->GetViewModel( 0 ) ) return;

	const char *szMdl = modelinfo->GetModelName( pVM->GetModel() );
	if ( !szMdl || Q_stristr( szMdl, "irifle" ) == NULL ) return;

	float flEl = gpGlobals->curtime - ( s_pTm ? s_pTm->GetFloat() : gpGlobals->curtime );
	if ( flEl < 0.0f ) flEl = 0.0f;
	const float kChargeTime = 1.55f;
	const float kCooldownTime = 1.85f;
	if ( iState == 1 && flEl > ( kChargeTime + 0.50f ) ) return;
	if ( iState == 2 && flEl >= kCooldownTime ) return;

	s_iLastWarpFrame = gpGlobals->framecount;

	// Posicao exata do attachment "muzzle" da AR2 no espaco nativo do ViewModel (100% grudado em tempo real)
	Vector vecMuzzle = vec3_origin;
	QAngle angMuzzle = vec3_angle;
	int iAtt = pVM->LookupAttachment( "muzzle" );
	if ( iAtt <= 0 ) iAtt = 1;
	bool bGotAtt = pVM->C_BaseAnimating::GetAttachment( iAtt, vecMuzzle, angMuzzle );

	Vector camPos, camFwd, camRight, camUp;
	__CAM_VECTORS_INIT__

	if ( !bGotAtt )
		vecMuzzle = camPos + camFwd * 21.0f + camRight * 7.8f - camUp * 5.2f;

	static IMaterial *s_pMatDark = NULL, *s_pMatGlow = NULL, *s_pMatMuzzle = NULL;
	static IMaterial *s_pMatBeamOuter = NULL, *s_pMatBeamMid = NULL, *s_pMatBeamCore = NULL;
	if ( !s_pMatDark )      s_pMatDark      = SC_MakeWarpMat( "__sc_warp_dark_v24",   "sprites/strider_blackball",   false );
	if ( !s_pMatGlow )      s_pMatGlow      = SC_MakeWarpMat( "__sc_warp_glow_v24",   "sprites/glow01",              true );
	if ( !s_pMatMuzzle )    s_pMatMuzzle    = SC_MakeWarpMat( "__sc_warp_muzzle_v24", "effects/strider_muzzle",      true );
	if ( !s_pMatBeamOuter ) s_pMatBeamOuter = SC_MakeWarpMat( "__sc_warp_bouter_v24", "effects/blueblacklargebeam",  true );
	if ( !s_pMatBeamMid )   s_pMatBeamMid   = SC_MakeWarpMat( "__sc_warp_bmid_v24",   "sprites/physbeam",            true );
	if ( !s_pMatBeamCore )  s_pMatBeamCore  = SC_MakeWarpMat( "__sc_warp_bcore_v24",  "sprites/laserbeam",           true );

	// Todos os planos posicionados exatamente na boca do cano (ordem de profundidade atras -> frente)
	Vector pDarkOut = vecMuzzle + camFwd * 0.80f;
	Vector pDarkIn  = vecMuzzle + camFwd * 0.65f;
	Vector pHaloOut = vecMuzzle + camFwd * 0.50f;
	Vector pHaloMid = vecMuzzle + camFwd * 0.36f;
	Vector pFlare   = vecMuzzle + camFwd * 0.24f;
	Vector pCore    = vecMuzzle + camFwd * 0.14f;

	CMatRenderContextPtr pRC( materials );
	pRC->MatrixMode( MATERIAL_MODEL );
	pRC->PushMatrix();
	pRC->LoadIdentity();

	if ( iState == 1 )
	{
		// 1) Sombra suave e ampla estilo POV do Strider (cresce desde 0.04s e permanece junta ate o disparo!)
		if ( flEl >= 0.04f )
		{
			float fGrow = clamp( ( flEl - 0.04f ) / 0.68f, 0.0f, 1.0f );
			float fHold = clamp( ( flEl - 0.72f ) / ( kChargeTime - 0.72f ), 0.0f, 1.0f );
			float flSOut = ( flEl <= 0.72f ) ? ( 0.75f + fGrow * 2.15f ) : ( 2.90f + fHold * 0.35f );
			float flSIn  = ( flEl <= 0.72f ) ? ( 0.45f + fGrow * 1.25f ) : ( 1.70f + fHold * 0.22f );
			unsigned char aOut = (unsigned char)clamp( (int)( fGrow * 105.0f ), 0, 115 );
			unsigned char aIn  = (unsigned char)clamp( (int)( fGrow * 165.0f ), 0, 175 );

			SC_DrawWarpBillboardMat( pRC, s_pMatDark, pDarkOut, camRight, camUp, flSOut, 0.0f, 6, 10, 22, aOut );
			SC_DrawWarpBillboardMat( pRC, s_pMatDark, pDarkIn,  camRight, camUp, flSIn,  0.0f, 3, 6, 16,  aIn );
		}

		// 2) Sucção / vórtice inicial encolhendo para dentro do cano (0.00s -> 0.55s)
		if ( flEl < 0.55f )
		{
			float fP = clamp( flEl / 0.55f, 0.0f, 1.0f );
			float flPSize = 2.40f * ( 1.0f - fP * 0.78f );
			unsigned char aP = (unsigned char)clamp( (int)( sinf( fP * 3.14159f ) * 130.0f ), 0, 255 );
			SC_DrawWarpBillboardMat( pRC, s_pMatMuzzle, pHaloOut, camRight, camUp, flPSize, -flEl * 4.2f, 28, 68, 225, aP );
		}

		// 3) Feixe fino azul de mira saindo 100% da boca da AR2 para o centro da mira (0.58s -> 1.55s)
		if ( flEl >= 0.58f )
		{
			float fG = clamp( ( flEl - 0.58f ) / ( kChargeTime - 0.58f ), 0.0f, 1.0f );
			trace_t trG;
			UTIL_TraceLine( camPos, camPos + camFwd * 1500.0f, MASK_SHOT, pLocal, COLLISION_GROUP_NONE, &trG );
			Vector vecAimEnd = camPos + camFwd * clamp( ( trG.endpos - camPos ).Length(), 36.0f, 1500.0f );
			unsigned char aG = (unsigned char)clamp( (int)( 55.0f + fG * 155.0f ), 0, 220 );
			SC_DrawWarpBeamMat( pRC, s_pMatBeamCore, vecMuzzle, vecAimEnd, camPos, camRight, 0.07f + fG * 0.05f, 0.12f + fG * 0.09f, -gpGlobals->curtime * 2.5f, 95, 168, 255, aG );
		}

		// 4) Aura azul royal ampla florescendo DENTRO da sombra (0.48s -> 1.55s)
		if ( flEl >= 0.48f )
		{
			float fB = clamp( ( flEl - 0.48f ) / ( kChargeTime - 0.48f ), 0.0f, 1.0f );
			float fEase = fB * fB * ( 3.0f - 2.0f * fB );
			float flHOut = 0.70f + fEase * 1.95f;
			float flHMid = 0.35f + fEase * 1.05f;
			unsigned char aHOut = (unsigned char)clamp( (int)( 14.0f + fEase * 212.0f ), 0, 230 );
			unsigned char aHMid = (unsigned char)clamp( (int)( 18.0f + fEase * 228.0f ), 0, 248 );

			SC_DrawWarpBillboardMat( pRC, s_pMatGlow, pHaloOut, camRight, camUp, flHOut, 0.0f, 18, 52, 255, aHOut );
			SC_DrawWarpBillboardMat( pRC, s_pMatGlow, pHaloMid, camRight, camUp, flHMid, 0.0f, 72, 138, 255, aHMid );

			if ( effects )
			{
				dlight_t *dl = effects->CL_AllocDlight( 5456688 );
				if ( dl )
				{
					dl->flags = 0; dl->minlight = 0.0f; dl->m_InnerAngle = 0.0f; dl->m_OuterAngle = 0.0f;
					dl->origin = camPos + camFwd * 18.0f;
					dl->color.r = (byte)( 20 + fEase * 24.0f );
					dl->color.g = (byte)( 50 + fEase * 68.0f );
					dl->color.b = 255;
					dl->color.exponent = 1;
					dl->radius = 75.0f + fEase * 95.0f;
					dl->die = gpGlobals->curtime + 0.08f; dl->decay = 0.0f;
				}
			}
		}

		// 5) Clarão giratório + núcleo branco incandescente na ponta do cano (0.74s -> 1.55s)
		if ( flEl >= 0.74f )
		{
			float fC = clamp( ( flEl - 0.74f ) / ( kChargeTime - 0.74f ), 0.0f, 1.0f );
			float flFlS = 0.24f + fC * 0.82f;
			float flCrS = 0.18f + fC * 0.56f;
			unsigned char aFl = (unsigned char)clamp( (int)( 40.0f + fC * 215.0f ), 0, 255 );
			unsigned char aCr = (unsigned char)clamp( (int)( 50.0f + fC * 205.0f ), 0, 255 );

			SC_DrawWarpBillboardMat( pRC, s_pMatMuzzle, pFlare, camRight, camUp, flFlS, gpGlobals->curtime * 2.4f, 138, 200, 255, aFl );
			SC_DrawWarpBillboardMat( pRC, s_pMatGlow,   pCore,  camRight, camUp, flCrS, 0.0f, 255, 255, 255, aCr );
		}
	}
	else if ( iState == 2 )
	{
		float flR = clamp( 1.0f - ( flEl / kCooldownTime ), 0.0f, 1.0f );
		float flC = powf( flR, 1.30f );
		float flD = powf( flR, 1.05f );
		float flKick = ( flEl < 0.16f ) ? ( 1.0f + ( 1.0f - flEl / 0.16f ) * 0.35f ) : 1.0f;

		// 1) Sombra continua grudada no cano e vai se apagando suavemente JUNTO com a energia azul (igual POV do Strider)
		unsigned char aOut = (unsigned char)clamp( (int)( 105.0f * flD ), 0, 115 );
		unsigned char aIn  = (unsigned char)clamp( (int)( 165.0f * flD ), 0, 175 );
		SC_DrawWarpBillboardMat( pRC, s_pMatDark, pDarkOut, camRight, camUp, 0.45f + flD * 2.80f, 0.0f, 6, 10, 22, aOut );
		SC_DrawWarpBillboardMat( pRC, s_pMatDark, pDarkIn,  camRight, camUp, 0.28f + flD * 1.64f, 0.0f, 3, 6, 16,  aIn );

		// 2) Feixe principal triplo do disparo do Warp Cannon 100% grudado na boca da AR2 (0.00s -> 0.30s)
		if ( flEl < 0.30f && s_pHx && s_pHy && s_pHz )
		{
			Vector vecHit( s_pHx->GetFloat(), s_pHy->GetFloat(), s_pHz->GetFloat() );
			Vector vecToHit = vecHit - camPos;
			float flHitDist = clamp( vecToHit.Length(), 48.0f, 1500.0f );
			Vector vecBeamEnd = camPos + camFwd * flHitDist;
			if ( vecToHit.NormalizeInPlace() > 0.01f && DotProduct( vecToHit, camFwd ) > 0.85f )
				vecBeamEnd = camPos + vecToHit * flHitDist;

			float fBO = clamp( 1.0f - ( flEl / 0.30f ), 0.0f, 1.0f );
			float fBM = clamp( 1.0f - ( flEl / 0.24f ), 0.0f, 1.0f );
			float fBC = clamp( 1.0f - ( flEl / 0.18f ), 0.0f, 1.0f );
			float flScr = -gpGlobals->curtime * 12.0f;

			if ( fBO > 0.01f ) SC_DrawWarpBeamMat( pRC, s_pMatBeamOuter, vecMuzzle, vecBeamEnd, camPos, camRight, 1.80f * fBO, 14.0f * fBO, flScr,        70, 155, 255, (unsigned char)( 255.0f * fBO ) );
			if ( fBM > 0.01f ) SC_DrawWarpBeamMat( pRC, s_pMatBeamMid,   vecMuzzle, vecBeamEnd, camPos, camRight, 1.05f * fBM,  8.5f * fBM, flScr * 1.4f, 55, 145, 255, (unsigned char)( 255.0f * fBM ) );
			if ( fBC > 0.01f ) SC_DrawWarpBeamMat( pRC, s_pMatBeamCore,  vecMuzzle, vecBeamEnd, camPos, camRight, 0.50f * fBC,  3.8f * fBC, flScr * 1.8f, 255, 255, 255, (unsigned char)( 255.0f * fBC ) );
		}

		// 3) Energia azul + clarão + núcleo branco resfriando aos poucos na ponta da AR2
		SC_DrawWarpBillboardMat( pRC, s_pMatGlow,   pHaloOut, camRight, camUp, ( 0.30f + flC * 2.35f ) * flKick, 0.0f, 18, 52, 255, (unsigned char)clamp( (int)( 225.0f * flC ), 0, 230 ) );
		SC_DrawWarpBillboardMat( pRC, s_pMatGlow,   pHaloMid, camRight, camUp, ( 0.16f + flC * 1.24f ) * flKick, 0.0f, 72, 138, 255, (unsigned char)clamp( (int)( 242.0f * flC ), 0, 248 ) );
		SC_DrawWarpBillboardMat( pRC, s_pMatMuzzle, pFlare,   camRight, camUp, ( 0.12f + flC * 0.94f ) * flKick, gpGlobals->curtime * 1.6f, 138, 200, 255, (unsigned char)clamp( (int)( 250.0f * flC ), 0, 255 ) );
		SC_DrawWarpBillboardMat( pRC, s_pMatGlow,   pCore,    camRight, camUp, ( 0.10f + flC * 0.64f ) * flKick, 0.0f, 255, 255, 255, (unsigned char)clamp( (int)( 255.0f * flC * flR ), 0, 255 ) );

		if ( effects && flEl < 1.15f )
		{
			float fL = clamp( 1.0f - ( flEl / 1.15f ), 0.0f, 1.0f );
			dlight_t *dl = effects->CL_AllocDlight( 5456688 );
			if ( dl )
			{
				dl->flags = 0; dl->minlight = 0.0f; dl->m_InnerAngle = 0.0f; dl->m_OuterAngle = 0.0f;
				dl->origin = camPos + camFwd * 18.0f;
				dl->color.r = (byte)( 36.0f * fL );
				dl->color.g = (byte)( 105.0f * fL );
				dl->color.b = (byte)( 255.0f * fL );
				dl->color.exponent = 1;
				dl->radius = 165.0f * fL;
				dl->die = gpGlobals->curtime + 0.08f; dl->decay = 0.0f;
			}
		}
	}

	pRC->PopMatrix();
}

struct CSCWarpMuzzleDrawGuard
{
	C_BaseViewModel *m_pVM;
	int m_iFlags;
	CSCWarpMuzzleDrawGuard( C_BaseViewModel *pVM, int iFlags ) : m_pVM( pVM ), m_iFlags( iFlags ) {}
	~CSCWarpMuzzleDrawGuard()
	{
		if ( !( m_iFlags & STUDIO_RENDER ) ) return;
#ifdef STUDIO_SHADOWDEPTHTEXTURE
		if ( m_iFlags & STUDIO_SHADOWDEPTHTEXTURE ) return;
#endif
		SC_DrawAR2WarpCannonVMFX( m_pVM );
	}
};
#endif
""")

view_h_txt = open("game/client/view.h", "r", encoding="utf-8", errors="ignore").read() if os.path.exists("game/client/view.h") else ""
if "CurrentViewForward(" in view_h_txt and "CurrentViewOrigin(" in view_h_txt:
    cam_vec_init = "camPos = CurrentViewOrigin(); camFwd = CurrentViewForward(); camRight = CurrentViewRight(); camUp = CurrentViewUp();"
elif "MainViewForward(" in view_h_txt and "MainViewOrigin(" in view_h_txt:
    cam_vec_init = "camPos = MainViewOrigin(); camFwd = MainViewForward(); camRight = MainViewRight(); camUp = MainViewUp();"
else:
    cam_vec_init = "QAngle _scAng; engine->GetViewAngles( _scAng ); AngleVectors( _scAng, &camFwd, &camRight, &camUp ); camPos = pLocal->EyePosition();"

warp_vm_fx_code = warp_vm_fx_code.replace("__CAM_VECTORS_INIT__", cam_vec_init)

warp_vm_patched = False
for vmf in ("game/client/c_baseviewmodel.cpp", "game/shared/baseviewmodel_shared.cpp"):
    if not os.path.exists(vmf): continue
    with open(vmf, "r", encoding="utf-8", errors="ignore") as f:
        vmt = f.read()
    m_dm = re.search(r'(int\s+(?:C_BaseViewModel|CBaseViewModel)::DrawModel\s*\(\s*int\s+(\w+)\s*\)\s*\{)', vmt)
    if not m_dm: continue
    if "CSCWarpMuzzleDrawGuard" in vmt:
        warp_vm_patched = True
        break
    vm_incs = (
        '#include "KeyValues.h"',
        '#include "view.h"',
        '#include "iefx.h"',
        '#include "dlight.h"',
        '#include "c_baseplayer.h"',
        '#include "engine/ivmodelinfo.h"',
        '#include "materialsystem/imesh.h"',
        '#include "materialsystem/imaterial.h"',
    )
    miss_vm = [inc for inc in vm_incs if inc not in vmt]
    if miss_vm:
        inc_blk = "#ifdef CLIENT_DLL\n" + "\n".join(miss_vm) + "\n#endif\n" if "shared" in vmf else "\n".join(miss_vm) + "\n"
        vmt = vmt.replace('#include "tier0/memdbgon.h"', inc_blk + '#include "tier0/memdbgon.h"', 1) if '#include "tier0/memdbgon.h"' in vmt else inc_blk + vmt
    m_dm2 = re.search(r'(int\s+(?:C_BaseViewModel|CBaseViewModel)::DrawModel\s*\(\s*int\s+(\w+)\s*\)\s*\{)', vmt)
    flg_param = m_dm2.group(2)
    guard_call = f"\n#ifdef CLIENT_DLL\n\tCSCWarpMuzzleDrawGuard _scWarpMuzzleGuard( this, {flg_param} );\n#endif\n"
    vmt = vmt[:m_dm2.start()] + warp_vm_fx_code + "\n" + vmt[m_dm2.start():m_dm2.end()] + guard_call + vmt[m_dm2.end():]
    with open(vmf, "w", encoding="utf-8") as f:
        f.write(vmt)
    print(f"6.5/8 Warp Cannon V24 ViewModel Muzzle FX aplicado em {vmf}.")
    warp_vm_patched = True
    break

if not warp_vm_patched:
    raise RuntimeError("C_BaseViewModel::DrawModel nao encontrado em c_baseviewmodel.cpp ou baseviewmodel_shared.cpp")

print("7/8 HUD azul-ciano ok.")

# =====================================================================
# 7) CLIENTE: TEXTURA PROCEDURAL OLHO CIANO (RAM) + NVG ILUMINADA + BOTOES TOUCH + MOD MENU (V21)
# =====================================================================
# 7A) Textura procedural em RAM com olho azul-ciano exclusivo do Traje Elite (c_baseanimating.cpp)
cba_path = "game/client/c_baseanimating.cpp"
if os.path.exists(cba_path):
    with open(cba_path, "r", encoding="utf-8", errors="ignore") as f:
        cba_txt = f.read()
    if "CSCEliteSuitCyanEyeScope" not in cba_txt:
        cbeh_txt = open("game/client/c_baseentity.h", "r", encoding="utf-8", errors="ignore").read() if os.path.exists("game/client/c_baseentity.h") else ""
        vtfh_txt = open("public/vtf/vtf.h", "r", encoding="utf-8", errors="ignore").read() if os.path.exists("public/vtf/vtf.h") else ""
        rc_check = (
            "( pEnt->GetRenderColorR() != 254 || pEnt->GetRenderColorG() != 255 || pEnt->GetRenderColorB() != 255 )"
            if "GetRenderColorR(" in cbeh_txt
            else "( pEnt->GetRenderColor().r != 254 || pEnt->GetRenderColor().g != 255 || pEnt->GetRenderColor().b != 255 )"
        )
        npc_check = "pEnt->IsNPC()" if "IsNPC(" in cbeh_txt else "pEnt->IsBaseCombatCharacter()"
        mip_cnt_expr = "pVTFTexture->MipCount()" if "MipCount(" in vtfh_txt else "1"
        nomip_flag = "TEXTUREFLAGS_NOMIP" if "TEXTUREFLAGS_NOMIP" in vtfh_txt else "0x00000100"
        cba_incs = (
            '#include "KeyValues.h"',
            '#include "filesystem.h"',
            '#include "materialsystem/imaterial.h"',
            '#include "materialsystem/imaterialvar.h"',
            '#include "materialsystem/itexture.h"',
            '#include "vtf/vtf.h"',
            '#include "bitmap/imageformat.h"',
            '#include "engine/ivmodelrender.h"',
            '#include "engine/ivmodelinfo.h"',
        )
        miss_cba = [inc for inc in cba_incs if inc not in cba_txt]
        if miss_cba:
            inc_c = "\n".join(miss_cba) + "\n"
            cba_txt = cba_txt.replace('#include "tier0/memdbgon.h"', inc_c + '#include "tier0/memdbgon.h"', 1) if '#include "tier0/memdbgon.h"' in cba_txt else inc_c + cba_txt

        cyan_eye_scope = textwrap.dedent(r"""
        static unsigned char *g_pSCCyanRGBA = NULL;
        static int            g_iSCCyanW = 0;
        static int            g_iSCCyanH = 0;
        static int            g_iSCCyanSrcFmt = -1;
        static int            g_iSCCyanPixels = 0;
        static ITexture      *g_pSCCyanEliteTex = NULL;
        static IMaterial     *g_pSCCyanEliteMat = NULL;
        static bool           g_bSCCyanEliteInitTried = false;
        static bool           g_bSCCyanEliteMatValid = false;

        static unsigned short SC_ReadU16LE( const unsigned char *p )
        {
        	return (unsigned short)( (unsigned short)p[0] | ( (unsigned short)p[1] << 8 ) );
        }

        static unsigned int SC_ReadU32LE( const unsigned char *p )
        {
        	return (unsigned int)p[0] | ( (unsigned int)p[1] << 8 ) | ( (unsigned int)p[2] << 16 ) | ( (unsigned int)p[3] << 24 );
        }

        static int SC_CalcVTFImgBytes( int iFmt, int w, int h, int d )
        {
        	if ( w < 1 ) w = 1;
        	if ( h < 1 ) h = 1;
        	if ( d < 1 ) d = 1;
        	if ( iFmt == 13 || iFmt == 20 ) return ( ( w + 3 ) / 4 ) * ( ( h + 3 ) / 4 ) * 8 * d;
        	if ( iFmt == 14 || iFmt == 15 ) return ( ( w + 3 ) / 4 ) * ( ( h + 3 ) / 4 ) * 16 * d;
        	if ( iFmt == 0 || iFmt == 1 || iFmt == 11 || iFmt == 12 || iFmt == 16 ) return w * h * 4 * d;
        	if ( iFmt == 2 || iFmt == 3 ) return w * h * 3 * d;
        	if ( iFmt == 4 || iFmt == 17 ) return w * h * 2 * d;
        	return 0;
        }

        static void SC_DecodeRGB565( unsigned short c, int &r, int &g, int &b )
        {
        	r = ( ( c >> 11 ) & 31 ) * 255 / 31;
        	g = ( ( c >> 5 ) & 63 ) * 255 / 63;
        	b = ( c & 31 ) * 255 / 31;
        }

        static void SC_DecodeDXTColorBlock( const unsigned char *pClr, bool bIsDXT1, int pal[4][3], unsigned int &bits )
        {
        	unsigned short c0 = SC_ReadU16LE( pClr );
        	unsigned short c1 = SC_ReadU16LE( pClr + 2 );
        	bits = SC_ReadU32LE( pClr + 4 );
        	SC_DecodeRGB565( c0, pal[0][0], pal[0][1], pal[0][2] );
        	SC_DecodeRGB565( c1, pal[1][0], pal[1][1], pal[1][2] );
        	if ( !bIsDXT1 || c0 > c1 )
        	{
        		for ( int k = 0; k < 3; k++ )
        		{
        			pal[2][k] = ( 2 * pal[0][k] + pal[1][k] ) / 3;
        			pal[3][k] = ( pal[0][k] + 2 * pal[1][k] ) / 3;
        		}
        	}
        	else
        	{
        		for ( int k = 0; k < 3; k++ )
        		{
        			pal[2][k] = ( pal[0][k] + pal[1][k] ) / 2;
        			pal[3][k] = 0;
        		}
        	}
        }

        static bool SC_DecodeVTFTopMipToRGBA( const unsigned char *p, int nSize )
        {
        	if ( !p || nSize < 64 ) return false;
        	if ( p[0] != 'V' || p[1] != 'T' || p[2] != 'F' || p[3] != 0 ) return false;

        	unsigned int verMin = SC_ReadU32LE( p + 8 );
        	int hdrSize = (int)SC_ReadU32LE( p + 12 );
        	int width   = (int)SC_ReadU16LE( p + 16 );
        	int height  = (int)SC_ReadU16LE( p + 18 );
        	int frames  = (int)SC_ReadU16LE( p + 24 ); if ( frames < 1 ) frames = 1;
        	int hiFmt   = (int)SC_ReadU32LE( p + 52 );
        	int mipCnt  = (int)p[56]; if ( mipCnt < 1 ) mipCnt = 1;
        	int loFmt   = (int)SC_ReadU32LE( p + 57 );
        	int loW     = (int)p[61];
        	int loH     = (int)p[62];
        	int depth   = ( verMin >= 2 && hdrSize >= 65 ) ? (int)SC_ReadU16LE( p + 63 ) : 1;
        	if ( depth < 1 ) depth = 1;
        	if ( width < 16 || height < 16 || width > 2048 || height > 2048 ) return false;

        	int totalHiBytes = 0;
        	for ( int m = 0; m < mipCnt; m++ )
        	{
        		int mw = width >> m; if ( mw < 1 ) mw = 1;
        		int mh = height >> m; if ( mh < 1 ) mh = 1;
        		int md = depth >> m; if ( md < 1 ) md = 1;
        		totalHiBytes += SC_CalcVTFImgBytes( hiFmt, mw, mh, md );
        	}
        	totalHiBytes *= frames;
        	int topMipBytes = SC_CalcVTFImgBytes( hiFmt, width, height, 1 );
        	if ( topMipBytes <= 0 || totalHiBytes < topMipBytes ) return false;

        	int loBytes = ( loW > 0 && loH > 0 && loFmt >= 0 ) ? SC_CalcVTFImgBytes( loFmt, loW, loH, 1 ) : 0;
        	int hiOffset = -1;
        	if ( verMin >= 3 && hdrSize >= 80 )
        	{
        		int nRes = (int)SC_ReadU32LE( p + 68 );
        		for ( int r = 0; r < nRes; r++ )
        		{
        			int ro = 80 + r * 8;
        			if ( ro + 8 > nSize ) break;
        			if ( p[ro] == 0x30 && p[ro + 1] == 0x00 && p[ro + 2] == 0x00 )
        				hiOffset = (int)SC_ReadU32LE( p + ro + 4 );
        		}
        	}
        	if ( hiOffset < 0 ) hiOffset = hdrSize + loBytes;
        	if ( hiOffset + totalHiBytes > nSize && nSize >= hdrSize + totalHiBytes )
        		hiOffset = nSize - totalHiBytes;

        	// Em arquivos VTF os mipmaps ficam do menor para o maior: mip 0 (resolucao total) fica no fim
        	int topOffset = hiOffset + totalHiBytes - ( topMipBytes * frames );
        	if ( topOffset < hdrSize || topOffset + topMipBytes > nSize ) return false;

        	unsigned char *pOut = new unsigned char[width * height * 4];
        	if ( !pOut ) return false;

        	const unsigned char *pSrc = p + topOffset;
        	bool bDecoded = false;

        	if ( hiFmt == 15 || hiFmt == 14 || hiFmt == 13 || hiFmt == 20 )
        	{
        		int bw = ( width + 3 ) / 4;
        		int bh = ( height + 3 ) / 4;
        		int blockBytes = ( hiFmt == 13 || hiFmt == 20 ) ? 8 : 16;
        		bool bIsDXT1 = ( hiFmt == 13 || hiFmt == 20 );

        		for ( int by = 0; by < bh; by++ )
        		{
        			for ( int bx = 0; bx < bw; bx++ )
        			{
        				const unsigned char *blk = pSrc + ( by * bw + bx ) * blockBytes;
        				int apal[8];
        				unsigned long long abits = 0;
        				if ( hiFmt == 15 )
        				{
        					int a0 = blk[0], a1 = blk[1];
        					apal[0] = a0; apal[1] = a1;
        					if ( a0 > a1 )
        					{
        						for ( int k = 1; k <= 6; k++ ) apal[k + 1] = ( ( 7 - k ) * a0 + k * a1 ) / 7;
        					}
        					else
        					{
        						for ( int k = 1; k <= 4; k++ ) apal[k + 1] = ( ( 5 - k ) * a0 + k * a1 ) / 5;
        						apal[6] = 0; apal[7] = 255;
        					}
        					for ( int k = 0; k < 6; k++ )
        						abits |= ( (unsigned long long)blk[2 + k] ) << ( 8 * k );
        				}

        				int cpal[4][3];
        				unsigned int cbits = 0;
        				SC_DecodeDXTColorBlock( bIsDXT1 ? blk : ( blk + 8 ), bIsDXT1, cpal, cbits );

        				for ( int py = 0; py < 4; py++ )
        				{
        					int y = by * 4 + py;
        					if ( y >= height ) continue;
        					for ( int px = 0; px < 4; px++ )
        					{
        						int x = bx * 4 + px;
        						if ( x >= width ) continue;
        						int i = py * 4 + px;
        						int ci = (int)( ( cbits >> ( 2 * i ) ) & 3u );
        						int a = 255;
        						if ( hiFmt == 15 )
        							a = apal[(int)( ( abits >> ( 3 * i ) ) & 7ull )];
        						else if ( hiFmt == 14 )
        						{
        							int nib = ( blk[i / 2] >> ( ( i & 1 ) * 4 ) ) & 0xF;
        							a = nib * 17;
        						}
        						unsigned char *dst = pOut + ( y * width + x ) * 4;
        						dst[0] = (unsigned char)cpal[ci][0];
        						dst[1] = (unsigned char)cpal[ci][1];
        						dst[2] = (unsigned char)cpal[ci][2];
        						dst[3] = (unsigned char)a;
        					}
        				}
        			}
        		}
        		bDecoded = true;
        	}
        	else if ( hiFmt == 0 || hiFmt == 1 || hiFmt == 11 || hiFmt == 12 || hiFmt == 16 )
        	{
        		int iR = ( hiFmt == 0 ) ? 0 : ( ( hiFmt == 11 ) ? 1 : ( ( hiFmt == 1 ) ? 3 : 2 ) );
        		int iG = ( hiFmt == 0 ) ? 1 : ( ( hiFmt == 11 ) ? 2 : ( ( hiFmt == 1 ) ? 2 : 1 ) );
        		int iB = ( hiFmt == 0 ) ? 2 : ( ( hiFmt == 11 ) ? 3 : ( ( hiFmt == 1 ) ? 1 : 0 ) );
        		int iA = ( hiFmt == 0 || hiFmt == 12 ) ? 3 : ( ( hiFmt == 1 || hiFmt == 11 ) ? 0 : -1 );
        		for ( int i = 0; i < width * height; i++ )
        		{
        			const unsigned char *s = pSrc + i * 4;
        			unsigned char *d = pOut + i * 4;
        			d[0] = s[iR]; d[1] = s[iG]; d[2] = s[iB]; d[3] = ( iA >= 0 ) ? s[iA] : 255;
        		}
        		bDecoded = true;
        	}
        	else if ( hiFmt == 2 || hiFmt == 3 )
        	{
        		int iR = ( hiFmt == 2 ) ? 0 : 2;
        		int iB = ( hiFmt == 2 ) ? 2 : 0;
        		for ( int i = 0; i < width * height; i++ )
        		{
        			const unsigned char *s = pSrc + i * 3;
        			unsigned char *d = pOut + i * 4;
        			d[0] = s[iR]; d[1] = s[1]; d[2] = s[iB]; d[3] = 255;
        		}
        		bDecoded = true;
        	}

        	if ( !bDecoded )
        	{
        		delete[] pOut;
        		return false;
        	}

        	// Recolore somente os pixels vermelhos da lente do olho para azul-ciano mantendo armadura e alpha intactos
        	int nCyan = 0;
        	for ( int i = 0; i < width * height; i++ )
        	{
        		unsigned char *px = pOut + i * 4;
        		int r = px[0], g = px[1], b = px[2];
        		int mx = ( g > b ) ? g : b;
        		if ( r > 42 && r > g + 20 && r > b + 20 && ( r * 100 ) > ( mx * 135 ) )
        		{
        			int base = ( g < b ) ? g : b;
        			int excess = r - base;
        			px[0] = (unsigned char)base;
        			px[1] = (unsigned char)clamp( base + (int)( excess * 0.90f ), 0, 255 );
        			px[2] = (unsigned char)clamp( base + excess, 0, 255 );
        			nCyan++;
        		}
        	}

        	if ( g_pSCCyanRGBA ) delete[] g_pSCCyanRGBA;
        	g_pSCCyanRGBA = pOut;
        	g_iSCCyanW = width;
        	g_iSCCyanH = height;
        	g_iSCCyanSrcFmt = hiFmt;
        	g_iSCCyanPixels = nCyan;
        	return ( nCyan > 0 );
        }

        class CSCCyanEliteRegen : public ITextureRegenerator
        {
        public:
        	virtual void RegenerateTextureBits( ITexture *pTexture, IVTFTexture *pVTFTexture, Rect_t *pRect )
        	{
        		if ( !pVTFTexture || !g_pSCCyanRGBA || g_iSCCyanW <= 0 || g_iSCCyanH <= 0 ) return;
        		int nMips = __MIP_CNT_EXPR__;
        		if ( nMips < 1 ) nMips = 1;
        		ImageFormat dstFmt = pVTFTexture->Format();
        		int baseW = pVTFTexture->Width();
        		int baseH = pVTFTexture->Height();

        		for ( int m = 0; m < nMips; m++ )
        		{
        			unsigned char *pDst = pVTFTexture->ImageData( 0, 0, m );
        			if ( !pDst ) continue;
        			int mw = baseW >> m; if ( mw < 1 ) mw = 1;
        			int mh = baseH >> m; if ( mh < 1 ) mh = 1;

        			for ( int y = 0; y < mh; y++ )
        			{
        				int sy = ( y * g_iSCCyanH ) / mh;
        				if ( sy >= g_iSCCyanH ) sy = g_iSCCyanH - 1;
        				for ( int x = 0; x < mw; x++ )
        				{
        					int sx = ( x * g_iSCCyanW ) / mw;
        					if ( sx >= g_iSCCyanW ) sx = g_iSCCyanW - 1;
        					const unsigned char *s = g_pSCCyanRGBA + ( sy * g_iSCCyanW + sx ) * 4;
        					unsigned char r = s[0], g = s[1], b = s[2], a = s[3];

        					if ( dstFmt == IMAGE_FORMAT_RGBA8888 )
        					{
        						unsigned char *d = pDst + ( y * mw + x ) * 4;
        						d[0] = r; d[1] = g; d[2] = b; d[3] = a;
        					}
        					else if ( dstFmt == IMAGE_FORMAT_ABGR8888 )
        					{
        						unsigned char *d = pDst + ( y * mw + x ) * 4;
        						d[0] = a; d[1] = b; d[2] = g; d[3] = r;
        					}
        					else if ( dstFmt == IMAGE_FORMAT_RGB888 )
        					{
        						unsigned char *d = pDst + ( y * mw + x ) * 3;
        						d[0] = r; d[1] = g; d[2] = b;
        					}
        					else if ( dstFmt == IMAGE_FORMAT_BGR888 )
        					{
        						unsigned char *d = pDst + ( y * mw + x ) * 3;
        						d[0] = b; d[1] = g; d[2] = r;
        					}
        					else
        					{
        						// IMAGE_FORMAT_BGRA8888 / BGRX8888
        						unsigned char *d = pDst + ( y * mw + x ) * 4;
        						d[0] = b; d[1] = g; d[2] = r; d[3] = a;
        					}
        				}
        			}
        		}
        	}
        	virtual void Release( void ) {}
        };
        static CSCCyanEliteRegen g_SCCyanEliteRegen;

        void SC_EnsureCyanEliteMaterialReady( void )
        {
        	if ( g_bSCCyanEliteInitTried ) return;
        	if ( !filesystem || !materials ) return;
        	g_bSCCyanEliteInitTried = true;

        	// Limpa arquivos residuais da V17 caso existam no celular
        	if ( filesystem->FileExists( "materials/models/combine_soldier/sc_elite_cyan_v17.vtf", "MOD" ) )
        		filesystem->RemoveFile( "materials/models/combine_soldier/sc_elite_cyan_v17.vtf", "MOD" );
        	if ( filesystem->FileExists( "materials/models/combine_soldier/sc_elite_cyan_v17.vmt", "MOD" ) )
        		filesystem->RemoveFile( "materials/models/combine_soldier/sc_elite_cyan_v17.vmt", "MOD" );

        	static const char *s_szSrcVtfs[2] = {
        		"materials/models/combine_soldier/combine_elite.vtf",
        		"materials/models/combine_soldier/combinesoldiersheet_elite.vtf"
        	};
        	bool bDecoded = false;
        	for ( int i = 0; i < 2; i++ )
        	{
        		FileHandle_t fp = filesystem->Open( s_szSrcVtfs[i], "rb", "GAME" );
        		if ( fp == FILESYSTEM_INVALID_HANDLE ) continue;
        		unsigned int nSize = filesystem->Size( fp );
        		if ( nSize >= 64 && nSize <= 16 * 1024 * 1024 )
        		{
        			unsigned char *pRaw = new unsigned char[nSize];
        			if ( pRaw )
        			{
        				int nRead = filesystem->Read( pRaw, (int)nSize, fp );
        				if ( nRead == (int)nSize )
        					bDecoded = SC_DecodeVTFTopMipToRGBA( pRaw, nRead );
        				delete[] pRaw;
        			}
        		}
        		filesystem->Close( fp );
        		if ( bDecoded ) break;
        	}
        	if ( !bDecoded || !g_pSCCyanRGBA ) return;

        	g_pSCCyanEliteTex = materials->CreateProceduralTexture(
        		"__sc_elite_cyan_tex_v18",
        		TEXTURE_GROUP_MODEL,
        		g_iSCCyanW,
        		g_iSCCyanH,
        		IMAGE_FORMAT_BGRA8888,
        		__NOMIP_FLAG__
        	);
        	if ( !g_pSCCyanEliteTex || g_pSCCyanEliteTex->IsError() ) return;

        	g_pSCCyanEliteTex->IncrementReferenceCount();
        	g_pSCCyanEliteTex->SetTextureRegenerator( &g_SCCyanEliteRegen );
        	g_pSCCyanEliteTex->Download();
        	if ( g_pSCCyanEliteTex->IsError() ) return;

        	KeyValues *kv = new KeyValues( "VertexLitGeneric" );
        	kv->SetString( "$basetexture", "__sc_elite_cyan_tex_v18" );
        	if ( filesystem->FileExists( "materials/models/combine_soldier/combine_elite_normal.vtf", "GAME" ) )
        		kv->SetString( "$bumpmap", "models/combine_soldier/combine_elite_normal" );
        	kv->SetInt( "$model", 1 );
        	kv->SetInt( "$selfillum", 1 );

        	g_pSCCyanEliteMat = materials->CreateMaterial( "__sc_elite_suit_cyan_v18", kv );
        	if ( !g_pSCCyanEliteMat || g_pSCCyanEliteMat->IsErrorMaterial() ) return;

        	g_pSCCyanEliteMat->IncrementReferenceCount();
        	g_pSCCyanEliteMat->Refresh();

        	bool bFound = false;
        	IMaterialVar *pVar = g_pSCCyanEliteMat->FindVar( "$basetexture", &bFound, false );
        	if ( bFound && pVar )
        	{
        		pVar->SetTextureValue( g_pSCCyanEliteTex );
        		ITexture *pCur = pVar->GetTextureValue();
        		if ( pCur && !pCur->IsError() )
        			g_bSCCyanEliteMatValid = true;
        	}
        }

        CON_COMMAND( sc_cyan_status, "Mostra status da textura azul-ciano do Traje Elite" )
        {
        	Msg( "[SuperCombine V18] CyanEye: init=%d valid=%d size=%dx%d srcFmt=%d cyanPx=%d texErr=%d matErr=%d\n",
        		g_bSCCyanEliteInitTried ? 1 : 0,
        		g_bSCCyanEliteMatValid ? 1 : 0,
        		g_iSCCyanW, g_iSCCyanH, g_iSCCyanSrcFmt, g_iSCCyanPixels,
        		( !g_pSCCyanEliteTex || g_pSCCyanEliteTex->IsError() ) ? 1 : 0,
        		( !g_pSCCyanEliteMat || g_pSCCyanEliteMat->IsErrorMaterial() ) ? 1 : 0 );
        }

        struct CSCEliteSuitCyanEyeScope
        {
        	bool m_bOverridden;
        	CSCEliteSuitCyanEyeScope( C_BaseAnimating *pEnt ) : m_bOverridden( false )
        	{
        		if ( !g_bSCCyanEliteMatValid || !g_pSCCyanEliteMat || g_pSCCyanEliteMat->IsErrorMaterial() ) return;
        		if ( !pEnt || !modelrender || !modelinfo || !cvar ) return;
        		if ( pEnt->IsPlayer() || __NPC_CHECK__ ) return;
        		if ( __RC_CHECK__ ) return;
        		static ConVar *s_pCM = NULL;
        		if ( !s_pCM ) s_pCM = cvar->FindVar( "mod_sc_campaign_mode" );
        		if ( !s_pCM || s_pCM->GetInt() != 2 ) return;
        		const model_t *pMdl = pEnt->GetModel();
        		if ( !pMdl ) return;
        		const char *szMdl = modelinfo->GetModelName( pMdl );
        		if ( !szMdl || Q_stristr( szMdl, "combine_super_soldier" ) == NULL ) return;

        		modelrender->ForcedMaterialOverride( g_pSCCyanEliteMat );
        		m_bOverridden = true;
        	}
        	~CSCEliteSuitCyanEyeScope()
        	{
        		if ( m_bOverridden && modelrender )
        			modelrender->ForcedMaterialOverride( NULL );
        	}
        };
        """).replace("__NPC_CHECK__", npc_check).replace("__RC_CHECK__", rc_check).replace("__MIP_CNT_EXPR__", mip_cnt_expr).replace("__NOMIP_FLAG__", nomip_flag)
        cba_new, n_cba = re.subn(
            r'(int\s+C_BaseAnimating::InternalDrawModel\s*\([^)]*\)\s*\{)',
            lambda m: cyan_eye_scope + "\n" + m.group(1) + "\n\tCSCEliteSuitCyanEyeScope _scEliteCyanEye( this );\n",
            cba_txt, count=1
        )
        if n_cba == 0:
            cba_new, n_cba = re.subn(
                r'(int\s+C_BaseAnimating::DrawModel\s*\([^)]*\)\s*\{)',
                lambda m: cyan_eye_scope + "\n" + m.group(1) + "\n\tCSCEliteSuitCyanEyeScope _scEliteCyanEye( this );\n",
                cba_txt, count=1
            )
        if n_cba > 0:
            with open(cba_path, "w", encoding="utf-8") as f:
                f.write(cba_new)
            print("7.2/8 Textura procedural olho azul-ciano aplicada em c_baseanimating.cpp.")

# 7B) Hook direto em touch.cpp para ocultar/exibir botoes Combine sem jamais deleta-los
found_touch_texs = []
touch_cpp_path = None
touch_cpp_txt = ""
for tf in glob.glob("**/touch.cpp", recursive=True):
    touch_cpp_path = tf
    with open(tf, "r", encoding="utf-8", errors="ignore") as f:
        touch_cpp_txt = f.read()
        found_touch_texs = list(dict.fromkeys(re.findall(r'"(vgui/touch/[^"]+)"', touch_cpp_txt)))
    break
def pick_tex(prefs, fallback="vgui/touch/menu"):
    for pref in prefs:
        for t in found_touch_texs:
            if pref in t.lower(): return t
    return found_touch_texs[0] if found_touch_texs else fallback

tex_mod_menu = pick_tex(["menu", "console", "edit"])
tex_shield   = pick_tex(["crouch", "reload", "use", "edit", "menu"])
tex_summon   = pick_tex(["show_weapons", "weapons", "squad", "jump", "menu"])
tex_order    = pick_tex(["squad", "use", "zoom", "attack2", "jump", "menu"])

touch_cpp_hooked = False
if touch_cpp_path and "TOUCH_FL_HIDE" in touch_cpp_txt and "SC_IsTouchBtnHidden" not in touch_cpp_txt:
    touch_h_path = touch_cpp_path[:-4] + ".h"
    touch_all_txt = touch_cpp_txt + ("\n" + open(touch_h_path, "r", encoding="utf-8", errors="ignore").read() if os.path.exists(touch_h_path) else "")
    cmd_field = "command" if re.search(r'(?:->|\.)command\b|\bchar\s+command\s*\[', touch_all_txt) else ("cmd" if re.search(r'(?:->|\.)cmd\b|\bchar\s+cmd\s*\[', touch_all_txt) else "")
    name_field = "name" if re.search(r'(?:->|\.)name\b|\bchar\s+name\s*\[', touch_all_txt) else ""

    if name_field:
        cmd_expr_tmpl = rf'\1\2{cmd_field}' if cmd_field else 'NULL'
        touch_helper = textwrap.dedent(r"""
        extern bool SC_IsSuperCombineActiveForTouch( void );
        static bool SC_TouchStrEq( const char *a, const char *b )
        {
        	if ( !a || !b ) return false;
        	while ( *a && *b )
        	{
        		char ca = ( *a >= 'A' && *a <= 'Z' ) ? ( *a + 32 ) : *a;
        		char cb = ( *b >= 'A' && *b <= 'Z' ) ? ( *b + 32 ) : *b;
        		if ( ca != cb ) return false;
        		a++; b++;
        	}
        	return ( *a == '\0' && *b == '\0' );
        }
        static bool SC_IsTouchBtnHidden( const char *szName, const char *szCmd, int iFlags )
        {
        	bool bIsSc = SC_TouchStrEq( szName, "sc_shield" ) || SC_TouchStrEq( szName, "sc_summon_menu" ) || SC_TouchStrEq( szName, "sc_order" )
        		|| SC_TouchStrEq( szCmd, "sc_shield" ) || SC_TouchStrEq( szCmd, "sc_summon_menu" ) || SC_TouchStrEq( szCmd, "sc_order" );
        	if ( bIsSc )
        		return !SC_IsSuperCombineActiveForTouch();
        	return ( iFlags & TOUCH_FL_HIDE ) != 0;
        }
        """)
        skip_fn_words = ("write", "save", "show", "hide", "add", "remove", "list", "reset", "default", "init", "shutdown", "load", "parse", "config", "edit")
        patched_txt = touch_cpp_txt
        hook_count = 0
        fn_pat = re.compile(r'([A-Za-z_][\w:<>*&\s]*\b([A-Za-z_]\w*)\s*\([^;{}]*\)\s*(?:const\s*)?\{)')
        out_parts = []
        last_end = 0
        for m_fn in fn_pat.finditer(patched_txt):
            if m_fn.start() < last_end:
                continue
            fn_name = m_fn.group(2)
            if fn_name in ("if", "for", "while", "switch", "catch"):
                continue
            b_s = patched_txt.find("{", m_fn.end() - 1)
            depth, i_c = 0, b_s
            while i_c < len(patched_txt):
                if patched_txt[i_c] == "{": depth += 1
                elif patched_txt[i_c] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                i_c += 1
            if depth != 0:
                continue
            fn_body = patched_txt[b_s:i_c + 1]
            if "TOUCH_FL_HIDE" in fn_body and not any(w in fn_name.lower() for w in skip_fn_words):
                new_body, n1 = re.subn(
                    r'FBitSet\s*\(\s*(\w+)(->|\.)flags\s*,\s*TOUCH_FL_HIDE\s*\)',
                    rf'SC_IsTouchBtnHidden( \1\2{name_field}, {cmd_expr_tmpl}, \1\2flags )',
                    fn_body
                )
                new_body, n2 = re.subn(
                    r'(\w+)(->|\.)flags\s*&\s*TOUCH_FL_HIDE\b',
                    rf'SC_IsTouchBtnHidden( \1\2{name_field}, {cmd_expr_tmpl}, \1\2flags )',
                    new_body
                )
                if (n1 + n2) > 0:
                    out_parts.append(patched_txt[last_end:b_s])
                    out_parts.append(new_body)
                    last_end = i_c + 1
                    hook_count += (n1 + n2)
                    print(f"7.5/8 touch.cpp hook em {fn_name} ({n1 + n2} checagens)")
        if hook_count > 0:
            out_parts.append(patched_txt[last_end:])
            patched_txt = "".join(out_parts)
            if '#include "tier0/memdbgon.h"' in patched_txt:
                patched_txt = patched_txt.replace('#include "tier0/memdbgon.h"', '#include "tier0/memdbgon.h"\n' + touch_helper, 1)
            else:
                m_inc_end = list(re.finditer(r'^#include\s+[^\n]+\n', patched_txt, re.M))
                ins_pos = m_inc_end[-1].end() if m_inc_end else 0
                patched_txt = patched_txt[:ins_pos] + touch_helper + "\n" + patched_txt[ins_pos:]
            with open(touch_cpp_path, "w", encoding="utf-8") as f:
                f.write(patched_txt)
            touch_cpp_hooked = True
            print(f"7.5/8 touch.cpp hookado com sucesso ({hook_count} pontos, name={name_field}, cmd={cmd_field}).")
        else:
            print("7.5/8 AVISO: touch.cpp sem pontos de hook TOUCH_FL_HIDE; usando fallback runtime.")

cm_path = "game/client/hl2/clientmode_hlnormal.cpp"
with open(cm_path, "r", encoding="utf-8", errors="ignore") as f:
    cm_txt = f.read()

cm_includes = [
    '#include "ienginevgui.h"', '#include "filesystem.h"', '#include "utlbuffer.h"',
    '#include "iviewrender.h"', '#include "iefx.h"', '#include "dlight.h"',
    '#include "c_baseplayer.h"', '#include "baseviewmodel_shared.h"', '#include "engine/ivmodelinfo.h"', '#include "materialsystem/imaterial.h"',
    '#include "materialsystem/imaterialvar.h"', '#include <vgui/ISurface.h>',
    '#include <vgui/IScheme.h>', '#include <vgui/IVGui.h>',
    '#include <vgui_controls/Frame.h>', '#include <vgui_controls/Button.h>', '#include <vgui_controls/Label.h>',
]
missing_cm = [inc for inc in cm_includes if inc not in cm_txt]
if missing_cm:
    inc_str = "\n".join(missing_cm) + "\n"
    if '#include "tier0/memdbgon.h"' in cm_txt: cm_txt = cm_txt.replace('#include "tier0/memdbgon.h"', inc_str + '#include "tier0/memdbgon.h"', 1)
    elif '#include "cbase.h"' in cm_txt: cm_txt = cm_txt.replace('#include "cbase.h"', '#include "cbase.h"\n' + inc_str, 1)
    else: cm_txt = inc_str + cm_txt

if "class CModMenuFrame" not in cm_txt:
    client_all_code = textwrap.dedent(r"""
    extern void  SC_ClearEliteVMCache( void );
    extern void  SC_EnsureCyanEliteMaterialReady( void );
    static bool  SC_GetCvarBool( const char *szName )  { ConVar *v = cvar ? cvar->FindVar( szName ) : NULL; return v ? v->GetBool() : false; }
    static int   SC_GetCvarInt( const char *szName )   { ConVar *v = cvar ? cvar->FindVar( szName ) : NULL; return v ? v->GetInt() : 0; }
    static float SC_GetCvarFloat( const char *szName ) { ConVar *v = cvar ? cvar->FindVar( szName ) : NULL; return v ? v->GetFloat() : 0.0f; }
    static ConVar mod_sc_nvg_level( "mod_sc_nvg_level", "1.0", FCVAR_ARCHIVE, "Intensidade da Visao Noturna Combine (0.2 a 2.5)" );

    class CModToggleButton : public vgui::Button
    {
    	DECLARE_CLASS_SIMPLE( CModToggleButton, vgui::Button );
    public:
    	bool m_bActive, m_bIsCloseBtn, m_bLocked;
    	Color m_OnColor;
    	CModToggleButton( vgui::Panel *parent, const char *name, const char *text, vgui::Panel *target, const char *cmd, Color onColor, bool isClose = false )
    		: BaseClass( parent, name, text, target, cmd ), m_bActive( false ), m_bIsCloseBtn( isClose ), m_bLocked( false ), m_OnColor( onColor )
    	{ SetPaintBackgroundEnabled( true ); SetPaintBorderEnabled( false ); SetContentAlignment( vgui::Label::a_center ); }
    	virtual void ApplySchemeSettings( vgui::IScheme *pScheme )
    	{
    		BaseClass::ApplySchemeSettings( pScheme );
    		Color w( 255, 255, 255, 255 ), z( 0, 0, 0, 0 );
    		SetFgColor( w ); SetDefaultColor( w, z ); SetArmedColor( w, z ); SetDepressedColor( w, z );
    	}
    	virtual void PaintBackground( void )
    	{
    		int w, h; GetSize( w, h );
    		Color bg = m_bIsCloseBtn ? ( IsDepressed() ? Color(130,42,42,245) : Color(85,30,30,235) )
    			: ( m_bLocked ? Color(28,30,36,200) : ( m_bActive ? m_OnColor : ( IsDepressed() ? Color(68,72,82,245) : Color(38,42,52,235) ) ) );
    		Color bd = m_bIsCloseBtn ? Color(220,95,95,255) : ( m_bLocked ? Color(75,80,90,180) : ( m_bActive ? Color(170,245,255,255) : Color(125,135,155,220) ) );
    		vgui::surface()->DrawSetColor( bg ); vgui::surface()->DrawFilledRect( 0, 0, w, h );
    		vgui::surface()->DrawSetColor( bd ); vgui::surface()->DrawOutlinedRect( 0, 0, w, h ); vgui::surface()->DrawOutlinedRect( 1, 1, w - 1, h - 1 );
    	}
    };

    class CModMenuFrame : public vgui::Frame
    {
    	DECLARE_CLASS_SIMPLE( CModMenuFrame, vgui::Frame );
    public:
    	CModToggleButton *m_pBtnWarp, *m_pBtnArmor, *m_pBtnAmmo, *m_pBtnAmmo2, *m_pBtnClose;
    	vgui::HFont m_hBtnFont;
    	CModMenuFrame( vgui::VPANEL parent ) : BaseClass( NULL, "ModMenuFrame" ), m_hBtnFont( vgui::INVALID_FONT )
    	{
    		SetParent( parent ); SetTitle( "MOD MENU", true ); SetSizeable( false ); SetMoveable( true );
    		SetCloseButtonVisible( true ); SetMinimizeButtonVisible( false ); SetMaximizeButtonVisible( false ); SetMenuButtonVisible( false );
    		SetDeleteSelfOnClose( false ); SetProportional( false ); SetScheme( "ClientScheme" );
    		m_pBtnWarp  = new CModToggleButton( this, "BtnWarp",  "Warp Cannon: OFF",     this, "toggle_warp",  Color( 22, 105, 215, 242 ) );
    		m_pBtnArmor = new CModToggleButton( this, "BtnArmor", "Infinite Armor: OFF",  this, "toggle_armor", Color( 28, 138, 72, 242 ) );
    		m_pBtnAmmo  = new CModToggleButton( this, "BtnAmmo",  "Infinite Ammo: OFF",   this, "toggle_ammo",  Color( 185, 118, 22, 242 ) );
    		m_pBtnAmmo2 = new CModToggleButton( this, "BtnAmmo2", "Infinite Ammo 2: OFF", this, "toggle_ammo2", Color( 135, 72, 205, 242 ) );
    		m_pBtnClose = new CModToggleButton( this, "BtnClose", "FECHAR",               this, "close_mod",    Color( 85, 30, 30, 235 ), true );
    		SetVisible( false ); SetMouseInputEnabled( false ); SetKeyBoardInputEnabled( false );
    	}
    	virtual void ApplySchemeSettings( vgui::IScheme *pScheme )
    	{
    		BaseClass::ApplySchemeSettings( pScheme ); SetBgColor( Color( 16, 20, 28, 238 ) );
    		m_hBtnFont = pScheme->GetFont( "Trebuchet24", true );
    		if ( !m_hBtnFont ) m_hBtnFont = pScheme->GetFont( "HudHintTextLarge", true );
    		if ( !m_hBtnFont ) m_hBtnFont = pScheme->GetFont( "DefaultLarge", true );
    		if ( !m_hBtnFont ) m_hBtnFont = pScheme->GetFont( "Default", true );
    		if ( m_hBtnFont ) { m_pBtnWarp->SetFont( m_hBtnFont ); m_pBtnArmor->SetFont( m_hBtnFont ); m_pBtnAmmo->SetFont( m_hBtnFont ); m_pBtnAmmo2->SetFont( m_hBtnFont ); m_pBtnClose->SetFont( m_hBtnFont ); }
    	}
    	virtual void PaintBackground( void )
    	{
    		int w, h; GetSize( w, h );
    		vgui::surface()->DrawSetColor( Color( 14, 18, 26, 238 ) ); vgui::surface()->DrawFilledRect( 0, 0, w, h );
    		vgui::surface()->DrawSetColor( Color( 45, 170, 255, 230 ) ); vgui::surface()->DrawOutlinedRect( 0, 0, w, h ); vgui::surface()->DrawOutlinedRect( 1, 1, w - 1, h - 1 );
    	}
    	void ToggleCvar( const char *szName )
    	{
    		bool bNew = !SC_GetCvarBool( szName );
    		ConVar *pVar = cvar ? cvar->FindVar( szName ) : NULL;
    		if ( pVar ) pVar->SetValue( bNew ? 1 : 0 );
    		char szCmd[128]; Q_snprintf( szCmd, sizeof(szCmd), "%s %d\n", szName, bNew ? 1 : 0 );
    		engine->ClientCmd_Unrestricted( szCmd );
    		vgui::surface()->PlaySound( "UI/buttonclick.wav" );
    		RefreshButtons();
    	}
    	void RefreshButtons( void )
    	{
    		bool bW = SC_GetCvarBool("mod_warp_cannon"), bAr = SC_GetCvarBool("mod_infinite_armor"), bA1 = SC_GetCvarBool("mod_infinite_ammo"), bA2 = SC_GetCvarBool("mod_infinite_ammo2");
    		m_pBtnWarp->m_bActive = bW; m_pBtnArmor->m_bActive = bAr; m_pBtnAmmo->m_bActive = bA1; m_pBtnAmmo2->m_bActive = bA2;
    		m_pBtnWarp->SetText( bW ? "Warp Cannon: ON" : "Warp Cannon: OFF" );
    		m_pBtnArmor->SetText( bAr ? "Infinite Armor: ON" : "Infinite Armor: OFF" );
    		m_pBtnAmmo->SetText( bA1 ? "Infinite Ammo: ON" : "Infinite Ammo: OFF" );
    		m_pBtnAmmo2->SetText( bA2 ? "Infinite Ammo 2: ON" : "Infinite Ammo 2: OFF" );
    	}
    	void UpdateLayout( void )
    	{
    		int sw, sh; vgui::surface()->GetScreenSize( sw, sh );
    		int fw = clamp( (int)( sh * 0.80f ), 320, sw - 40 ), fh = clamp( (int)( sh * 0.84f ), 300, sh - 24 );
    		SetBounds( ( sw - fw ) / 2, ( sh - fh ) / 2, fw, fh );
    		int padX = clamp( fw / 14, 14, 36 ), topY = clamp( fh / 8, 34, 56 ), gapY = clamp( fh / 34, 6, 14 ), btnW = fw - padX * 2, btnH = ( fh - topY - gapY * 6 ) / 5;
    		m_pBtnWarp->SetBounds( padX, topY + ( btnH + gapY ) * 0, btnW, btnH );
    		m_pBtnArmor->SetBounds( padX, topY + ( btnH + gapY ) * 1, btnW, btnH );
    		m_pBtnAmmo->SetBounds( padX, topY + ( btnH + gapY ) * 2, btnW, btnH );
    		m_pBtnAmmo2->SetBounds( padX, topY + ( btnH + gapY ) * 3, btnW, btnH );
    		m_pBtnClose->SetBounds( padX, topY + ( btnH + gapY ) * 4, btnW, btnH );
    	}
    	void OpenMenu( void ) { UpdateLayout(); RefreshButtons(); MakePopup(); SetMouseInputEnabled( true ); SetKeyBoardInputEnabled( false ); Activate(); }
    	void CloseMenu( void ) { SetVisible( false ); SetMouseInputEnabled( false ); SetKeyBoardInputEnabled( false ); }
    	virtual void OnClose( void ) { CloseMenu(); }
    	virtual void OnCommand( const char *command )
    	{
    		if ( !Q_stricmp( command, "toggle_warp" ) )  { ToggleCvar( "mod_warp_cannon" ); return; }
    		if ( !Q_stricmp( command, "toggle_armor" ) ) { ToggleCvar( "mod_infinite_armor" ); return; }
    		if ( !Q_stricmp( command, "toggle_ammo" ) )  { ToggleCvar( "mod_infinite_ammo" ); return; }
    		if ( !Q_stricmp( command, "toggle_ammo2" ) ) { ToggleCvar( "mod_infinite_ammo2" ); return; }
    		if ( !Q_stricmp( command, "close_mod" ) )    { CloseMenu(); return; }
    		BaseClass::OnCommand( command );
    	}
    };

    class CSCSummonMenuFrame : public vgui::Frame
    {
    	DECLARE_CLASS_SIMPLE( CSCSummonMenuFrame, vgui::Frame );
    public:
    	CModToggleButton *m_pBtnElites, *m_pBtnStrider, *m_pBtnGunship, *m_pBtnManhacks, *m_pBtnDissolve, *m_pBtnClose;
    	vgui::HFont m_hBtnFont;
    	CSCSummonMenuFrame( vgui::VPANEL parent ) : BaseClass( NULL, "SCSummonMenuFrame" ), m_hBtnFont( vgui::INVALID_FONT )
    	{
    		SetParent( parent ); SetTitle( "INVOCACOES COMBINE (0/2)", true ); SetSizeable( false ); SetMoveable( true );
    		SetCloseButtonVisible( true ); SetMinimizeButtonVisible( false ); SetMaximizeButtonVisible( false ); SetMenuButtonVisible( false );
    		SetDeleteSelfOnClose( false ); SetProportional( false ); SetScheme( "ClientScheme" );
    		m_pBtnElites   = new CModToggleButton( this, "BtnElites",   "2 Elite Soldiers",       this, "sum_elite",    Color( 16, 120, 210, 242 ) );
    		m_pBtnStrider  = new CModToggleButton( this, "BtnStrider",  "1 Strider",              this, "sum_strider",  Color( 16, 120, 210, 242 ) );
    		m_pBtnGunship  = new CModToggleButton( this, "BtnGunship",  "1 Gunship",              this, "sum_gunship",  Color( 16, 120, 210, 242 ) );
    		m_pBtnManhacks = new CModToggleButton( this, "BtnManhacks", "4 Manhacks",             this, "sum_manhacks", Color( 16, 120, 210, 242 ) );
    		m_pBtnDissolve = new CModToggleButton( this, "BtnDissolve", "Desintegrar Invocacoes", this, "sum_dissolve", Color( 190, 95, 22, 242 ) );
    		m_pBtnClose    = new CModToggleButton( this, "BtnClose",    "FECHAR",                 this, "sum_close",    Color( 85, 30, 30, 235 ), true );
    		SetVisible( false ); SetMouseInputEnabled( false ); SetKeyBoardInputEnabled( false );
    	}
    	virtual void ApplySchemeSettings( vgui::IScheme *pScheme )
    	{
    		BaseClass::ApplySchemeSettings( pScheme ); SetBgColor( Color( 10, 18, 28, 240 ) );
    		m_hBtnFont = pScheme->GetFont( "Trebuchet24", true );
    		if ( !m_hBtnFont ) m_hBtnFont = pScheme->GetFont( "HudHintTextLarge", true );
    		if ( !m_hBtnFont ) m_hBtnFont = pScheme->GetFont( "DefaultLarge", true );
    		if ( !m_hBtnFont ) m_hBtnFont = pScheme->GetFont( "Default", true );
    		if ( m_hBtnFont ) { m_pBtnElites->SetFont( m_hBtnFont ); m_pBtnStrider->SetFont( m_hBtnFont ); m_pBtnGunship->SetFont( m_hBtnFont ); m_pBtnManhacks->SetFont( m_hBtnFont ); m_pBtnDissolve->SetFont( m_hBtnFont ); m_pBtnClose->SetFont( m_hBtnFont ); }
    	}
    	virtual void PaintBackground( void )
    	{
    		int w, h; GetSize( w, h );
    		vgui::surface()->DrawSetColor( Color( 10, 18, 28, 242 ) ); vgui::surface()->DrawFilledRect( 0, 0, w, h );
    		vgui::surface()->DrawSetColor( Color( 0, 220, 255, 240 ) ); vgui::surface()->DrawOutlinedRect( 0, 0, w, h ); vgui::surface()->DrawOutlinedRect( 1, 1, w - 1, h - 1 );
    	}
    	void RefreshState( void )
    	{
    		int iCount = SC_GetCvarInt( "mod_sc_summon_count" );
    		bool bFull = ( iCount >= 2 );
    		char szTitle[64]; Q_snprintf( szTitle, sizeof(szTitle), "INVOCACOES COMBINE (%d/2)", iCount ); SetTitle( szTitle, true );
    		m_pBtnElites->m_bActive = m_pBtnStrider->m_bActive = m_pBtnGunship->m_bActive = m_pBtnManhacks->m_bActive = !bFull;
    		m_pBtnElites->m_bLocked = m_pBtnStrider->m_bLocked = m_pBtnGunship->m_bLocked = m_pBtnManhacks->m_bLocked = bFull;
    		m_pBtnDissolve->m_bActive = ( iCount > 0 );
    	}
    	void UpdateLayout( void )
    	{
    		int sw, sh; vgui::surface()->GetScreenSize( sw, sh );
    		int fw = clamp( (int)( sh * 0.84f ), 330, sw - 36 ), fh = clamp( (int)( sh * 0.90f ), 320, sh - 20 );
    		SetBounds( ( sw - fw ) / 2, ( sh - fh ) / 2, fw, fh );
    		int padX = clamp( fw / 14, 14, 34 ), topY = clamp( fh / 9, 32, 52 ), gapY = clamp( fh / 42, 5, 12 ), btnW = fw - padX * 2, btnH = ( fh - topY - gapY * 7 ) / 6;
    		m_pBtnElites->SetBounds( padX, topY + ( btnH + gapY ) * 0, btnW, btnH );
    		m_pBtnStrider->SetBounds( padX, topY + ( btnH + gapY ) * 1, btnW, btnH );
    		m_pBtnGunship->SetBounds( padX, topY + ( btnH + gapY ) * 2, btnW, btnH );
    		m_pBtnManhacks->SetBounds( padX, topY + ( btnH + gapY ) * 3, btnW, btnH );
    		m_pBtnDissolve->SetBounds( padX, topY + ( btnH + gapY ) * 4, btnW, btnH );
    		m_pBtnClose->SetBounds( padX, topY + ( btnH + gapY ) * 5, btnW, btnH );
    	}
    	void OpenMenu( void ) { UpdateLayout(); RefreshState(); MakePopup(); SetMouseInputEnabled( true ); SetKeyBoardInputEnabled( false ); Activate(); }
    	void CloseMenu( void ) { SetVisible( false ); SetMouseInputEnabled( false ); SetKeyBoardInputEnabled( false ); }
    	virtual void OnClose( void ) { CloseMenu(); }
    	virtual void OnCommand( const char *command )
    	{
    		if ( !Q_stricmp( command, "sum_elite" ) )    { engine->ClientCmd_Unrestricted( "sc_summon elite\n" ); CloseMenu(); return; }
    		if ( !Q_stricmp( command, "sum_strider" ) )  { engine->ClientCmd_Unrestricted( "sc_summon strider\n" ); CloseMenu(); return; }
    		if ( !Q_stricmp( command, "sum_gunship" ) )  { engine->ClientCmd_Unrestricted( "sc_summon gunship\n" ); CloseMenu(); return; }
    		if ( !Q_stricmp( command, "sum_manhacks" ) ) { engine->ClientCmd_Unrestricted( "sc_summon manhacks\n" ); CloseMenu(); return; }
    		if ( !Q_stricmp( command, "sum_dissolve" ) ) { engine->ClientCmd_Unrestricted( "sc_unsummon\n" ); CloseMenu(); return; }
    		if ( !Q_stricmp( command, "sum_close" ) )    { CloseMenu(); return; }
    		BaseClass::OnCommand( command );
    	}
    };

    class CSCOverlayPanel : public vgui::Panel
    {
    	DECLARE_CLASS_SIMPLE( CSCOverlayPanel, vgui::Panel );
    public:
    	vgui::HFont m_hHudFont;
    	CSCOverlayPanel( vgui::VPANEL parent ) : BaseClass( NULL, "SCOverlayPanel" ), m_hHudFont( vgui::INVALID_FONT )
    	{
    		SetParent( parent ); SetScheme( "ClientScheme" );
    		SetPaintBackgroundEnabled( false ); SetPaintBorderEnabled( false );
    		SetMouseInputEnabled( false ); SetKeyBoardInputEnabled( false );
    		SetZPos( -100 ); SetVisible( false );
    	}
    	virtual void ApplySchemeSettings( vgui::IScheme *pScheme )
    	{
    		BaseClass::ApplySchemeSettings( pScheme );
    		m_hHudFont = pScheme->GetFont( "HudHintTextSmall", true );
    		if ( !m_hHudFont ) m_hHudFont = pScheme->GetFont( "HudSelectionText", true );
    		if ( !m_hHudFont ) m_hHudFont = pScheme->GetFont( "DefaultSmall", true );
    		if ( !m_hHudFont ) m_hHudFont = pScheme->GetFont( "Default", true );
    	}
    	virtual void Paint( void )
    	{
    		if ( !SC_GetCvarBool( "mod_super_combine" ) ) return;
    		int sw, sh; vgui::surface()->GetScreenSize( sw, sh ); SetBounds( 0, 0, sw, sh );

    		if ( SC_GetCvarBool( "mod_sc_nvg" ) )
    		{
    			vgui::surface()->DrawSetColor( Color( 35, 165, 240, 12 ) ); vgui::surface()->DrawFilledRect( 0, 0, sw, sh );
    			int m = clamp( sh / 24, 14, 28 ), len = clamp( sh / 14, 24, 48 );
    			vgui::surface()->DrawSetColor( Color( 100, 220, 255, 95 ) );
    			vgui::surface()->DrawFilledRect( m, m, m + len, m + 3 ); vgui::surface()->DrawFilledRect( m, m, m + 3, m + len );
    			vgui::surface()->DrawFilledRect( sw - m - len, m, sw - m, m + 3 ); vgui::surface()->DrawFilledRect( sw - m - 3, m, sw - m, m + len );
    		}

    		bool bShield = SC_GetCvarBool( "mod_sc_shield" );
    		bool bDepleted = SC_GetCvarBool( "mod_sc_shield_depleted" );
    		float flEnergy = clamp( SC_GetCvarFloat( "mod_sc_shield_energy" ), 0.0f, 100.0f );

    		if ( bShield || bDepleted || flEnergy < 99.5f )
    		{
    			int boxW = clamp( (int)( sh * 0.34f ), 180, (int)( sw * 0.25f ) );
    			int boxH = clamp( (int)( sh * 0.088f ), 44, 78 );
    			int boxX = clamp( (int)( sw * 0.165f ), 150, sw - boxW - 20 );
    			int boxY = (int)( sh * 0.775f );

    			float flPulse = bDepleted ? ( 0.65f + 0.35f * sinf( gpGlobals->curtime * 10.0f ) ) : 1.0f;
    			Color mainCol = bDepleted ? Color( 255, 68, 42, (int)( 245.0f * flPulse ) ) : Color( 0, 224, 255, 245 );
    			Color dimCol  = bDepleted ? Color( 160, 35, 25, 65 ) : Color( 0, 145, 185, 55 );
    			Color brdCol  = bDepleted ? Color( 255, 75, 48, 120 ) : Color( 0, 210, 255, 85 );

    			vgui::surface()->DrawSetColor( Color( 0, 0, 0, 118 ) );
    			vgui::surface()->DrawFilledRect( boxX, boxY, boxX + boxW, boxY + boxH );
    			vgui::surface()->DrawSetColor( brdCol );
    			vgui::surface()->DrawOutlinedRect( boxX, boxY, boxX + boxW, boxY + boxH );

    			int padX = clamp( boxW / 18, 8, 16 );
    			int padY = clamp( boxH / 7, 5, 10 );

    			if ( m_hHudFont )
    			{
    				static const wchar_t kLabel[] = L"ENERGIA DO ESCUDO";
    				vgui::surface()->DrawSetTextFont( m_hHudFont );
    				vgui::surface()->DrawSetTextColor( mainCol );
    				vgui::surface()->DrawSetTextPos( boxX + padX, boxY + padY );
    				vgui::surface()->DrawPrintText( kLabel, (int)( sizeof(kLabel) / sizeof(wchar_t) ) - 1 );
    			}

    			const int kChunks = 10;
    			int barX = boxX + padX;
    			int barW = boxW - ( padX * 2 );
    			int barH = clamp( (int)( boxH * 0.28f ), 9, 22 );
    			int barY = boxY + boxH - padY - barH;
    			int gap = clamp( barW / 42, 3, 6 );
    			int chunkW = ( barW - gap * ( kChunks - 1 ) ) / kChunks;
    			float flExact = ( flEnergy / 100.0f ) * (float)kChunks;

    			for ( int i = 0; i < kChunks; i++ )
    			{
    				int cx = barX + i * ( chunkW + gap );
    				vgui::surface()->DrawSetColor( dimCol );
    				vgui::surface()->DrawFilledRect( cx, barY, cx + chunkW, barY + barH );

    				float flFrac = clamp( flExact - (float)i, 0.0f, 1.0f );
    				if ( flFrac > 0.01f )
    				{
    					int fillW = (int)( chunkW * flFrac + 0.5f );
    					if ( fillW > 0 )
    					{
    						vgui::surface()->DrawSetColor( mainCol );
    						vgui::surface()->DrawFilledRect( cx, barY, cx + fillW, barY + barH );
    					}
    				}
    			}
    		}
    	}
    };

    static float g_flSCCampaignAskBlockUntil = 0.0f;

    class CSCCampaignModeFrame : public vgui::Frame
    {
    	DECLARE_CLASS_SIMPLE( CSCCampaignModeFrame, vgui::Frame );
    public:
    	vgui::Label *m_pLblInfo, *m_pLblHint;
    	CModToggleButton *m_pBtnNormal, *m_pBtnCombine;
    	vgui::HFont m_hBtnFont, m_hInfoFont;
    	CSCCampaignModeFrame( vgui::VPANEL parent ) : BaseClass( NULL, "SCCampaignModeFrame" ), m_hBtnFont( vgui::INVALID_FONT ), m_hInfoFont( vgui::INVALID_FONT )
    	{
    		SetParent( parent ); SetTitle( "MODO DA CAMPANHA (SAVE)", true ); SetSizeable( false ); SetMoveable( false );
    		SetCloseButtonVisible( false ); SetMinimizeButtonVisible( false ); SetMaximizeButtonVisible( false ); SetMenuButtonVisible( false );
    		SetDeleteSelfOnClose( false ); SetProportional( false ); SetScheme( "ClientScheme" );
    		m_pLblInfo    = new vgui::Label( this, "LblInfo", "Escolha o modo permanente para este save:" );
    		m_pLblHint    = new vgui::Label( this, "LblHint", "Super Combine ativa ao vestir o Traje Elite no laboratorio." );
    		m_pLblInfo->SetContentAlignment( vgui::Label::a_center );
    		m_pLblHint->SetContentAlignment( vgui::Label::a_center );
    		m_pBtnNormal  = new CModToggleButton( this, "BtnNormal",  "GORDON FREEMAN (Normal)",     this, "pick_normal",  Color( 205, 118, 22, 242 ) );
    		m_pBtnCombine = new CModToggleButton( this, "BtnCombine", "SUPER COMBINE (Traje Elite)", this, "pick_combine", Color( 16, 132, 220, 242 ) );
    		m_pBtnNormal->m_bActive = true;
    		m_pBtnCombine->m_bActive = true;
    		SetVisible( false ); SetMouseInputEnabled( false ); SetKeyBoardInputEnabled( false );
    	}
    	virtual void ApplySchemeSettings( vgui::IScheme *pScheme )
    	{
    		BaseClass::ApplySchemeSettings( pScheme ); SetBgColor( Color( 10, 16, 26, 244 ) );
    		m_hBtnFont = pScheme->GetFont( "Trebuchet24", true );
    		if ( !m_hBtnFont ) m_hBtnFont = pScheme->GetFont( "HudHintTextLarge", true );
    		if ( !m_hBtnFont ) m_hBtnFont = pScheme->GetFont( "DefaultLarge", true );
    		if ( !m_hBtnFont ) m_hBtnFont = pScheme->GetFont( "Default", true );
    		m_hInfoFont = pScheme->GetFont( "HudHintTextSmall", true );
    		if ( !m_hInfoFont ) m_hInfoFont = pScheme->GetFont( "Default", true );
    		if ( m_hBtnFont ) { m_pBtnNormal->SetFont( m_hBtnFont ); m_pBtnCombine->SetFont( m_hBtnFont ); }
    		if ( m_hInfoFont ) { m_pLblInfo->SetFont( m_hInfoFont ); m_pLblHint->SetFont( m_hInfoFont ); }
    		m_pLblInfo->SetFgColor( Color( 230, 242, 255, 255 ) );
    		m_pLblHint->SetFgColor( Color( 145, 215, 245, 235 ) );
    	}
    	virtual void PaintBackground( void )
    	{
    		int w, h; GetSize( w, h );
    		vgui::surface()->DrawSetColor( Color( 10, 16, 26, 244 ) ); vgui::surface()->DrawFilledRect( 0, 0, w, h );
    		vgui::surface()->DrawSetColor( Color( 0, 215, 255, 240 ) ); vgui::surface()->DrawOutlinedRect( 0, 0, w, h ); vgui::surface()->DrawOutlinedRect( 1, 1, w - 1, h - 1 );
    	}
    	void UpdateLayout( void )
    	{
    		int sw, sh; vgui::surface()->GetScreenSize( sw, sh );
    		int fw = clamp( (int)( sh * 0.96f ), 360, sw - 36 ), fh = clamp( (int)( sh * 0.66f ), 250, sh - 36 );
    		SetBounds( ( sw - fw ) / 2, ( sh - fh ) / 2, fw, fh );
    		int padX = clamp( fw / 16, 14, 34 );
    		int topY = clamp( fh / 7, 34, 52 );
    		int lblH = clamp( fh / 9, 22, 34 );
    		int gapY = clamp( fh / 22, 8, 16 );
    		int btnW = fw - padX * 2;
    		int btnH = clamp( ( fh - topY - ( lblH * 2 ) - ( gapY * 4 ) ) / 2, 42, 92 );
    		m_pLblInfo->SetBounds( padX, topY, btnW, lblH );
    		m_pBtnNormal->SetBounds( padX, topY + lblH + gapY, btnW, btnH );
    		m_pBtnCombine->SetBounds( padX, topY + lblH + gapY + btnH + gapY, btnW, btnH );
    		m_pLblHint->SetBounds( padX, topY + lblH + gapY + ( btnH + gapY ) * 2, btnW, lblH );
    	}
    	void OpenMenu( void ) { UpdateLayout(); MakePopup(); SetMouseInputEnabled( true ); SetKeyBoardInputEnabled( false ); Activate(); }
    	void CloseMenu( void ) { SetVisible( false ); SetMouseInputEnabled( false ); SetKeyBoardInputEnabled( false ); }
    	virtual void OnCommand( const char *command )
    	{
    		if ( !Q_stricmp( command, "pick_normal" ) )
    		{
    			g_flSCCampaignAskBlockUntil = gpGlobals->curtime + 1.5f;
    			engine->ClientCmd_Unrestricted( "sc_choose_mode normal\n" );
    			vgui::surface()->PlaySound( "UI/buttonclick.wav" );
    			CloseMenu();
    			return;
    		}
    		if ( !Q_stricmp( command, "pick_combine" ) )
    		{
    			g_flSCCampaignAskBlockUntil = gpGlobals->curtime + 1.5f;
    			engine->ClientCmd_Unrestricted( "sc_choose_mode combine\n" );
    			vgui::surface()->PlaySound( "UI/buttonclick.wav" );
    			CloseMenu();
    			return;
    		}
    		BaseClass::OnCommand( command );
    	}
    };

    static CModMenuFrame *g_pModMenuFrame = NULL;
    static CSCSummonMenuFrame *g_pSCSummonFrame = NULL;
    static CSCCampaignModeFrame *g_pSCCampaignFrame = NULL;
    static CSCOverlayPanel *g_pSCOverlay = NULL;
    static bool g_bAllTouchBtnsChecked = false, g_bSCArmMatApplied = false, g_bSCArmOrigSaved = false;
    static bool g_bModMenuBootResetDone = false, g_bWasInActiveMap = false;
    static float g_flSCLevelReadyTime = 0.0f;
    static int g_iSCCombineBtnsVis = -1;

    static bool SC_IsBackgroundMapNow( void )
    {
    	if ( !engine ) return true;
    	const char *szLvl = engine->GetLevelName();
    	return ( szLvl && szLvl[0] && Q_stristr( szLvl, "background" ) != NULL );
    }

    static bool SC_IsInActiveGame( void )
    {
    	if ( !engine || !engine->IsConnected() || !engine->IsInGame() ) return false;
    	if ( SC_IsBackgroundMapNow() ) return false;
    	return true;
    }

    bool SC_IsSuperCombineActiveForTouch( void )
    {
    	return SC_IsInActiveGame() && SC_GetCvarBool( "mod_super_combine" );
    }

    static void SC_ResetModMenuCvars( bool bWriteConfig )
    {
    	static const char *s_szModCvars[4] = { "mod_warp_cannon", "mod_infinite_armor", "mod_infinite_ammo", "mod_infinite_ammo2" };
    	for ( int i = 0; i < 4; i++ )
    	{
    		ConVar *pVar = cvar ? cvar->FindVar( s_szModCvars[i] ) : NULL;
    		if ( pVar ) pVar->SetValue( 0 );
    	}
    	if ( engine )
    	{
    		engine->ClientCmd_Unrestricted( "mod_warp_cannon 0; mod_infinite_armor 0; mod_infinite_ammo 0; mod_infinite_ammo2 0\n" );
    		if ( bWriteConfig )
    			engine->ClientCmd_Unrestricted( "host_writeconfig\n" );
    	}
    	if ( g_pModMenuFrame )
    		g_pModMenuFrame->RefreshButtons();
    }
    static float g_flOrigHandColor[3] = { 1, 1, 1 }, g_flOrigHandEnv[3] = { 1, 1, 1 };
    static ConVar mod_sc_btns_v1( "mod_sc_btns_v1", "0", FCVAR_ARCHIVE, "Criacao unica dos botoes" );
    static ConVar mod_sc_order_btn_v1( "mod_sc_order_btn_v1", "0", FCVAR_ARCHIVE, "Criacao unica do botao de ordem" );
    static ConVar mod_sc_btns_v15( "mod_sc_btns_v15", "0", FCVAR_ARCHIVE, "Migracao V15 sem botao sc_toggle" );
    static ConVar mod_sc_btns_v16( "mod_sc_btns_v16", "0", FCVAR_ARCHIVE, "Restauracao V16 dos botoes touch" );

    static void SC_ApplyCombineArmMaterial( bool bEnable )
    {
    	if ( !materials ) return;
    	IMaterial *pHand = materials->FindMaterial( "models/weapons/v_hand/v_hand_sheet", TEXTURE_GROUP_MODEL, false );
    	if ( !pHand || pHand->IsErrorMaterial() ) return;
    	bool bFC = false, bFE = false;
    	IMaterialVar *pC = pHand->FindVar( "$color2", &bFC, false );
    	if ( !bFC || !pC ) pC = pHand->FindVar( "$color", &bFC, false );
    	IMaterialVar *pE = pHand->FindVar( "$envmaptint", &bFE, false );
    	if ( bEnable && !g_bSCArmMatApplied )
    	{
    		if ( !g_bSCArmOrigSaved ) { g_bSCArmOrigSaved = true; if ( bFC && pC ) pC->GetVecValue( g_flOrigHandColor, 3 ); if ( bFE && pE ) pE->GetVecValue( g_flOrigHandEnv, 3 ); }
    		if ( bFC && pC ) pC->SetVecValue( 0.56f, 0.80f, 1.18f );
    		if ( bFE && pE ) pE->SetVecValue( 0.85f, 1.08f, 1.32f );
    		g_bSCArmMatApplied = true;
    	}
    	else if ( !bEnable && g_bSCArmMatApplied )
    	{
    		if ( bFC && pC ) pC->SetVecValue( g_flOrigHandColor[0], g_flOrigHandColor[1], g_flOrigHandColor[2] );
    		if ( bFE && pE ) pE->SetVecValue( g_flOrigHandEnv[0], g_flOrigHandEnv[1], g_flOrigHandEnv[2] );
    		g_bSCArmMatApplied = false;
    	}
    }

    static void SC_UpdateNightVisionLights( void )
    {
    	if ( !effects ) return;
    	C_BasePlayer *pLocal = C_BasePlayer::GetLocalPlayer();
    	if ( !pLocal ) return;
    	float flLv = clamp( mod_sc_nvg_level.GetFloat(), 0.2f, 2.5f );
    	Vector vecEye = pLocal->EyePosition(), vecFwd; AngleVectors( pLocal->EyeAngles(), &vecFwd );
    	dlight_t *dl1 = effects->CL_AllocDlight( 5456641 );
    	if ( dl1 )
    	{
    		dl1->flags = 0;
    		dl1->minlight = 0.0f;
    		dl1->m_InnerAngle = 0.0f;
    		dl1->m_OuterAngle = 0.0f;
    		dl1->origin = vecEye + vecFwd * 24.0f;
    		dl1->color.r = (byte)clamp( (int)( 96.0f * flLv ), 0, 255 );
    		dl1->color.g = (byte)clamp( (int)( 196.0f * flLv ), 0, 255 );
    		dl1->color.b = (byte)clamp( (int)( 255.0f * flLv ), 0, 255 );
    		dl1->color.exponent = 2;
    		dl1->radius = 920.0f;
    		dl1->die = gpGlobals->curtime + 0.15f;
    		dl1->decay = 0.0f;
    	}
    	dlight_t *el1 = effects->CL_AllocElight( 5456643 );
    	if ( el1 )
    	{
    		el1->flags = 0;
    		el1->minlight = 0.0f;
    		el1->m_InnerAngle = 0.0f;
    		el1->m_OuterAngle = 0.0f;
    		el1->origin = vecEye + vecFwd * 40.0f;
    		el1->color.r = (byte)clamp( (int)( 105.0f * flLv ), 0, 255 );
    		el1->color.g = (byte)clamp( (int)( 205.0f * flLv ), 0, 255 );
    		el1->color.b = (byte)clamp( (int)( 255.0f * flLv ), 0, 255 );
    		el1->color.exponent = 1;
    		el1->radius = 760.0f;
    		el1->die = gpGlobals->curtime + 0.15f;
    		el1->decay = 0.0f;
    	}
    	trace_t tr; UTIL_TraceLine( vecEye, vecEye + vecFwd * 750.0f, MASK_SOLID_BRUSHONLY, pLocal, COLLISION_GROUP_NONE, &tr );
    	float flFarDist = ( tr.endpos - vecEye ).Length();
    	if ( flFarDist > 140.0f )
    	{
    		float flS = clamp( ( flFarDist - 140.0f ) / 180.0f, 0.0f, 1.0f ) * flLv;
    		dlight_t *dl2 = effects->CL_AllocDlight( 5456642 );
    		if ( dl2 )
    		{
    			dl2->flags = 0;
    			dl2->minlight = 0.0f;
    			dl2->m_InnerAngle = 0.0f;
    			dl2->m_OuterAngle = 0.0f;
    			dl2->origin = tr.endpos - vecFwd * 48.0f;
    			dl2->color.r = (byte)clamp( (int)( 86.0f * flS ), 0, 255 );
    			dl2->color.g = (byte)clamp( (int)( 185.0f * flS ), 0, 255 );
    			dl2->color.b = (byte)clamp( (int)( 255.0f * flS ), 0, 255 );
    			dl2->color.exponent = 2;
    			dl2->radius = 780.0f;
    			dl2->die = gpGlobals->curtime + 0.15f;
    			dl2->decay = 0.0f;
    		}
    	}
    }

    static bool SC_ButtonExistsInTouchCfg( const char *szBtnName )
    {
    	if ( !filesystem ) return false;
    	const char *szCfg = "touch.cfg";
    	ConVar *pCfgVar = cvar ? cvar->FindVar( "touch_config_file" ) : NULL;
    	if ( pCfgVar && pCfgVar->GetString() && pCfgVar->GetString()[0] ) szCfg = pCfgVar->GetString();
    	char szPath[256];
    	if ( Q_stristr( szCfg, "cfg/" ) == szCfg || Q_stristr( szCfg, "cfg\\" ) == szCfg ) Q_strncpy( szPath, szCfg, sizeof( szPath ) );
    	else Q_snprintf( szPath, sizeof( szPath ), "cfg/%s", szCfg );
    	CUtlBuffer buf( 0, 0, CUtlBuffer::TEXT_BUFFER );
    	if ( !filesystem->ReadFile( szPath, NULL, buf ) && !filesystem->ReadFile( szCfg, NULL, buf ) ) return false;
    	if ( buf.TellPut() <= 0 ) return false;
    	buf.PutChar( '\0' );
    	return ( buf.Base() && Q_stristr( (const char *)buf.Base(), szBtnName ) != NULL );
    }

    static void SC_SaveTouchConfig( void )
    {
    	if ( cvar && cvar->FindCommand( "touch_writeconfig" ) ) engine->ClientCmd_Unrestricted( "touch_writeconfig\n" );
    	engine->ClientCmd_Unrestricted( "host_writeconfig\n" );
    }

    static void SC_RemoveLegacyToggleButton( void )
    {
    	for ( int i = 0; i < 10; i++ )
    		engine->ClientCmd_Unrestricted( "touch_removebutton sc_toggle\n" );
    }

    static void SC_SendTouchShowCmd( const char *szBtn )
    {
    	if ( !engine || !cvar || !szBtn ) return;
    	const char *szShow = cvar->FindCommand( "touch_show" ) ? "touch_show" : ( cvar->FindCommand( "touch_showbutton" ) ? "touch_showbutton" : NULL );
    	if ( !szShow ) return;
    	char szCmd[96]; Q_snprintf( szCmd, sizeof(szCmd), "%s %s\n", szShow, szBtn );
    	engine->ClientCmd_Unrestricted( szCmd );
    }

    static void SC_SendTouchHideCmd( const char *szBtn )
    {
    	if ( !engine || !cvar || !szBtn ) return;
    	const char *szHide = cvar->FindCommand( "touch_hide" ) ? "touch_hide" : ( cvar->FindCommand( "touch_hidebutton" ) ? "touch_hidebutton" : NULL );
    	if ( !szHide ) return;
    	char szCmd[96]; Q_snprintf( szCmd, sizeof(szCmd), "%s %s\n", szHide, szBtn );
    	engine->ClientCmd_Unrestricted( szCmd );
    }

    static void SC_SyncCombineTouchButtons( bool bShowCombine )
    {
    	int iWant = bShowCombine ? 1 : 0;
    	if ( g_iSCCombineBtnsVis == iWant ) return;
    	g_iSCCombineBtnsVis = iWant;

    	// Se touch.cpp foi hookado diretamente, a visibilidade e o toque ja sao controlados em tempo real sem tocar no touch.cfg
    	if ( __TOUCH_CPP_HOOKED__ ) return;

    	static const char *s_szScBtns[3] = { "sc_shield", "sc_summon_menu", "sc_order" };
    	for ( int b = 0; b < 3; b++ )
    	{
    		if ( bShowCombine ) SC_SendTouchShowCmd( s_szScBtns[b] );
    		else SC_SendTouchHideCmd( s_szScBtns[b] );
    	}
    }

    static void SC_ResetAndCreateAllButtons( void )
    {
    	static const char *s_szBtns[5] = { "mod_menu", "sc_toggle", "sc_shield", "sc_summon_menu", "sc_order" };
    	for ( int b = 0; b < 5; b++ )
    		for ( int i = 0; i < 10; i++ ) { char szRem[96]; Q_snprintf( szRem, sizeof(szRem), "touch_removebutton %s\n", s_szBtns[b] ); engine->ClientCmd_Unrestricted( szRem ); }
    	engine->ClientCmd_Unrestricted( "touch_addbutton mod_menu \"__TEX_MOD_MENU__\" \"mod_menu\" 0.51 0.015 0.57 0.125 0 195 255 230\n" );
    	engine->ClientCmd_Unrestricted( "touch_addbutton sc_shield \"__TEX_SHIELD__\" \"sc_shield\" 0.65 0.015 0.71 0.125 0 235 215 240\n" );
    	engine->ClientCmd_Unrestricted( "touch_addbutton sc_summon_menu \"__TEX_SUMMON__\" \"sc_summon_menu\" 0.33 0.015 0.39 0.125 130 140 255 240\n" );
    	engine->ClientCmd_Unrestricted( "touch_addbutton sc_order \"__TEX_ORDER__\" \"sc_order\" 0.26 0.015 0.32 0.125 0 225 255 240\n" );
    	SC_SendTouchShowCmd( "mod_menu" );
    	SC_SendTouchShowCmd( "sc_shield" );
    	SC_SendTouchShowCmd( "sc_summon_menu" );
    	SC_SendTouchShowCmd( "sc_order" );
    	mod_sc_btns_v1.SetValue( 1 ); mod_sc_order_btn_v1.SetValue( 1 ); mod_sc_btns_v15.SetValue( 1 ); mod_sc_btns_v16.SetValue( 1 );
    	SC_SaveTouchConfig();
    	g_iSCCombineBtnsVis = -1;
    	SC_SyncCombineTouchButtons( SC_IsSuperCombineActiveForTouch() );
    }

    static void SC_EnsureAllTouchButtons( void )
    {
    	if ( g_bAllTouchBtnsChecked ) return;
    	g_bAllTouchBtnsChecked = true;
    	if ( !mod_sc_btns_v1.GetBool() ) { SC_ResetAndCreateAllButtons(); return; }
    	bool bAny = false;
    	if ( !mod_sc_btns_v15.GetBool() || !mod_sc_btns_v16.GetBool() || SC_ButtonExistsInTouchCfg( "sc_toggle" ) )
    	{
    		SC_RemoveLegacyToggleButton();
    		mod_sc_btns_v15.SetValue( 1 );
    		bAny = true;
    	}
    	if ( !SC_ButtonExistsInTouchCfg( "mod_menu" ) )       { engine->ClientCmd_Unrestricted( "touch_addbutton mod_menu \"__TEX_MOD_MENU__\" \"mod_menu\" 0.51 0.015 0.57 0.125 0 195 255 230\n" ); bAny = true; }
    	if ( !SC_ButtonExistsInTouchCfg( "sc_shield" ) )      { engine->ClientCmd_Unrestricted( "touch_addbutton sc_shield \"__TEX_SHIELD__\" \"sc_shield\" 0.65 0.015 0.71 0.125 0 235 215 240\n" ); bAny = true; }
    	if ( !SC_ButtonExistsInTouchCfg( "sc_summon_menu" ) ) { engine->ClientCmd_Unrestricted( "touch_addbutton sc_summon_menu \"__TEX_SUMMON__\" \"sc_summon_menu\" 0.33 0.015 0.39 0.125 130 140 255 240\n" ); bAny = true; }
    	if ( !mod_sc_order_btn_v1.GetBool() || !SC_ButtonExistsInTouchCfg( "sc_order" ) )
    	{
    		if ( !SC_ButtonExistsInTouchCfg( "sc_order" ) ) { engine->ClientCmd_Unrestricted( "touch_addbutton sc_order \"__TEX_ORDER__\" \"sc_order\" 0.26 0.015 0.32 0.125 0 225 255 240\n" ); bAny = true; }
    		mod_sc_order_btn_v1.SetValue( 1 );
    	}
    	if ( !mod_sc_btns_v16.GetBool() )
    	{
    		// Limpa qualquer flag TOUCH_FL_HIDE residual da V15 antes de salvar o touch.cfg
    		SC_SendTouchShowCmd( "mod_menu" );
    		SC_SendTouchShowCmd( "sc_shield" );
    		SC_SendTouchShowCmd( "sc_summon_menu" );
    		SC_SendTouchShowCmd( "sc_order" );
    		mod_sc_btns_v16.SetValue( 1 );
    		bAny = true;
    	}
    	if ( bAny ) SC_SaveTouchConfig();
    }

    CON_COMMAND( sc_resetbtns, "Recria os 4 botoes (sem sc_toggle) sem duplicatas" ) { SC_ResetAndCreateAllButtons(); }
    CON_COMMAND( mod_menu, "Abre ou fecha o Mod Menu" )
    {
    	if ( !g_pModMenuFrame ) g_pModMenuFrame = new CModMenuFrame( enginevgui->GetPanel( PANEL_CLIENTDLL ) );
    	if ( g_pModMenuFrame->IsVisible() ) g_pModMenuFrame->CloseMenu(); else g_pModMenuFrame->OpenMenu();
    }
    CON_COMMAND( sc_summon_menu, "Abre ou fecha o menu de Invocacoes Combine" )
    {
    	if ( !SC_GetCvarBool( "mod_super_combine" ) ) { vgui::surface()->PlaySound( "buttons/button10.wav" ); return; }
    	if ( !g_pSCSummonFrame ) g_pSCSummonFrame = new CSCSummonMenuFrame( enginevgui->GetPanel( PANEL_CLIENTDLL ) );
    	if ( g_pSCSummonFrame->IsVisible() ) g_pSCSummonFrame->CloseMenu(); else g_pSCSummonFrame->OpenMenu();
    }

    class CModMenuGameSystem : public CAutoGameSystemPerFrame
    {
    public:
    	CModMenuGameSystem() : CAutoGameSystemPerFrame( "ModMenuGameSystem" ) {}
    	virtual void LevelInitPostEntity( void )
    	{
    		SC_ClearEliteVMCache();
    		SC_EnsureAllTouchButtons();
    		SC_EnsureCyanEliteMaterialReady();
    		g_iSCCombineBtnsVis = -1;
    		g_flSCLevelReadyTime = gpGlobals->curtime + 0.45f;
    		g_flSCCampaignAskBlockUntil = 0.0f;
    		if ( !g_pSCOverlay ) g_pSCOverlay = new CSCOverlayPanel( enginevgui->GetPanel( PANEL_CLIENTDLL ) );
    		bool bIsBg = SC_IsBackgroundMapNow();
    		if ( !g_bModMenuBootResetDone )
    		{
    			g_bModMenuBootResetDone = true;
    			SC_ResetModMenuCvars( true );
    		}
    		else if ( bIsBg && g_bWasInActiveMap )
    		{
    			SC_ResetModMenuCvars( false );
    		}
    		g_bWasInActiveMap = !bIsBg;
    		if ( bIsBg ) SC_SyncCombineTouchButtons( false );
    	}
    	virtual void LevelShutdownPreEntity( void )
    	{
    		if ( g_pModMenuFrame && g_pModMenuFrame->IsVisible() ) g_pModMenuFrame->CloseMenu();
    		if ( g_pSCSummonFrame && g_pSCSummonFrame->IsVisible() ) g_pSCSummonFrame->CloseMenu();
    		if ( g_pSCCampaignFrame && g_pSCCampaignFrame->IsVisible() ) g_pSCCampaignFrame->CloseMenu();
    		if ( g_pSCOverlay ) g_pSCOverlay->SetVisible( false );
    		SC_ApplyCombineArmMaterial( false );
    		g_iSCCombineBtnsVis = -1;
    	}
    	virtual void Update( float frametime )
    	{
    		if ( g_bWasInActiveMap && engine && !engine->IsConnected() )
    		{
    			g_bWasInActiveMap = false;
    			SC_ResetModMenuCvars( false );
    			SC_SyncCombineTouchButtons( false );
    		}

    		bool bInPlay = SC_IsInActiveGame();
    		int iCampMode = SC_GetCvarInt( "mod_sc_campaign_mode" );
    		if ( bInPlay && iCampMode == 2 ) SC_EnsureCyanEliteMaterialReady();

    		if ( bInPlay && iCampMode == 0 && gpGlobals->curtime >= g_flSCLevelReadyTime && gpGlobals->curtime >= g_flSCCampaignAskBlockUntil )
    		{
    			bool bOtherOpen = ( g_pModMenuFrame && g_pModMenuFrame->IsVisible() ) || ( g_pSCSummonFrame && g_pSCSummonFrame->IsVisible() );
    			if ( !bOtherOpen )
    			{
    				if ( !g_pSCCampaignFrame ) g_pSCCampaignFrame = new CSCCampaignModeFrame( enginevgui->GetPanel( PANEL_CLIENTDLL ) );
    				if ( !g_pSCCampaignFrame->IsVisible() ) g_pSCCampaignFrame->OpenMenu();
    			}
    		}
    		else if ( ( !bInPlay || iCampMode != 0 ) && g_pSCCampaignFrame && g_pSCCampaignFrame->IsVisible() )
    		{
    			g_pSCCampaignFrame->CloseMenu();
    		}

    		bool bSuper = bInPlay && SC_GetCvarBool( "mod_super_combine" );
    		SC_SyncCombineTouchButtons( bSuper );

    		bool bNvg = bSuper && SC_GetCvarBool( "mod_sc_nvg" );
    		bool bShield = bSuper && SC_GetCvarBool( "mod_sc_shield" );
    		bool bDepleted = bSuper && SC_GetCvarBool( "mod_sc_shield_depleted" );
    		float flEnergy = SC_GetCvarFloat( "mod_sc_shield_energy" );
    		bool bShowOverlay = bNvg || ( bSuper && ( bShield || bDepleted || flEnergy < 99.5f ) );

    		bool bUsingElite3DVM = false;
    		if ( bSuper && modelinfo )
    		{
    			C_BasePlayer *pLocal = C_BasePlayer::GetLocalPlayer();
    			C_BaseViewModel *pVM = pLocal ? pLocal->GetViewModel( 0 ) : NULL;
    			if ( pVM && pVM->GetModel() )
    			{
    				const char *szVMName = modelinfo->GetModelName( pVM->GetModel() );
    				if ( szVMName && Q_stristr( szVMName, "sc_elite" ) != NULL )
    					bUsingElite3DVM = true;
    			}
    		}
    		SC_ApplyCombineArmMaterial( bSuper && !bUsingElite3DVM );
    		if ( bNvg ) SC_UpdateNightVisionLights();
    		if ( !bSuper && g_pSCSummonFrame && g_pSCSummonFrame->IsVisible() ) g_pSCSummonFrame->CloseMenu();
    		if ( g_pSCOverlay && g_pSCOverlay->IsVisible() != bShowOverlay ) g_pSCOverlay->SetVisible( bShowOverlay );
    	}
    };
    static CModMenuGameSystem g_ModMenuGameSystem;
    """)
    client_all_code = (
        client_all_code
        .replace("__TOUCH_CPP_HOOKED__", "1" if touch_cpp_hooked else "0")
        .replace("__TEX_MOD_MENU__", tex_mod_menu)
        .replace("__TEX_SHIELD__", tex_shield)
        .replace("__TEX_SUMMON__", tex_summon)
        .replace("__TEX_ORDER__", tex_order)
    )
    cm_txt = cm_txt.rstrip() + "\n\n" + client_all_code + "\n"
    with open(cm_path, "w", encoding="utf-8") as f:
        f.write(cm_txt)
print("8/8 Cliente V24 ok.")
