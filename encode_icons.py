
import base64

def optimize_and_encode(svg_content):
    # Remove newlines and extra spaces
    clean_svg = " ".join(svg_content.split())
    # Encode
    b64 = base64.b64encode(clean_svg.encode('utf-8')).decode('utf-8')
    return f"data:image/svg+xml;base64,{b64}"

icons = {
    "physique": '''<svg viewBox="0 0 48 48" fill="none" stroke="#d4af37" stroke-width="2" width="20" height="20" xmlns="http://www.w3.org/2000/svg"><path d="M10 14h28l-2 16a8 8 0 0 1-8 8h-8a8 8 0 0 1-8-8L10 14Z" fill="rgba(212,175,55,0.1)"/><path d="M10 14V8a2 2 0 0 1 2-2h2 M38 14V8a2 2 0 0 0-2-2h-2"/><path d="M14 38v4 M34 38v4 M24 38v4"/></svg>''',
    
    "wisdom": '''<svg viewBox="0 0 48 48" fill="none" stroke="#4a9eff" stroke-width="2" width="20" height="20" xmlns="http://www.w3.org/2000/svg"><circle cx="24" cy="28" r="3" fill="rgba(74,158,255,0.2)"/><path d="M24 25V12M24 12l-4 4M24 12l4 4"/><path d="M21 28l-8 4c-2 1-3-1-2-3l3-6"/><path d="M27 28l8 4c2 1 3-1 2-3l-3-6"/></svg>''',
    
    "luck": '''<svg viewBox="0 0 48 48" fill="none" stroke="#4caf50" stroke-width="2" width="20" height="20" xmlns="http://www.w3.org/2000/svg"><ellipse cx="24" cy="24" rx="18" ry="8" transform="rotate(45 24 24)" stroke-opacity="0.6"/><ellipse cx="24" cy="24" rx="18" ry="8" transform="rotate(-45 24 24)" stroke-opacity="0.6"/><circle cx="36" cy="12" r="2" fill="#4caf50"/></svg>''',
    
    "charisma": '''<svg viewBox="0 0 48 48" fill="none" stroke="#e91e8c" stroke-width="2" width="20" height="20" xmlns="http://www.w3.org/2000/svg"><circle cx="24" cy="24" r="4" fill="rgba(233,30,140,0.2)"/><circle cx="24" cy="24" r="10" stroke-dasharray="2 2"/><path d="M24 2v4 M24 42v4 M2 24h4 M42 24h4"/></svg>'''
}

print("const ICONS = {")
for key, svg in icons.items():
    print(f'  {key}: "{optimize_and_encode(svg)}",')
print("};")
