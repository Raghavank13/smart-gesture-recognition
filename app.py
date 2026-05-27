import streamlit as st
import cv2
import mediapipe as mp
import numpy as np
import tensorflow as tf
import pyttsx3
import threading
import os
import time
import urllib.request

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Gesture Recognition System",
    page_icon="🤟",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── FULL CYBER NEON CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800;900&family=Poppins:wght@300;400;500;600;700;800&family=Share+Tech+Mono&display=swap');

/* ─── RESET & GLOBAL ─────────────────────────────────────────────────────── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [class*="css"], .stApp {
    font-family: 'Poppins', sans-serif !important;
    scrollbar-width: thin;
    scrollbar-color: rgba(6,182,212,0.3) transparent;
}
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(6,182,212,0.3); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: rgba(6,182,212,0.55); }

/* ─── BACKGROUND ─────────────────────────────────────────────────────────── */
.stApp {
    background: #030612;
    background-image:
        radial-gradient(ellipse 70% 50% at 15% -5%,  rgba(6,182,212,0.09) 0%, transparent 55%),
        radial-gradient(ellipse 60% 45% at 85% 105%, rgba(139,92,246,0.09) 0%, transparent 55%),
        radial-gradient(ellipse 40% 40% at 50% 50%,  rgba(29,78,216,0.04) 0%, transparent 60%);
    min-height: 100vh;
    color: #e2e8f0;
}

/* ─── HIDE STREAMLIT CHROME & SIDEBAR CUSTOM STYLING ─────────────────────── */
#MainMenu, footer, .stDeployButton                  { display: none !important; }
.block-container                                     { padding: 0 !important; max-width: 100% !important; }
div[data-testid="stToolbar"]                        { display: none !important; }
[data-testid="stDecoration"]                        { display: none !important; }

/* Keep header DOM element but make it fully transparent & clickable pass-through */
header {
    background-color: transparent !important;
    pointer-events: none !important;
}
header * {
    pointer-events: auto !important; /* Keep elements inside header clickable */
}

/* Show and style the sidebar collapse & expand toggle buttons */
div[data-testid="stSidebarCollapsedControl"] button,
button[data-testid="stSidebarCollapseButton"] {
    display: flex !important;
    z-index: 999999 !important;
    background: rgba(8,14,32,0.85) !important;
    border: 1px solid rgba(6,182,212,0.3) !important;
    border-radius: 8px !important;
    color: #fffaf0 !important; /* Snow White */
    box-shadow: 0 0 10px rgba(6,182,212,0.15) !important;
    transition: all 0.3s ease !important;
}
div[data-testid="stSidebarCollapsedControl"] button svg,
button[data-testid="stSidebarCollapseButton"] svg {
    color: #fffaf0 !important;
    fill: currentColor !important;
}
div[data-testid="stSidebarCollapsedControl"] button:hover,
button[data-testid="stSidebarCollapseButton"]:hover {
    border-color: rgba(6,182,212,0.7) !important;
    box-shadow: 0 0 15px rgba(6,182,212,0.4) !important;
    color: #fffaf0 !important; /* Snow White */
    cursor: pointer !important;
}
/* Position the sidebar expand control button nicely at the top-left */
div[data-testid="stSidebarCollapsedControl"] {
    display: block !important;
    top: 12px !important;
    left: 12px !important;
}

/* ─── SIDEBAR CUSTOM CSS ─────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background-color: #030612 !important;
    border-right: 1px solid rgba(6,182,212,0.2) !important;
}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    padding: 1.5rem 1.8rem !important;
}
/* Style Streamlit radio buttons inside sidebar to look like cyber neon tabs */
div[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 0.6rem !important;
}
div[data-testid="stSidebar"] label[data-baseweb="radio"] {
    background: rgba(8,14,32,0.6) !important;
    border: 1px solid rgba(6,182,212,0.16) !important;
    border-radius: 10px !important;
    padding: 0.5rem 0.8rem !important;
    transition: all 0.3s ease !important;
    color: #94a3b8 !important;
    width: 100% !important;
    font-weight: 600 !important;
    cursor: pointer !important;
}
div[data-testid="stSidebar"] label[data-baseweb="radio"]:hover {
    border-color: rgba(6,182,212,0.5) !important;
    color: #22d3ee !important;
}
div[data-testid="stSidebar"] div[data-checked="true"] > label {
    border-color: rgba(34,211,238,0.9) !important;
    color: #22d3ee !important;
    box-shadow: 0 0 12px rgba(6,182,212,0.4) !important;
    background: rgba(34,211,238,0.06) !important;
}
/* Hide the default tiny circle indicators for radio buttons */
div[data-testid="stSidebar"] div[role="radiogroup"] [data-checked] > div:first-child {
    display: none !important;
}

/* ─── KEYFRAME ANIMATIONS ────────────────────────────────────────────────── */
@keyframes neonPulse {
    0%, 100% { box-shadow: 0 0 8px rgba(6,182,212,0.35), 0 0 25px rgba(6,182,212,0.12), inset 0 0 8px rgba(6,182,212,0.05); }
    50%       { box-shadow: 0 0 18px rgba(6,182,212,0.7), 0 0 50px rgba(6,182,212,0.25), inset 0 0 15px rgba(6,182,212,0.1); }
}
@keyframes neonPulseViolet {
    0%, 100% { box-shadow: 0 0 8px rgba(139,92,246,0.35), 0 0 25px rgba(139,92,246,0.12); }
    50%       { box-shadow: 0 0 18px rgba(139,92,246,0.7), 0 0 50px rgba(139,92,246,0.25); }
}
@keyframes scanMove {
    0%   { top: 0%;   opacity: 0; }
    5%   { opacity: 1; }
    95%  { opacity: 1; }
    100% { top: 100%; opacity: 0; }
}
@keyframes borderGlow {
    0%, 100% { border-color: rgba(6,182,212,0.25); }
    50%       { border-color: rgba(6,182,212,0.65); }
}
@keyframes floatUp {
    0%, 100% { transform: translateY(0px); }
    50%       { transform: translateY(-5px); }
}
@keyframes pulseDot {
    0%, 100% { opacity: 1; transform: scale(1);   box-shadow: 0 0 0 0 rgba(16,185,129,0.5); }
    50%       { opacity: 0.7; transform: scale(1.3); box-shadow: 0 0 0 6px rgba(16,185,129,0); }
}
@keyframes textGlow {
    0%, 100% { text-shadow: 0 0 8px rgba(6,182,212,0.5), 0 0 20px rgba(6,182,212,0.2); }
    50%       { text-shadow: 0 0 18px rgba(6,182,212,0.95), 0 0 45px rgba(6,182,212,0.4); }
}
@keyframes textGlowCyan {
    0%, 100% { text-shadow: 0 0 10px rgba(34,211,238,0.6), 0 0 30px rgba(34,211,238,0.25); }
    50%       { text-shadow: 0 0 22px rgba(34,211,238,1.0), 0 0 60px rgba(34,211,238,0.5); }
}
@keyframes slideIn {
    from { opacity: 0; transform: translateY(-10px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes hudCornerSpin {
    0%,100% { border-color: rgba(6,182,212,0.5); }
    50%     { border-color: rgba(34,211,238,1.0);  box-shadow: 0 0 12px rgba(6,182,212,0.8); }
}
@keyframes floatIndicator {
    0%, 100% { transform: translateY(0px) scale(1);   opacity: 0.8; }
    50%       { transform: translateY(-7px) scale(1.1); opacity: 1;   }
}
@keyframes rotateSlow {
    from { transform: rotate(0deg); }
    to   { transform: rotate(360deg); }
}
@keyframes blink {
    0%,100% { opacity: 1; }
    50%     { opacity: 0.35; }
}
@keyframes gradientShift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes logEntry {
    from { opacity: 0; transform: translateX(-6px); }
    to   { opacity: 1; transform: translateX(0); }
}
@keyframes glowBorderCycle {
    0%   { border-color: rgba(6,182,212,0.3);  box-shadow: 0 0 10px rgba(6,182,212,0.1); }
    33%  { border-color: rgba(139,92,246,0.45); box-shadow: 0 0 15px rgba(139,92,246,0.15); }
    66%  { border-color: rgba(29,78,216,0.45);  box-shadow: 0 0 15px rgba(29,78,216,0.15); }
    100% { border-color: rgba(6,182,212,0.3);  box-shadow: 0 0 10px rgba(6,182,212,0.1); }
}

/* ─── TOP NAV ────────────────────────────────────────────────────────────── */
.cyber-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.5rem 1.5rem;
    background: rgba(3,6,18,0.95);
    backdrop-filter: blur(24px);
    border-bottom: 1px solid rgba(6,182,212,0.2);
    position: sticky;
    top: 0;
    z-index: 1000;
    box-shadow: 0 3px 24px rgba(0,0,0,0.6), 0 1px 0 rgba(6,182,212,0.08);
}
.nav-brand { display: flex; align-items: center; gap: 0.7rem; }
.nav-orb {
    width: 34px; height: 34px;
    background: linear-gradient(135deg, #0891b2, #7c3aed);
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem;
    box-shadow: 0 0 16px rgba(6,182,212,0.5), inset 0 0 8px rgba(255,255,255,0.05);
    border: 1px solid rgba(6,182,212,0.35);
    flex-shrink: 0;
    animation: floatUp 3s ease-in-out infinite;
}
.nav-title {
    font-family: 'Orbitron', monospace;
    font-size: 0.88rem; font-weight: 800;
    background: linear-gradient(90deg, #22d3ee, #818cf8, #a78bfa);
    background-size: 200% 200%;
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: 1.2px;
    animation: textGlow 3s ease-in-out infinite, gradientShift 5s ease infinite;
}
.nav-sub {
    font-size: 0.58rem; color: #475569;
    font-weight: 600; letter-spacing: 2px;
    text-transform: uppercase; margin-top: -2px;
}
.nav-right { display: flex; align-items: center; gap: 0.75rem; }
.live-badge {
    display: flex; align-items: center; gap: 0.4rem;
    background: rgba(16,185,129,0.07);
    border: 1px solid rgba(16,185,129,0.25);
    border-radius: 999px;
    padding: 0.22rem 0.7rem;
    font-size: 0.62rem; font-weight: 700;
    color: #10b981; letter-spacing: 1.2px;
    text-transform: uppercase;
}
.pulse-dot {
    width: 6px; height: 6px; background: #10b981;
    border-radius: 50%;
    animation: pulseDot 1.6s ease-in-out infinite;
    display: inline-block;
}
.nav-clock {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.68rem; color: #475569;
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    padding: 0.22rem 0.65rem; border-radius: 7px;
    letter-spacing: 0.5px;
}

/* ─── LAYOUT WRAPPER ─────────────────────────────────────────────────────── */
.dashboard-root {
    padding: 0.75rem 1rem 1.2rem;
    max-width: 1800px;
    margin: 0 auto;
}

/* ─── GLASS CARDS ────────────────────────────────────────────────────────── */
.glass {
    background: rgba(8,14,32,0.6);
    border: 1px solid rgba(6,182,212,0.16);
    border-radius: 14px;
    padding: 0.65rem 0.85rem;
    backdrop-filter: blur(20px);
    box-shadow: 0 6px 24px rgba(0,0,0,0.5);
    transition: border-color 0.4s ease, box-shadow 0.4s ease, transform 0.3s ease;
    margin-bottom: 0.5rem;
    position: relative;
    overflow: hidden;
    animation: glowBorderCycle 8s ease-in-out infinite;
}
.glass::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(6,182,212,0.45), transparent);
}
.glass:hover {
    border-color: rgba(6,182,212,0.4) !important;
    box-shadow: 0 10px 32px rgba(0,0,0,0.6), 0 0 18px rgba(6,182,212,0.07);
    transform: translateY(-1px);
}

.glass-cam {
    background: rgba(4,8,20,0.75);
    border: 2px solid rgba(6,182,212,0.28);
    border-radius: 18px;
    padding: 0;
    backdrop-filter: blur(22px);
    box-shadow:
        0 0 30px rgba(6,182,212,0.14),
        0 10px 36px rgba(0,0,0,0.65),
        inset 0 0 22px rgba(6,182,212,0.03);
    overflow: hidden;
    position: relative;
    animation: neonPulse 3.5s ease-in-out infinite;
    margin-bottom: 0.5rem;
}

.glass-output {
    background: linear-gradient(145deg, rgba(8,14,32,0.65), rgba(15,10,40,0.6));
    border: 1px solid rgba(139,92,246,0.22);
    border-radius: 14px;
    padding: 0.65rem 0.85rem;
    backdrop-filter: blur(20px);
    box-shadow: 0 6px 24px rgba(0,0,0,0.5), inset 0 0 30px rgba(139,92,246,0.03);
    transition: border-color 0.4s ease;
    margin-bottom: 0.5rem;
    position: relative;
    overflow: hidden;
    animation: neonPulseViolet 4s ease-in-out infinite;
}
.glass-output::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(139,92,246,0.5), transparent);
}

/* ─── SECTION HEADERS ────────────────────────────────────────────────────── */
.sec-title {
    font-size: 0.62rem; font-weight: 700;
    color: #64748b; letter-spacing: 2.5px;
    text-transform: uppercase; margin-bottom: 0.5rem;
    display: flex; align-items: center; gap: 0.5rem;
}
.sec-title .icon { font-size: 0.8rem; }
.sec-title::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, rgba(6,182,212,0.22), transparent);
}

/* ─── CONFIDENCE SLIDER OVERRIDE ─────────────────────────────────────────── */
div[data-testid="stSlider"] > div { padding: 0 !important; }
div[data-testid="stSlider"] label { display: none !important; }
.stSlider > div > div > div > div {
    background: linear-gradient(90deg, #0891b2, #7c3aed) !important;
}

/* ─── LEFT PANEL ELEMENTS ────────────────────────────────────────────────── */
.slider-label-row {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 0.35rem;
}
.slider-label { font-size: 0.7rem; color: #94a3b8; font-weight: 600; letter-spacing: 0.5px; }
.slider-value {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.8rem; font-weight: 700;
    color: #22d3ee;
    background: rgba(34,211,238,0.08);
    border: 1px solid rgba(34,211,238,0.28);
    padding: 0.15rem 0.55rem; border-radius: 6px;
    box-shadow: 0 0 10px rgba(34,211,238,0.2);
}
.active-tag {
    display: inline-block;
    background: rgba(6,182,212,0.07);
    border: 1px solid rgba(6,182,212,0.2);
    border-radius: 7px;
    padding: 0.18rem 0.55rem;
    font-size: 0.64rem; font-weight: 600;
    color: #22d3ee; margin: 2px;
    cursor: default;
    transition: all 0.25s;
}
.active-tag:hover {
    background: rgba(6,182,212,0.18);
    border-color: rgba(6,182,212,0.5);
    box-shadow: 0 0 10px rgba(6,182,212,0.25);
    transform: scale(1.04);
}
.gesture-tags { display: flex; flex-wrap: wrap; gap: 3px; margin-top: 0.4rem; }

/* ─── SUPPORTED SIGNS DROPDOWN CARD ──────────────────────────────────────── */
.signs-scroll {
    max-height: 120px;
    overflow-y: auto;
    margin-top: 0.3rem;
    padding-right: 3px;
}
.sign-item {
    display: flex; align-items: center; gap: 0.45rem;
    padding: 0.2rem 0.45rem;
    border-radius: 6px;
    transition: background 0.2s;
    cursor: default;
    font-size: 0.67rem; color: #94a3b8;
}
.sign-item:hover {
    background: rgba(6,182,212,0.07);
    color: #e2e8f0;
}
.sign-num {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.57rem; color: #334155;
    min-width: 20px;
}
.sign-name { font-weight: 500; }
.sign-dot {
    width: 4px; height: 4px; border-radius: 50%;
    background: rgba(6,182,212,0.5); flex-shrink: 0;
}

/* ─── ENGINE STATUS ──────────────────────────────────────────────────────── */
.engine-badge {
    display: flex; align-items: center; gap: 0.55rem;
    padding: 0.45rem 0.7rem;
    border-radius: 10px;
    font-size: 0.7rem; font-weight: 600;
}
.engine-ok {
    background: rgba(16,185,129,0.07);
    border: 1px solid rgba(16,185,129,0.25);
    color: #34d399;
    box-shadow: inset 0 0 10px rgba(16,185,129,0.04), 0 0 8px rgba(16,185,129,0.06);
}
.engine-err {
    background: rgba(239,68,68,0.07);
    border: 1px solid rgba(239,68,68,0.25);
    color: #f87171;
}
.engine-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: currentColor; flex-shrink: 0;
    animation: pulseDot 1.6s ease-in-out infinite;
}

/* ─── WEATHER/STATUS WIDGET ──────────────────────────────────────────────── */
.weather-widget {
    background: rgba(4,8,22,0.7);
    border: 1px solid rgba(6,182,212,0.12);
    border-radius: 12px;
    padding: 0.55rem 0.75rem;
    margin-top: 0.5rem;
    position: relative;
    overflow: hidden;
}
.weather-widget::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(6,182,212,0.3), transparent);
}
.weather-top {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 0.35rem;
}
.weather-icon { font-size: 1.1rem; animation: floatUp 4s ease-in-out infinite; }
.weather-temp {
    font-family: 'Orbitron', monospace;
    font-size: 1rem; font-weight: 700;
    color: #22d3ee;
    text-shadow: 0 0 10px rgba(34,211,238,0.5);
}
.weather-label {
    font-size: 0.57rem; color: #475569; letter-spacing: 1.5px;
    text-transform: uppercase; font-weight: 600; margin-bottom: 0.3rem;
}
.weather-stats {
    display: grid; grid-template-columns: 1fr 1fr;
    gap: 0.25rem;
}
.w-stat {
    display: flex; flex-direction: column;
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.04);
    border-radius: 6px; padding: 0.2rem 0.35rem;
}
.w-stat-label { font-size: 0.52rem; color: #334155; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; }
.w-stat-val { font-family: 'Share Tech Mono', monospace; font-size: 0.65rem; color: #94a3b8; margin-top: 1px; }

/* ─── CAM HEADER BAR ─────────────────────────────────────────────────────── */
.cam-topbar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 0.4rem 0.85rem;
    background: rgba(4,8,22,0.85);
    border-bottom: 1px solid rgba(6,182,212,0.14);
}
.cam-topbar-title {
    display: flex; align-items: center; gap: 0.5rem;
    font-family: 'Orbitron', monospace;
    font-size: 0.65rem; font-weight: 700;
    color: #22d3ee; letter-spacing: 1.2px;
}
.rec-dot {
    width: 7px; height: 7px; background: #10b981; border-radius: 50%;
    box-shadow: 0 0 8px rgba(16,185,129,0.8);
    animation: pulseDot 1.4s ease infinite;
}
.cam-hud-right {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.58rem; color: #475569; letter-spacing: 0.6px;
    display: flex; align-items: center; gap: 0.45rem;
}
.hud-tag {
    background: rgba(6,182,212,0.06);
    border: 1px solid rgba(6,182,212,0.14);
    border-radius: 4px;
    padding: 0.06rem 0.35rem;
    color: #22d3ee;
}

/* ─── FUTURISTIC HUD FRAME ────────────────────────────────────────────────── */
.cam-frame-wrap {
    position: relative;
}
.hud-corner {
    position: absolute;
    width: 22px; height: 22px;
    border-color: rgba(6,182,212,0.8); border-style: solid;
    z-index: 20; pointer-events: none;
    animation: hudCornerSpin 2.5s ease-in-out infinite;
}
.hud-tl { top: 6px; left: 6px;  border-width: 2.5px 0 0 2.5px; border-radius: 4px 0 0 0; }
.hud-tr { top: 6px; right: 6px; border-width: 2.5px 2.5px 0 0; border-radius: 0 4px 0 0; animation-delay: 0.15s; }
.hud-bl { bottom: 6px; left: 6px;  border-width: 0 0 2.5px 2.5px; border-radius: 0 0 0 4px; animation-delay: 0.3s; }
.hud-br { bottom: 6px; right: 6px; border-width: 0 2.5px 2.5px 0; border-radius: 0 0 4px 0; animation-delay: 0.45s; }

/* floating indicators */
.float-indicators {
    position: absolute;
    top: 50%; right: -14px; transform: translateY(-50%);
    display: flex; flex-direction: column; gap: 10px;
    z-index: 30; pointer-events: none;
}
.fi {
    width: 9px; height: 9px; border-radius: 50%;
    animation: floatIndicator 2s ease-in-out infinite;
}
.fi1 { background: #22d3ee; box-shadow: 0 0 8px rgba(34,211,238,0.9); animation-delay: 0s; }
.fi2 { background: #818cf8; box-shadow: 0 0 8px rgba(129,140,248,0.9); animation-delay: 0.4s; }
.fi3 { background: #10b981; box-shadow: 0 0 8px rgba(16,185,129,0.9); animation-delay: 0.8s; }
.fi4 { background: #f59e0b; box-shadow: 0 0 8px rgba(245,158,11,0.9); animation-delay: 1.2s; }

/* left side indicators */
.float-indicators-left {
    position: absolute;
    top: 50%; left: -14px; transform: translateY(-50%);
    display: flex; flex-direction: column; gap: 10px;
    z-index: 30; pointer-events: none;
}

/* ─── SCANNING LINE ──────────────────────────────────────────────────────── */
.scan-container { position: relative; overflow: hidden; }
.scan-line {
    position: absolute; left: 0; width: 100%; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(6,182,212,0.9), #22d3ee, rgba(6,182,212,0.9), transparent);
    box-shadow: 0 0 10px rgba(6,182,212,0.8), 0 0 25px rgba(6,182,212,0.4);
    z-index: 10; pointer-events: none;
    animation: scanMove 4.5s ease-in-out infinite;
}

/* ─── IMAGE OVERRIDE & WEB-CAM FRAME ──────────────────────────────────────── */
div[data-testid="stImage"] {
    position: relative !important;
    background: #020508 !important;
    border: 2px solid rgba(6,182,212,0.28) !important;
    border-radius: 14px !important;
    overflow: hidden !important;
    box-shadow: 
        0 0 30px rgba(6,182,212,0.14),
        0 10px 36px rgba(0,0,0,0.65),
        inset 0 0 22px rgba(6,182,212,0.03) !important;
    min-height: 370px !important;
    margin-bottom: 0.5rem !important;
    display: block !important;
}

div[data-testid="stImage"] img {
    border-radius: 0 !important; border: none !important;
    box-shadow: none !important; display: block !important;
    width: 100% !important;
    object-fit: cover !important;
}

/* Cyber-Neon HUD Corners Overlay inside stImage */
div[data-testid="stImage"]::before {
    content: '' !important;
    position: absolute !important;
    top: 6px !important; left: 6px !important; right: 6px !important; bottom: 6px !important;
    border-radius: 4px !important;
    pointer-events: none !important;
    z-index: 20 !important;
    background:
        /* Top-Left Corner */
        linear-gradient(to right, rgba(6,182,212,0.95) 2.5px, transparent 2.5px) 0 0 / 22px 2.5px no-repeat,
        linear-gradient(to bottom, rgba(6,182,212,0.95) 2.5px, transparent 2.5px) 0 0 / 2.5px 22px no-repeat,
        /* Top-Right Corner */
        linear-gradient(to left, rgba(6,182,212,0.95) 2.5px, transparent 2.5px) 100% 0 / 22px 2.5px no-repeat,
        linear-gradient(to bottom, rgba(6,182,212,0.95) 2.5px, transparent 2.5px) 100% 0 / 2.5px 22px no-repeat,
        /* Bottom-Left Corner */
        linear-gradient(to right, rgba(6,182,212,0.95) 2.5px, transparent 2.5px) 0 100% / 22px 2.5px no-repeat,
        linear-gradient(to top, rgba(6,182,212,0.95) 2.5px, transparent 2.5px) 0 100% / 2.5px 22px no-repeat,
        /* Bottom-Right Corner */
        linear-gradient(to left, rgba(6,182,212,0.95) 2.5px, transparent 2.5px) 100% 100% / 22px 2.5px no-repeat,
        linear-gradient(to top, rgba(6,182,212,0.95) 2.5px, transparent 2.5px) 100% 100% / 2.5px 22px no-repeat !important;
    animation: hudGlowPulse 3.5s ease-in-out infinite !important;
}

@keyframes hudGlowPulse {
    0%, 100% { filter: drop-shadow(0 0 2px rgba(6,182,212,0.45)); opacity: 0.8; }
    50%       { filter: drop-shadow(0 0 6px rgba(34,211,238,0.95)); opacity: 1.0; }
}

/* Cyber-Neon scan line overlay inside stImage */
div[data-testid="stImage"]::after {
    content: '' !important;
    position: absolute !important;
    left: 0 !important;
    width: 100% !important;
    height: 2px !important;
    background: linear-gradient(90deg, transparent, rgba(6,182,212,0.95), #22d3ee, rgba(6,182,212,0.95), transparent) !important;
    box-shadow: 0 0 10px rgba(6,182,212,0.8), 0 0 25px rgba(6,182,212,0.4) !important;
    z-index: 10 !important;
    pointer-events: none !important;
    animation: scanMove 4.5s ease-in-out infinite !important;
}

/* ─── AI PULSE BAR ────────────────────────────────────────────────────────── */
.ai-pulse-bar {
    display: flex; align-items: center; justify-content: center;
    gap: 0.45rem; padding: 0.32rem;
    background: rgba(4,8,20,0.9);
    border-top: 1px solid rgba(6,182,212,0.1);
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.58rem; color: #475569; letter-spacing: 0.8px;
}
.pulse-square {
    width: 4px; height: 4px; border-radius: 1.5px;
    animation: pulseDot 1.4s ease-in-out infinite;
}
.sq1 { background: #0891b2; animation-delay: 0s; }
.sq2 { background: #7c3aed; animation-delay: 0.2s; }
.sq3 { background: #06b6d4; animation-delay: 0.4s; }
.sq4 { background: #818cf8; animation-delay: 0.6s; }

/* ─── GESTURE DETECTION CARD ─────────────────────────────────────────────── */
.detect-wrap { text-align: center; padding: 0.45rem 0.4rem 0.35rem; }
.detect-emoji {
    font-size: 1.9rem; display: block; margin-bottom: 0.2rem;
    animation: floatUp 2.8s ease-in-out infinite;
    filter: drop-shadow(0 0 10px rgba(139,92,246,0.6));
}
.detect-label {
    font-size: 0.55rem; font-weight: 700; letter-spacing: 2.5px;
    color: #475569; text-transform: uppercase; margin-bottom: 0.15rem;
}
.detect-gesture {
    font-family: 'Orbitron', monospace;
    font-size: 1.1rem; font-weight: 800;
    background: linear-gradient(135deg, #ffffff 0%, #a78bfa 45%, #22d3ee 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; line-height: 1.2;
    letter-spacing: -0.2px;
    min-height: 28px;
    animation: textGlowCyan 3s ease-in-out infinite;
}
.detect-glow-bar {
    width: 48px; height: 2px; margin: 0.35rem auto 0;
    background: linear-gradient(90deg, #0891b2, #7c3aed, #22d3ee);
    background-size: 200% 100%;
    border-radius: 2px;
    box-shadow: 0 0 8px rgba(6,182,212,0.6);
    animation: gradientShift 3s ease infinite;
}

/* ─── CURRENT SIGN GLOW BOX ──────────────────────────────────────────────── */
.sign-glow-box {
    background: rgba(34,211,238,0.04);
    border: 1px solid rgba(34,211,238,0.25);
    border-radius: 10px;
    padding: 0.45rem 0.7rem;
    margin-top: 0;
    text-align: center;
    animation: neonPulse 3s ease-in-out infinite;
}
.sgb-label {
    font-size: 0.55rem; font-weight: 700; letter-spacing: 2.5px;
    color: #0e7490; text-transform: uppercase; margin-bottom: 0.2rem;
}
.sgb-sign {
    font-family: 'Orbitron', monospace;
    font-size: 1rem; font-weight: 800;
    color: #22d3ee;
    text-shadow: 0 0 12px rgba(34,211,238,0.8), 0 0 30px rgba(34,211,238,0.3);
    animation: textGlowCyan 2.5s ease-in-out infinite;
    min-height: 24px;
    display: flex; align-items: center; justify-content: center;
}

/* ─── CONFIDENCE BAR ─────────────────────────────────────────────────────── */
.conf-wrap { margin-top: 0; }
.conf-row {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 0.3rem;
}
.conf-lbl { font-size: 0.58rem; font-weight: 700; color: #64748b; letter-spacing: 2px; text-transform: uppercase; }
.conf-val {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.88rem; font-weight: 700;
    background: linear-gradient(90deg, #22d3ee, #a78bfa);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text;
}
.conf-track {
    height: 7px; background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.04);
    border-radius: 999px; overflow: hidden; position: relative;
}
.conf-fill {
    height: 100%; border-radius: 999px;
    transition: width 0.45s cubic-bezier(0.25,1,0.5,1);
    position: relative;
}
.conf-fill::after {
    content: ''; position: absolute;
    right: 0; top: 50%; transform: translateY(-50%);
    width: 8px; height: 8px; background: white;
    border-radius: 50%;
    box-shadow: 0 0 8px rgba(255,255,255,0.9);
}
.conf-ticks { display: flex; justify-content: space-between; margin-top: 0.25rem; }
.conf-tick { font-size: 0.54rem; color: #334155; font-weight: 600; }

/* ─── STATUS BANNERS ─────────────────────────────────────────────────────── */
.status-live {
    display: flex; align-items: center; gap: 0.5rem;
    padding: 0.38rem 0.7rem; border-radius: 10px;
    background: rgba(16,185,129,0.07); border: 1px solid rgba(16,185,129,0.25);
    color: #34d399; font-size: 0.68rem; font-weight: 500;
    margin-bottom: 0.5rem; animation: slideIn 0.4s ease;
}
.status-idle {
    display: flex; align-items: center; gap: 0.5rem;
    padding: 0.38rem 0.7rem; border-radius: 10px;
    background: rgba(71,85,105,0.07); border: 1px solid rgba(71,85,105,0.2);
    color: #64748b; font-size: 0.68rem; font-weight: 500;
    margin-bottom: 0.5rem;
}
.status-err {
    display: flex; align-items: center; gap: 0.5rem;
    padding: 0.38rem 0.7rem; border-radius: 10px;
    background: rgba(239,68,68,0.07); border: 1px solid rgba(239,68,68,0.25);
    color: #f87171; font-size: 0.68rem; font-weight: 500;
    margin-bottom: 0.5rem;
}

/* ─── LOGS TERMINAL ──────────────────────────────────────────────────────── */
.log-terminal {
    background: rgba(2,5,12,0.9);
    border: 1px solid rgba(6,182,212,0.12);
    border-radius: 10px;
    padding: 0.45rem 0.6rem;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.63rem;
    line-height: 1.6;
    overflow-y: auto;
    max-height: 165px;
    color: #22d3ee;
    box-shadow: inset 0 0 20px rgba(0,0,0,0.6), 0 0 8px rgba(6,182,212,0.05);
}
.log-terminal::before {
    content: '─── SYSTEM LOG ──────────────';
    display: block;
    color: #1e3a4a;
    font-size: 0.55rem;
    letter-spacing: 1px;
    margin-bottom: 0.28rem;
    border-bottom: 1px solid rgba(6,182,212,0.08);
    padding-bottom: 0.2rem;
}
.log-sys  { color: #22d3ee; }
.log-pred { color: #4ade80; }
.log-spk  { color: #c084fc; }
.log-err  { color: #f87171; }
.log-warn { color: #fbbf24; }
.log-line { display: block; padding: 0.02rem 0; animation: logEntry 0.3s ease; }
.log-line:hover { background: rgba(6,182,212,0.05); padding-left: 3px; border-radius: 3px; }
.log-prompt { color: #1e3a4a; margin-right: 3px; }

/* ─── BUTTON OVERRIDES ────────────────────────────────────────────────────── */
.stButton > button {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 700 !important; font-size: 0.74rem !important;
    border-radius: 10px !important; padding: 0.42rem 1rem !important;
    border: none !important; width: 100% !important;
    transition: all 0.28s ease !important;
    letter-spacing: 0.4px !important;
}
div[data-testid="stButton"]:first-of-type > button {
    background: linear-gradient(135deg, #0891b2, #1d4ed8) !important;
    color: white !important;
    box-shadow: 0 3px 14px rgba(8,145,178,0.4) !important;
}
div[data-testid="stButton"]:first-of-type > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(8,145,178,0.55) !important;
}
div[data-testid="stButton"]:nth-of-type(2) > button {
    background: rgba(239,68,68,0.09) !important;
    color: #f87171 !important;
    border: 1px solid rgba(239,68,68,0.28) !important;
}
div[data-testid="stButton"]:nth-of-type(2) > button:hover {
    background: rgba(239,68,68,0.18) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 5px 16px rgba(239,68,68,0.2) !important;
}

/* ─── STCOL FIXES ────────────────────────────────────────────────────────── */
div[data-testid="stHorizontalBlock"] > div[data-testid="stVerticalBlock"] {
    padding-left: 0.4rem !important;
    padding-right: 0.4rem !important;
}
hr { border-color: rgba(255,255,255,0.04) !important; margin: 0.7rem 0 !important; }

/* ─── MINI GRID STATS ────────────────────────────────────────────────────── */
.mini-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 0.3rem; margin-top: 0.4rem; }
.mini-stat {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 8px; padding: 0.32rem 0.5rem;
    transition: border-color 0.3s, box-shadow 0.3s;
}
.mini-stat:hover {
    border-color: rgba(6,182,212,0.2);
    box-shadow: 0 0 10px rgba(6,182,212,0.06);
}
.ms-label { font-size: 0.53rem; color: #334155; display: block; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; }
.ms-val   { font-family: 'Share Tech Mono', monospace; font-size: 0.82rem; color: #22d3ee; font-weight: 700; }
.ms-val-v { font-family: 'Share Tech Mono', monospace; font-size: 0.75rem; color: #a78bfa; font-weight: 700; }

/* ─── FOOTER ─────────────────────────────────────────────────────────────── */
.cyber-footer {
    text-align: center; padding: 0.8rem 1.5rem;
    border-top: 1px solid rgba(255,255,255,0.04);
    color: #334155; font-size: 0.62rem; font-weight: 500;
    letter-spacing: 0.5px; margin-top: 1rem;
}
.cyber-footer span {
    background: linear-gradient(90deg, #22d3ee, #a78bfa);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; font-weight: 700;
}
</style>
""", unsafe_allow_html=True)


# ── TOP NAV ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="cyber-nav">
  <div class="nav-brand">
    <div class="nav-orb">🔮</div>
    <div>
      <div class="nav-title">GESTURE RECOGNITION SYSTEM</div>
      <div class="nav-sub">Real-Time Computer Vision · AI Platform v2.0</div>
    </div>
  </div>
  <div class="nav-right">
    <div class="live-badge">
      <span class="pulse-dot"></span>
      SYSTEM OPERATIONAL
    </div>
  </div>
</div>
""", unsafe_allow_html=True)


# ── Download MediaPipe model ───────────────────────────────────────────────────
TASK_FILE = "hand_landmarker.task"
if not os.path.exists(TASK_FILE):
    with st.spinner("📥 Downloading MediaPipe hand tracking model…"):
        urllib.request.urlretrieve(
            "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
            TASK_FILE
        )

# ── MediaPipe setup ────────────────────────────────────────────────────────────
BaseOptions        = mp.tasks.BaseOptions
HandLandmarker     = mp.tasks.vision.HandLandmarker
HandLandmarkerOpts = mp.tasks.vision.HandLandmarkerOptions
VisionRunMode      = mp.tasks.vision.RunningMode

options = HandLandmarkerOpts(
    base_options=BaseOptions(model_asset_path=TASK_FILE),
    running_mode=VisionRunMode.IMAGE,
    num_hands=2
)
landmarker = HandLandmarker.create_from_options(options)

# ── Dataset & model helpers ────────────────────────────────────────────────────
DATASET_DIR = "dataset"
os.makedirs(DATASET_DIR, exist_ok=True)

def get_classes():
    classes = [d for d in os.listdir(DATASET_DIR) if os.path.isdir(os.path.join(DATASET_DIR, d))]
    return sorted(classes) if classes else []

@st.cache_resource
def load_model():
    if not os.path.exists("gesture_model.keras"):
        return None
    try:
        return tf.keras.models.load_model("gesture_model.keras")
    except Exception:
        return None

# ── TTS ────────────────────────────────────────────────────────────────────────
def speak(text):
    def _run():
        try:
            import pythoncom; pythoncom.CoInitialize()
        except Exception:
            pass
        try:
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()

# ── Drawing helpers ────────────────────────────────────────────────────────────
HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),
    (0,5),(5,6),(6,7),(7,8),
    (5,9),(9,10),(10,11),(11,12),
    (9,13),(13,14),(14,15),(15,16),
    (13,17),(0,17),(17,18),(18,19),(19,20)
]

def draw_landmarks(rgb_image, result):
    annotated = np.copy(rgb_image)
    h, w, _ = annotated.shape
    if result.hand_landmarks:
        for hand in result.hand_landmarks:
            for c in HAND_CONNECTIONS:
                p1, p2 = hand[c[0]], hand[c[1]]
                cv2.line(annotated,
                         (int(p1.x*w), int(p1.y*h)),
                         (int(p2.x*w), int(p2.y*h)),
                         (0, 230, 230), 2)
            for lm in hand:
                cx, cy = int(lm.x*w), int(lm.y*h)
                cv2.circle(annotated, (cx, cy), 5, (160, 110, 255), -1)
                cv2.circle(annotated, (cx, cy), 2, (255, 255, 255), -1)
    return annotated

def draw_skeleton_black(rgb_image, result):
    h, w, _ = rgb_image.shape
    black = np.zeros((h, w, 3), dtype=np.uint8)
    if result.hand_landmarks:
        for hand in result.hand_landmarks:
            for c in HAND_CONNECTIONS:
                p1, p2 = hand[c[0]], hand[c[1]]
                cv2.line(black,
                         (int(p1.x*w), int(p1.y*h)),
                         (int(p2.x*w), int(p2.y*h)),
                         (255, 255, 255), 2)
            for lm in hand:
                cv2.circle(black, (int(lm.x*w), int(lm.y*h)), 4, (255,255,255), -1)
    return black

def extract_hand_roi(frame, hand_landmarks):
    h, w, _ = frame.shape
    xs = [int(lm.x * w) for lm in hand_landmarks]
    ys = [int(lm.y * h) for lm in hand_landmarks]
    pad = 50
    x0 = max(0, min(xs) - pad); x1 = min(w, max(xs) + pad)
    y0 = max(0, min(ys) - pad); y1 = min(h, max(ys) + pad)
    if x1 > x0 and y1 > y0:
        return frame[y0:y1, x0:x1]
    return None


# ── Pre-load info ──────────────────────────────────────────────────────────────
model_loaded = os.path.exists("gesture_model.keras")
classes      = get_classes()
num_classes  = len(classes)

# Gesture icons map
GESTURE_ICONS = {
    "hello":"👋","yes":"✅","no":"❌","thank you":"🙏","thanks":"🙏",
    "peace":"✌️","ok":"👌","love":"🤟","stop":"✋",
    "one":"☝️","two":"✌️","three":"🖖","four":"🖐️","five":"🖐️",
    "thumbs up":"👍","thumbs down":"👎","eight":"🤜","nine":"🤛",
    "zero":"✊","six":"🤙","seven":"🫵",
}

# ── Main Dashboard Wrapper ─────────────────────────────────────────────────────
st.markdown('<div class="dashboard-root">', unsafe_allow_html=True)

# ── Dynamic Cache Reload check ──
if st.session_state.get("model_retrained", False):
    st.cache_resource.clear()
    st.session_state["model_retrained"] = False

# ── Sidebar Navigation ──
with st.sidebar:
    st.markdown("""
    <div style="font-family:'Orbitron',monospace;font-size:0.85rem;font-weight:800;
         color:#22d3ee;letter-spacing:2px;margin-bottom:1.5rem;
         text-shadow:0 0 10px rgba(34,211,238,0.5);text-align:center;
         padding-bottom:0.5rem;border-bottom:1px solid rgba(6,182,212,0.15);">
      🔮 NAVIGATION
    </div>
    """, unsafe_allow_html=True)
    
    app_mode = st.radio(
        "Navigation",
        ["🤟 Real-Time Recognition", "📸 Collect Dataset", "⚙️ Train Model"],
        label_visibility="collapsed"
    )
    
    st.markdown("""
    <div style="margin-top:2.5rem;padding-top:1rem;border-top:1px solid rgba(255,255,255,0.05);
         font-size:0.58rem;color:#475569;text-align:center;line-height:1.4;">
      AI Platform v2.0<br>
      Real-Time Computer Vision
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1: REAL-TIME RECOGNITION
# ══════════════════════════════════════════════════════════════════════════════
if app_mode == "🤟 Real-Time Recognition":
    col_left, col_center, col_right = st.columns([2.2, 5, 2.8], gap="medium")

    # ── LEFT PANEL — SYSTEM CONTROLS ──
    with col_left:
        st.markdown("""
        <div style="font-family:'Orbitron',monospace;font-size:0.75rem;font-weight:800;
             color:#22d3ee;letter-spacing:2px;margin-bottom:0.9rem;
             text-shadow:0 0 10px rgba(34,211,238,0.5);">
          ⬡ &nbsp;SYSTEM CONTROLS
        </div>
        """, unsafe_allow_html=True)

        # Confidence Threshold Slider
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">⚙</span> Confidence Threshold</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="slider-label-row">
          <span class="slider-label">Min Detection Confidence</span>
        </div>
        """, unsafe_allow_html=True)
        confidence_threshold = st.slider(
            "conf_thresh", min_value=0.30, max_value=0.95,
            value=0.55, step=0.05, key="conf_slider",
            label_visibility="collapsed"
        )
        st.markdown(f"""
        <div style="text-align:right;margin-top:-0.3rem;margin-bottom:0.4rem;">
          <span class="slider-value">{confidence_threshold:.2f}</span>
        </div>
        <p style="font-size:0.62rem;color:#334155;margin-top:0.2rem;">
          Signals below this threshold are filtered out.
        </p>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Active Gestures
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">✦</span> Active Gestures</div>', unsafe_allow_html=True)
        rec_classes = get_classes()
        rec_num_classes = len(rec_classes)
        if rec_num_classes > 0:
            st.markdown(f'<p style="font-size:0.67rem;color:#475569;margin-bottom:0.5rem;">Tracking <strong style="color:#22d3ee;">{rec_num_classes}</strong> classes in real-time.</p>', unsafe_allow_html=True)
            tags_html = '<div class="gesture-tags">' + "".join(
                f'<span class="active-tag">{c}</span>' for c in rec_classes
            ) + '</div>'
            st.markdown(tags_html, unsafe_allow_html=True)
        else:
            st.markdown('<p style="font-size:0.67rem;color:#475569;">No gesture classes found.<br>Record custom classes in the dataset tab.</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Supported Signs Card
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">◈</span> Supported Signs</div>', unsafe_allow_html=True)
        all_signs = rec_classes if rec_classes else ["hello","yes","no","thanks","peace","ok","love","stop","one","two","three","four","five","thumbs up","thumbs down"]
        signs_html = '<div class="signs-scroll">'
        for i, s in enumerate(all_signs):
            icon = GESTURE_ICONS.get(s.lower(), "🤙")
            signs_html += f"""
            <div class="sign-item">
              <span class="sign-num">#{i+1:02d}</span>
              <span class="sign-dot"></span>
              <span class="sign-name">{icon} {s}</span>
            </div>"""
        signs_html += '</div>'
        st.markdown(signs_html, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Engine Status Card
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">⬡</span> Engine Status</div>', unsafe_allow_html=True)
        rec_model_loaded = os.path.exists("gesture_model.keras")
        if rec_model_loaded:
            st.markdown("""
            <div class="engine-badge engine-ok">
              <span class="engine-dot"></span>
              Models Loaded &amp; Ready
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="engine-badge engine-err">
              <span class="engine-dot"></span>
              No Model Found
            </div>
            """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="mini-stats">
          <div class="mini-stat">
            <span class="ms-label">Classes</span>
            <span class="ms-val">{rec_num_classes}</span>
          </div>
          <div class="mini-stat">
            <span class="ms-label">Pipeline</span>
            <span class="ms-val-v">Skel-CNN</span>
          </div>
          <div class="mini-stat">
            <span class="ms-label">Detector</span>
            <span class="ms-val-v">MediaPipe</span>
          </div>
          <div class="mini-stat">
            <span class="ms-label">Backend</span>
            <span class="ms-val-v">TF/Keras</span>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Environment Status Widget
        _time_str = time.strftime("%H:%M")
        _date_str = time.strftime("%d %b %Y")
        st.markdown(f"""
        <div class="weather-widget">
          <div class="weather-label">System Environment</div>
          <div class="weather-top">
            <span class="weather-icon">🖥️</span>
            <span class="weather-temp">{_time_str}</span>
          </div>
          <div class="weather-stats">
            <div class="w-stat">
              <span class="w-stat-label">Date</span>
              <span class="w-stat-val">{_date_str}</span>
            </div>
            <div class="w-stat">
              <span class="w-stat-label">Mode</span>
              <span class="w-stat-val">LIVE AI</span>
            </div>
            <div class="w-stat">
              <span class="w-stat-label">Camera</span>
              <span class="w-stat-val">HD · 30fps</span>
            </div>
            <div class="w-stat">
              <span class="w-stat-label">Uptime</span>
              <span class="w-stat-val">Active</span>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    # ── CENTER PANEL — CAMERA FEED ──
    with col_center:
        st.markdown("""
        <div class="glass-cam">
          <div class="cam-topbar">
            <div class="cam-topbar-title">
              <span class="rec-dot"></span>
              Initialize Webcam Feed
            </div>
            <div class="cam-hud-right">
              <span class="hud-tag">HD</span>
              <span class="hud-tag">MediaPipe</span>
              <span class="hud-tag">30fps</span>
              📷
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        FRAME_WINDOW = st.image([], use_container_width=True)

        # AI Pulse bar
        st.markdown("""
        <div class="ai-pulse-bar">
          <div class="pulse-square sq1"></div>
          <div class="pulse-square sq2"></div>
          <div class="pulse-square sq3"></div>
          <div class="pulse-square sq4"></div>
          AI Processing &nbsp;·&nbsp; MediaPipe Hand Landmarker &nbsp;·&nbsp; CNN Classifier &nbsp;·&nbsp; Real-Time Inference
        </div>
        """, unsafe_allow_html=True)

        # Controls Row
        st.markdown('<div style="height:0.55rem;"></div>', unsafe_allow_html=True)
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            run  = st.button("▶  Start Webcam", key="btn_start")
        with btn_col2:
            stop = st.button("■  Stop", key="btn_stop")

        if run:  st.session_state["webcam_active"] = True
        if stop: st.session_state["webcam_active"] = False
        webcam_active = st.session_state.get("webcam_active", False)

    # ── RIGHT PANEL — REAL-TIME OUTPUT ──
    with col_right:
        st.markdown("""
        <div style="font-family:'Orbitron',monospace;font-size:0.75rem;font-weight:800;
             color:#a78bfa;letter-spacing:2px;margin-bottom:0.9rem;
             text-shadow:0 0 10px rgba(167,139,250,0.5);">
          ◈ &nbsp;REAL-TIME OUTPUT
        </div>
        """, unsafe_allow_html=True)

        # Status Banner
        status_ph = st.empty()
        status_ph.markdown("""
        <div class="status-idle">
          <span>◉</span>
          <span>Webcam inactive — press <strong>Start</strong></span>
        </div>
        """, unsafe_allow_html=True)

        # Detection Card
        st.markdown("""
        <div class="glass-output">
          <div class="sec-title"><span class="icon">◈</span> Detected Gesture</div>
        """, unsafe_allow_html=True)
        gesture_ph = st.empty()
        gesture_ph.markdown("""
        <div class="detect-wrap">
          <span class="detect-emoji">🤚</span>
          <div class="detect-label">Awaiting Detection</div>
          <div class="detect-gesture">— — —</div>
          <div class="detect-glow-bar"></div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Current Sign Glowing Box
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">◉</span> Current Sign</div>', unsafe_allow_html=True)
        sign_ph = st.empty()
        sign_ph.markdown("""
        <div class="sign-glow-box">
          <div class="sgb-label">Live Detection</div>
          <div class="sgb-sign">— — —</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Confidence Score Card
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        conf_ph = st.empty()
        conf_ph.markdown("""
        <div class="conf-wrap">
          <div class="conf-row">
            <span class="conf-lbl">Confidence Score</span>
            <span class="conf-val">0%</span>
          </div>
          <div class="conf-track">
            <div class="conf-fill" style="width:0%;background:linear-gradient(90deg,#0891b2,#7c3aed);"></div>
          </div>
          <div class="conf-ticks">
            <span class="conf-tick">0%</span>
            <span class="conf-tick">25%</span>
            <span class="conf-tick">50%</span>
            <span class="conf-tick">75%</span>
            <span class="conf-tick">100%</span>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Logs Terminal
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">▸</span> Terminal Logs</div>', unsafe_allow_html=True)
        logs_ph = st.empty()
        logs_ph.markdown("""
        <div class="log-terminal">
          <span class="log-line"><span class="log-prompt">$&gt;</span><span class="log-sys">.sys:01 Engine initialised. Awaiting activation.</span></span>
          <span class="log-line"><span class="log-prompt">$&gt;</span><span class="log-sys">.sys:02 Models Loaded &amp; Ready. Standing by.</span></span>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Recognition Active Loop ──
    if webcam_active:
        model   = load_model()
        classes = get_classes()

        if model is None:
            status_ph.markdown("""
            <div class="status-err">⚠ <strong>No trained model.</strong> Train the model in the Train tab first.</div>
            """, unsafe_allow_html=True)
        elif len(classes) == 0:
            status_ph.markdown("""
            <div class="status-err">⚠ <strong>No gesture classes in dataset/.</strong> Collect data first.</div>
            """, unsafe_allow_html=True)
        else:
            status_ph.markdown("""
            <div class="status-live">
              <span class="pulse-dot" style="background:#10b981;"></span>
              <strong>LIVE</strong> &nbsp;·&nbsp; Real-time gesture recognition active
            </div>
            """, unsafe_allow_html=True)

            cap              = cv2.VideoCapture(0)
            pred_history     = []
            recent_gestures  = []
            log_lines        = [
                ('<span class="log-prompt">$&gt;</span><span class="log-sys">.sys:01 Camera opened. Stream active.</span>'),
                ('<span class="log-prompt">$&gt;</span><span class="log-sys">.sys:02 Models loaded. Recognition running.</span>'),
            ]
            last_spoken      = ""
            last_speech_time = time.time()
            SMOOTH_WIN       = 8
            frame_count      = 0

            while cap.isOpened() and st.session_state.get("webcam_active", False):
                ret, frame = cap.read()
                if not ret:
                    break

                frame_count += 1
                frame   = cv2.flip(frame, 1)
                rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_img  = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                result  = landmarker.detect(mp_img)
                drawn   = draw_landmarks(rgb, result)

                current_gesture    = "None"
                display_confidence = 0.0

                if result.hand_landmarks:
                    hand_lms = result.hand_landmarks[0]
                    skel     = draw_skeleton_black(rgb, result)
                    roi      = extract_hand_roi(skel, hand_lms)

                    if roi is not None and roi.shape[0] > 0 and roi.shape[1] > 0:
                        roi_r = cv2.resize(roi, (64, 64))
                        roi_n = roi_r.astype("float32") / 255.0
                        roi_i = np.reshape(roi_n, (1, 64, 64, 3))

                        preds    = model.predict(roi_i, verbose=0)
                        class_id = int(np.argmax(preds))
                        conf     = float(np.max(preds))

                        if conf > confidence_threshold and class_id < len(classes):
                            current_gesture = classes[class_id]
                            pred_history.append(current_gesture)
                            display_confidence = conf
                        else:
                            pred_history.append("None")
                    else:
                        pred_history.append("None")
                else:
                    pred_history.append("None")

                if len(pred_history) > SMOOTH_WIN:
                    pred_history.pop(0)
                if pred_history:
                    current_gesture = max(set(pred_history), key=pred_history.count)

                # Overlay prediction on frame
                if current_gesture != "None":
                    cv2.rectangle(drawn, (0, 0), (380, 62), (2, 5, 18), -1)
                    cv2.putText(drawn, current_gesture,
                                (12, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 230, 230), 2)
                    cv2.putText(drawn, f"({display_confidence:.2f})",
                                (260, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (170, 120, 255), 2)

                FRAME_WINDOW.image(drawn, use_container_width=True)

                # Update gesture output card
                icon  = GESTURE_ICONS.get(current_gesture.lower(), "🤙") if current_gesture != "None" else "🤚"
                label = "Detected Gesture" if current_gesture != "None" else "Awaiting Detection"
                name  = current_gesture if current_gesture != "None" else "— — —"

                gesture_ph.markdown(f"""
                <div class="detect-wrap">
                  <span class="detect-emoji">{icon}</span>
                  <div class="detect-label">{label}</div>
                  <div class="detect-gesture">{name}</div>
                  <div class="detect-glow-bar"></div>
                </div>
                """, unsafe_allow_html=True)

                # Update current sign
                sign_display = current_gesture.upper() if current_gesture != "None" else "— — —"
                sign_ph.markdown(f"""
                <div class="sign-glow-box">
                  <div class="sgb-label">Live Detection</div>
                  <div class="sgb-sign">{sign_display}</div>
                </div>
                """, unsafe_allow_html=True)

                # Update confidence bar
                conf_pct = int(display_confidence * 100) if current_gesture != "None" else 0
                if conf_pct >= 85:
                    bar_color = "linear-gradient(90deg, #10b981, #3b82f6)"
                    val_color = "#10b981"
                elif conf_pct >= 60:
                    bar_color = "linear-gradient(90deg, #f59e0b, #fb923c)"
                    val_color = "#fbbf24"
                else:
                    bar_color = "linear-gradient(90deg, #0891b2, #7c3aed)"
                    val_color = "#22d3ee"

                conf_ph.markdown(f"""
                <div class="conf-wrap">
                  <div class="conf-row">
                    <span class="conf-lbl">Confidence Score</span>
                    <span class="conf-val" style="color:{val_color};">{conf_pct}%</span>
                  </div>
                  <div class="conf-track">
                    <div class="conf-fill" style="width:{conf_pct}%;background:{bar_color};"></div>
                  </div>
                  <div class="conf-ticks">
                    <span class="conf-tick">0%</span>
                    <span class="conf-tick">25%</span>
                    <span class="conf-tick">50%</span>
                    <span class="conf-tick">75%</span>
                    <span class="conf-tick">100%</span>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                # Logs Terminal updates
                if current_gesture != "None":
                    ts = time.strftime("%H:%M:%S")
                    lnum = 30 + len(log_lines) % 970
                    log_lines.append(
                        f'<span class="log-prompt">$&gt;</span>'
                        f'<span class="log-pred">.det:{lnum} [{ts}] Gesture=\'{current_gesture}\' conf={display_confidence:.3f}</span>'
                    )
                    recent_gestures.append((current_gesture, ts))
                    if len(recent_gestures) > 6:
                        recent_gestures.pop(0)

                if frame_count % 30 == 0:
                    ts = time.strftime("%H:%M:%S")
                    log_lines.append(
                        f'<span class="log-prompt">$&gt;</span>'
                        f'<span class="log-warn">.frm:{frame_count} [{ts}] Frame processed — stream OK</span>'
                    )

                if len(log_lines) > 80:
                    log_lines = log_lines[-80:]

                logs_html = '<div class="log-terminal">' + "".join(
                    f'<span class="log-line">{l}</span>' for l in reversed(log_lines[-18:])
                ) + '</div>'
                logs_ph.markdown(logs_html, unsafe_allow_html=True)

                # TTS
                if current_gesture != "None":
                    if current_gesture != last_spoken and (time.time() - last_speech_time) > 3.0:
                        speak(current_gesture)
                        log_lines.append(
                            f'<span class="log-prompt">$&gt;</span>'
                            f'<span class="log-spk">.tts:  Speaking: \'{current_gesture}\'</span>'
                        )
                        last_spoken      = current_gesture
                        last_speech_time = time.time()
                else:
                    if (time.time() - last_speech_time) > 2.0:
                        last_spoken = ""

            cap.release()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2: DATASET COLLECTION
# ══════════════════════════════════════════════════════════════════════════════
elif app_mode == "📸 Collect Dataset":
    col_coll_left, col_coll_center, col_coll_right = st.columns([3.2, 4.8, 4], gap="medium")

    # ── Collection controls left ──
    with col_coll_left:
        st.markdown("""
        <div style="font-family:'Orbitron',monospace;font-size:0.75rem;font-weight:800;
             color:#ef4444;letter-spacing:2px;margin-bottom:0.9rem;
             text-shadow:0 0 10px rgba(239,68,68,0.5);">
          ⬡ &nbsp;COLLECTION SETTINGS
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">📸</span> Gesture Info</div>', unsafe_allow_html=True)
        new_gesture_name = st.text_input("Gesture Name", value="", placeholder="e.g. Help, Peace...", key="txt_gest_name")
        capture_frames_limit = st.slider("Frames to Capture", min_value=100, max_value=1000, value=500, step=50, key="sld_frame_limit")
        countdown_seconds = st.slider("Countdown Delay (s)", min_value=2, max_value=10, value=5, key="sld_delay")
        start_capture = st.button("🔴  Start Capturing Data", key="btn_start_capture")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">📊</span> Existing Datasets</div>', unsafe_allow_html=True)
        coll_classes = get_classes()
        if coll_classes:
            stats_html = '<div class="signs-scroll">'
            for c in coll_classes:
                c_dir = os.path.join(DATASET_DIR, c)
                c_count = len([f for f in os.listdir(c_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]) if os.path.exists(c_dir) else 0
                stats_html += f"""
                <div class="sign-item">
                  <span class="sign-name">📁 &nbsp;{c}</span>
                  <span style="margin-left:auto;font-family:'Share Tech Mono',monospace;color:#22d3ee;font-weight:700;">{c_count} frames</span>
                </div>"""
            stats_html += '</div>'
            st.markdown(stats_html, unsafe_allow_html=True)
        else:
            st.markdown("<p style='font-size:0.67rem;color:#475569;'>No datasets collected yet.</p>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Webcam record center ──
    with col_coll_center:
        st.markdown("""
        <div class="glass-cam">
          <div class="cam-topbar">
            <div class="cam-topbar-title" style="color:#ef4444;">
              <span class="rec-dot" style="background:#ef4444;box-shadow:0 0 8px rgba(239,68,68,0.85);"></span>
              DATASET RECORDER FEED
            </div>
            <div class="cam-hud-right">
              <span class="hud-tag" style="color:#ef4444;border-color:rgba(239,68,68,0.25);">Skeleton Crop</span>
              📷
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        COLL_FRAME_WINDOW = st.image([], use_container_width=True)

    # ── Live crop and guidelines right ──
    with col_coll_right:
        st.markdown("""
        <div style="font-family:'Orbitron',monospace;font-size:0.75rem;font-weight:800;
             color:#fbbf24;letter-spacing:2px;margin-bottom:0.9rem;
             text-shadow:0 0 10px rgba(251,191,36,0.5);">
          ◈ &nbsp;RECORDER PREVIEW
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="glass-output" style="border-color:rgba(251,191,36,0.22);animation:none;">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">🖼️</span> Live Extracted ROI</div>', unsafe_allow_html=True)
        st.markdown("<p style='font-size:0.62rem;color:#64748b;margin-bottom:0.4rem;'>This is exactly what the CNN model will see:</p>", unsafe_allow_html=True)
        
        preview_col1, preview_col2 = st.columns([1, 2])
        with preview_col1:
            ROI_PREVIEW = st.image([], width=110)
        with preview_col2:
            st.markdown("<div style='font-size:0.58rem;color:#475569;margin-top:0.4rem;line-height:1.4;'>Skeleton must be centered, cropped, and drawn in white on a black background (64x64).</div>", unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">📝</span> Collection Progress</div>', unsafe_allow_html=True)
        coll_status_ph = st.empty()
        coll_status_ph.markdown("""
        <div class="status-idle">
          <span>◉</span>
          <span>Awaiting start — configure settings and click <strong>Start Capturing</strong>.</span>
        </div>
        """, unsafe_allow_html=True)
        
        coll_progress_ph = st.empty()
        coll_progress_ph.markdown("""
        <div class="conf-wrap">
          <div class="conf-row">
            <span class="conf-lbl">Frames Captured</span>
            <span class="conf-val" style="color:#64748b;">0% (0 / 500)</span>
          </div>
          <div class="conf-track">
            <div class="conf-fill" style="width:0%;background:linear-gradient(90deg,#ef4444,#fbbf24);"></div>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">💡</span> Guidelines</div>', unsafe_allow_html=True)
        st.markdown("""
        <ol style="font-size:0.62rem;color:#94a3b8;padding-left:0.85rem;line-height:1.5;margin-bottom:0;">
          <li>Position your hand inside the webcam frame during the countdown.</li>
          <li>Slowly tilt, rotate, and move your hand during capturing to make the model robust.</li>
          <li>Keep your hand at different distances.</li>
          <li>Avoid capturing background clutter or multiple hands.</li>
        </ol>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Capturing Action Loop ──
    if start_capture:
        if not new_gesture_name.strip():
            coll_status_ph.markdown("""
            <div class="status-err">⚠ Gesture name cannot be empty!</div>
            """, unsafe_allow_html=True)
        else:
            gesture_folder_name = new_gesture_name.strip().capitalize()
            gesture_dir = os.path.join(DATASET_DIR, gesture_folder_name)
            os.makedirs(gesture_dir, exist_ok=True)
            
            # Clean folder before capture
            import glob
            for f in glob.glob(os.path.join(gesture_dir, "*")):
                try:
                    os.remove(f)
                except Exception:
                    pass

            # Countdown phase
            for s in range(countdown_seconds, 0, -1):
                coll_status_ph.markdown(f"""
                <div class="status-live" style="background:rgba(245,158,11,0.07);border:1px solid rgba(245,158,11,0.25);color:#fbbf24;">
                  <span class="pulse-dot" style="background:#fbbf24;animation:pulseDot 1s infinite;"></span>
                  <strong>GET READY!</strong> &nbsp;·&nbsp; Capture starting in {s}s...
                </div>
                """, unsafe_allow_html=True)
                time.sleep(1)

            # Frame capturing
            cap = cv2.VideoCapture(0)
            count = 0
            
            coll_status_ph.markdown("""
            <div class="status-live" style="background:rgba(239,68,68,0.07);border:1px solid rgba(239,68,68,0.25);color:#f87171;">
              <span class="pulse-dot" style="background:#ef4444;"></span>
              <strong>RECORDING ACTIVE</strong> &nbsp;·&nbsp; Keep hand visible in webcam frame
            </div>
            """, unsafe_allow_html=True)

            while cap.isOpened() and count < capture_frames_limit:
                ret, frame = cap.read()
                if not ret:
                    break

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                result = landmarker.detect(mp_img)
                drawn = draw_landmarks(rgb, result)

                if result.hand_landmarks:
                    hand_lms = result.hand_landmarks[0]
                    skel = draw_skeleton_black(rgb, result)
                    roi = extract_hand_roi(skel, hand_lms)

                    if roi is not None and roi.shape[0] > 0 and roi.shape[1] > 0:
                        roi_r = cv2.resize(roi, (64, 64))
                        
                        # Save preprocessed image
                        img_path = os.path.join(gesture_dir, f"{count}.jpg")
                        cv2.imwrite(img_path, roi_r)
                        
                        # Render ROI preview
                        ROI_PREVIEW.image(roi_r, use_container_width=False)
                        count += 1

                # Display stats on the frame
                cv2.rectangle(drawn, (0, 0), (320, 50), (2, 5, 18), -1)
                cv2.putText(drawn, f"Capturing: {count}/{capture_frames_limit}",
                            (12, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 230, 230), 2)
                
                COLL_FRAME_WINDOW.image(drawn, use_container_width=True)

                # Update Streamlit progress bar
                pct = int((count / capture_frames_limit) * 100)
                coll_progress_ph.markdown(f"""
                <div class="conf-wrap">
                  <div class="conf-row">
                    <span class="conf-lbl">Frames Captured</span>
                    <span class="conf-val" style="color:#fbbf24;">{pct}% ({count} / {capture_frames_limit})</span>
                  </div>
                  <div class="conf-track">
                    <div class="conf-fill" style="width:{pct}%;background:linear-gradient(90deg,#ef4444,#fbbf24);"></div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
                
                time.sleep(0.005)

            cap.release()
            
            # Finished capturing
            coll_status_ph.markdown(f"""
            <div class="status-live" style="background:rgba(16,185,129,0.07);border:1px solid rgba(16,185,129,0.25);color:#34d399;">
              <span>✅</span>
              <span>Successfully recorded <strong>{count}</strong> frames for <strong>{gesture_folder_name}</strong>!</span>
            </div>
            """, unsafe_allow_html=True)
            
            # Force refresh to update datasets list stats
            st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3: MODEL TRAINING
# ══════════════════════════════════════════════════════════════════════════════
elif app_mode == "⚙️ Train Model":
    col_tr_left, col_tr_center, col_tr_right = st.columns([3.5, 4.5, 4], gap="medium")

    # ── CNN Hyperparameters and stats left ──
    with col_tr_left:
        st.markdown("""
        <div style="font-family:'Orbitron',monospace;font-size:0.75rem;font-weight:800;
             color:#7c3aed;letter-spacing:2px;margin-bottom:0.9rem;
             text-shadow:0 0 10px rgba(124,58,237,0.5);">
          ⬡ &nbsp;MODEL CONFIGURATION
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">⚙</span> CNN Hyperparameters</div>', unsafe_allow_html=True)
        epochs_input = st.slider("Training Epochs", min_value=5, max_value=50, value=15, step=5, key="sld_epochs")
        batch_size_input = st.slider("Batch Size", min_value=16, max_value=128, value=32, step=16, key="sld_batch")
        start_training_btn = st.button("⚙️  Start Model Training", key="btn_start_training")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">📊</span> Dataset Breakdown</div>', unsafe_allow_html=True)
        tr_classes = get_classes()
        if tr_classes:
            summary_html = "<div class='signs-scroll'>"
            total_images = 0
            for idx, c in enumerate(tr_classes):
                c_dir = os.path.join(DATASET_DIR, c)
                c_count = len([f for f in os.listdir(c_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]) if os.path.exists(c_dir) else 0
                total_images += c_count
                summary_html += f"""
                <div class="sign-item">
                  <span class="sign-num">#{idx+1:02d}</span>
                  <span class="sign-name">📁 {c}</span>
                  <span style="margin-left:auto;font-family:'Share Tech Mono',monospace;color:#a78bfa;font-weight:700;">{c_count} frames</span>
                </div>"""
            summary_html += "</div>"
            st.markdown(summary_html, unsafe_allow_html=True)
            st.markdown(f"<p style='font-size:0.67rem;color:#94a3b8;margin-top:0.5rem;'>Total Classes: <strong style='color:#a78bfa;'>{len(tr_classes)}</strong> | Total Images: <strong style='color:#a78bfa;'>{total_images}</strong></p>", unsafe_allow_html=True)
        else:
            st.markdown("<p style='font-size:0.67rem;color:#475569;'>No dataset directories found. Record data first.</p>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Metric plots center ──
    with col_tr_center:
        st.markdown("""
        <div style="font-family:'Orbitron',monospace;font-size:0.75rem;font-weight:800;
             color:#22d3ee;letter-spacing:2px;margin-bottom:0.9rem;
             text-shadow:0 0 10px rgba(34,211,238,0.5);">
          ◈ &nbsp;TRAINING METRICS
        </div>
        """, unsafe_allow_html=True)

        tr_status_ph = st.empty()
        tr_status_ph.markdown("""
        <div class="status-idle">
          <span>◉</span>
          <span>Awaiting training — click <strong>Start Model Training</strong>.</span>
        </div>
        """, unsafe_allow_html=True)

        tr_progress_ph = st.empty()
        tr_progress_ph.markdown("""
        <div class="conf-wrap">
          <div class="conf-row">
            <span class="conf-lbl">Training Epoch Progress</span>
            <span class="conf-val" style="color:#64748b;">0% (0 / 15)</span>
          </div>
          <div class="conf-track">
            <div class="conf-fill" style="width:0%;background:linear-gradient(90deg,#7c3aed,#22d3ee);"></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">📈</span> Live Metrics Chart</div>', unsafe_allow_html=True)
        chart_accuracy_ph = st.empty()
        chart_loss_ph = st.empty()
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Console outputs right ──
    with col_tr_right:
        st.markdown("""
        <div style="font-family:'Orbitron',monospace;font-size:0.75rem;font-weight:800;
             color:#c084fc;letter-spacing:2px;margin-bottom:0.9rem;
             text-shadow:0 0 10px rgba(192,132,252,0.5);">
          ◈ &nbsp;TRAINING CONSOLE
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">▸</span> Training Log Console</div>', unsafe_allow_html=True)
        tr_log_ph = st.empty()
        tr_log_ph.markdown("""
        <div class="log-terminal">
          <span class="log-line"><span class="log-prompt">$&gt;</span><span class="log-sys">.sys:01 Standby... waiting to launch trainer.</span></span>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span class="icon">💡</span> Info</div>', unsafe_allow_html=True)
        st.markdown("""
        <p style="font-size:0.64rem;color:#94a3b8;line-height:1.5;margin-bottom:0;">
          Training runs a deep convolutional neural network (CNN) with early stopping. 
          The training will stop early if validation loss does not improve for 5 consecutive epochs to avoid overfitting.
        </p>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Training Callback & Execution ──
    if start_training_btn:
        classes = get_classes()
        if len(classes) < 2:
            tr_status_ph.markdown("""
            <div class="status-err">⚠ <strong>At least 2 gesture classes</strong> are required in dataset/ to train the model.</div>
            """, unsafe_allow_html=True)
        else:
            epochs_list = []
            train_acc_list = []
            val_acc_list = []
            train_loss_list = []
            val_loss_list = []
            
            tr_log_lines = ["<span class='log-prompt'>$&gt;</span><span class='log-sys'>.sys:01 Initializing dataset loader...</span>"]
            
            logs_html = '<div class="log-terminal">' + "".join(
                f'<span class="log-line">{l}</span>' for l in reversed(tr_log_lines[-12:])
            ) + '</div>'
            tr_log_ph.markdown(logs_html, unsafe_allow_html=True)

            def progress_callback(epoch, total_epochs, accuracy, loss, val_accuracy, val_loss):
                epochs_list.append(epoch)
                train_acc_list.append(accuracy)
                val_acc_list.append(val_accuracy)
                train_loss_list.append(loss)
                val_loss_list.append(val_loss)
                
                # Update progress bar
                pct = int((epoch / total_epochs) * 100)
                tr_progress_ph.markdown(f"""
                <div class="conf-wrap">
                  <div class="conf-row">
                    <span class="conf-lbl">Training Epoch Progress</span>
                    <span class="conf-val" style="color:#22d3ee;">{pct}% ({epoch} / {total_epochs})</span>
                  </div>
                  <div class="conf-track">
                    <div class="conf-fill" style="width:{pct}%;background:linear-gradient(90deg,#7c3aed,#22d3ee);"></div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Update logs terminal console
                ts = time.strftime("%H:%M:%S")
                tr_log_lines.append(
                    f"<span class='log-prompt'>$&gt;</span>"
                    f"<span class='log-pred'>.epc:{epoch:02d} [{ts}] acc={accuracy:.3f} val_acc={val_accuracy:.3f} loss={loss:.3f} val_loss={val_loss:.3f}</span>"
                )
                logs_html = '<div class="log-terminal">' + "".join(
                    f'<span class="log-line">{l}</span>' for l in reversed(tr_log_lines[-12:])
                ) + '</div>'
                tr_log_ph.markdown(logs_html, unsafe_allow_html=True)
                
                # Update live charts
                import pandas as pd
                chart_data_acc = pd.DataFrame({
                    "Train Accuracy": train_acc_list,
                    "Val Accuracy": val_acc_list
                }, index=epochs_list)
                chart_accuracy_ph.line_chart(chart_data_acc)
                
                chart_data_loss = pd.DataFrame({
                    "Train Loss": train_loss_list,
                    "Val Loss": val_loss_list
                }, index=epochs_list)
                chart_loss_ph.line_chart(chart_data_loss)

            tr_status_ph.markdown("""
            <div class="status-live">
              <span class="pulse-dot" style="background:#7c3aed;"></span>
              <strong>TRAINING STARTED</strong> &nbsp;·&nbsp; Preparing datasets...
            </div>
            """, unsafe_allow_html=True)
            
            try:
                from gesture_model import train_gesture_model
                
                # Clear Keras backend before training to prevent resource leakage
                tf.keras.backend.clear_session()
                
                history, classes = train_gesture_model(
                    epochs=epochs_input,
                    batch_size=batch_size_input,
                    progress_callback=progress_callback
                )
                
                tr_status_ph.markdown("""
                <div class="status-live" style="background:rgba(16,185,129,0.07);border:1px solid rgba(16,185,129,0.25);color:#34d399;">
                  <span>✅</span>
                  <span>Training Completed! Model successfully compiled and saved.</span>
                </div>
                """, unsafe_allow_html=True)
                
                # Add final log line
                tr_log_lines.append("<span class='log-prompt'>$&gt;</span><span class='log-sys'>.sys:99 Model compiled &amp; saved to 'gesture_model.keras'. Training complete!</span>")
                logs_html = '<div class="log-terminal">' + "".join(
                    f'<span class="log-line">{l}</span>' for l in reversed(tr_log_lines[-12:])
                ) + '</div>'
                tr_log_ph.markdown(logs_html, unsafe_allow_html=True)
                
                # Mark retrained in state to reload cache
                st.session_state["model_retrained"] = True
            except Exception as e:
                tr_status_ph.markdown(f"""
                <div class="status-err">⚠ <strong>Error during training:</strong> {str(e)}</div>
                """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)  # close dashboard-root

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="cyber-footer">
  <span>AI Gesture Recognition System</span> · Final Year MCA Project ·
  Built with MediaPipe · TensorFlow · Streamlit &nbsp;|&nbsp;
  Powered by <span>Deep Learning</span>
</div>
""", unsafe_allow_html=True)

