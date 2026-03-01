
import base64
import os

def optimize_and_encode(svg_content):
    clean_svg = " ".join(svg_content.split())
    b64 = base64.b64encode(clean_svg.encode('utf-8')).decode('utf-8')
    return f"data:image/svg+xml;base64,{b64}"

icons = {
    # Existing
    "physique": '''<svg viewBox="0 0 48 48" fill="none" stroke="#d4af37" stroke-width="2" width="22" height="22" xmlns="http://www.w3.org/2000/svg"><path d="M10 14h28l-2 16a8 8 0 0 1-8 8h-8a8 8 0 0 1-8-8L10 14Z" fill="rgba(212,175,55,0.1)"/><path d="M10 14V8a2 2 0 0 1 2-2h2 M38 14V8a2 2 0 0 0-2-2h-2"/><path d="M14 38v4 M34 38v4 M24 38v4"/></svg>''',
    "wisdom": '''<svg viewBox="0 0 48 48" fill="none" stroke="#4a9eff" stroke-width="2" width="22" height="22" xmlns="http://www.w3.org/2000/svg"><circle cx="24" cy="28" r="3" fill="rgba(74,158,255,0.2)"/><path d="M24 25V12M24 12l-4 4M24 12l4 4"/><path d="M21 28l-8 4c-2 1-3-1-2-3l3-6"/><path d="M27 28l8 4c2 1 3-1 2-3l-3-6"/></svg>''',
    "luck": '''<svg viewBox="0 0 48 48" fill="none" stroke="#4caf50" stroke-width="2" width="22" height="22" xmlns="http://www.w3.org/2000/svg"><ellipse cx="24" cy="24" rx="18" ry="8" transform="rotate(45 24 24)" stroke-opacity="0.6"/><ellipse cx="24" cy="24" rx="18" ry="8" transform="rotate(-45 24 24)" stroke-opacity="0.6"/><circle cx="36" cy="12" r="2" fill="#4caf50"/></svg>''',
    "charisma": '''<svg viewBox="0 0 48 48" fill="none" stroke="#e91e8c" stroke-width="2" width="22" height="22" xmlns="http://www.w3.org/2000/svg"><circle cx="24" cy="24" r="4" fill="rgba(233,30,140,0.2)"/><circle cx="24" cy="24" r="10" stroke-dasharray="2 2"/><path d="M24 2v4 M24 42v4 M2 24h4 M42 24h4"/></svg>''',
    
    # New
    "settings": '''<svg viewBox="0 0 24 24" fill="none" stroke="#a0a0a0" stroke-width="2" width="20" height="20" xmlns="http://www.w3.org/2000/svg"><path d="M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9c.26.6.87 1 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1Z"/></svg>''',
    "menu": '''<svg viewBox="0 0 24 24" fill="none" stroke="#a0a0a0" stroke-width="2" width="20" height="20" xmlns="http://www.w3.org/2000/svg"><path d="M4 6h16M4 12h16M4 18h16"/></svg>''',
    "undo": '''<svg viewBox="0 0 24 24" fill="none" stroke="#a0a0a0" stroke-width="2" width="16" height="16" xmlns="http://www.w3.org/2000/svg"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>''',
    "close": '''<svg viewBox="0 0 24 24" fill="none" stroke="#a0a0a0" stroke-width="2" width="20" height="20" xmlns="http://www.w3.org/2000/svg"><path d="M18 6L6 18M6 6l12 12"/></svg>''',
    "bag": '''<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="14" height="14" xmlns="http://www.w3.org/2000/svg"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>''',
    "item": '''<svg viewBox="0 0 24 24" fill="none" stroke="var(--text-highlight)" stroke-width="1.5" width="16" height="16" xmlns="http://www.w3.org/2000/svg"><polygon points="12,2 22,8.5 22,15.5 12,22 2,15.5 2,8.5"/><line x1="12" y1="22" x2="12" y2="8.5"/><line x1="22" y1="8.5" x2="2" y2="8.5"/></svg>'''
    
}

os.makedirs("src/utils", exist_ok=True)
js_content = "export const UI_ICONS = {\n"
for k, v in icons.items():
    js_content += f'  {k}: "{optimize_and_encode(v)}",\n'
js_content += "};\n"

with open("src/utils/ui_icons.js", "w", encoding="utf-8") as f:
    f.write(js_content)
