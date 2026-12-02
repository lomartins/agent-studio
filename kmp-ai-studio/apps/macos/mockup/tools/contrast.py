#!/usr/bin/env python3
"""WCAG 2.2 contrast checker for track-design tokens.
Source of truth for the palette: PALETTE below. tokens.css is generated from it (--emit-css).
Rules: text pairs >= 4.5:1 (SC 1.4.3); UI/graphic pairs >= 3:1 (SC 1.4.11).
Usage: python3 contrast.py [--emit-css] [--json]
"""
import json, sys

def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

def lum(h):
    h = h.lstrip('#'); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)

def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

# Stone (basalt/marble) neutrals + jade primary + amethyst secondary + citrine accent
PALETTE = {
 'dark': {
  'bg': '#0E1312', 'surface': '#151C1A', 'surface-2': '#1D2724', 'surface-3': '#26322F',
  'border': '#6B7F79', 'border-subtle': '#2A3733',
  'text': '#E8EFED', 'text-muted': '#A3B3AE', 'text-faint': '#7F918B',
  'primary': '#34D3A5', 'on-primary': '#04120D', 'primary-hover': '#5FE0BB',
  'secondary': '#B49CFF', 'on-secondary': '#140B33',
  'accent': '#F3BE55', 'on-accent': '#1F1400',
  'success': '#6FD87A', 'warning': '#F3BE55', 'error': '#FF7A88', 'info': '#79B2FF',
  'focus': '#7FE8C8',
 },
 'light': {
  'bg': '#F3F6F5', 'surface': '#FFFFFF', 'surface-2': '#E9EFED', 'surface-3': '#DCE5E2',
  'border': '#7C8E88', 'border-subtle': '#CBD6D2',
  'text': '#101A17', 'text-muted': '#44564F', 'text-faint': '#5C6E68',
  'primary': '#0B7A63', 'on-primary': '#FFFFFF', 'primary-hover': '#096650',
  'secondary': '#5B3FC4', 'on-secondary': '#FFFFFF',
  'accent': '#8A5A00', 'on-accent': '#FFFFFF',
  'success': '#1B7A2B', 'warning': '#8A5A00', 'error': '#B3263A', 'info': '#1D5FBF',
  'focus': '#0B7A63',
 },
}

# (fg, bg, min, label)
def checks(t):
    P = []
    for bg in ('bg', 'surface', 'surface-2'):
        P += [('text', bg, 4.5, 'body text'), ('text-muted', bg, 4.5, 'secondary text')]
    P += [('text-faint', 'surface', 4.5, 'placeholder / hint (kept AA)')]
    P += [('on-primary', 'primary', 4.5, 'primary button label'),
          ('on-secondary', 'secondary', 4.5, 'secondary button label'),
          ('on-accent', 'accent', 4.5, 'accent chip label')]
    for k in ('primary', 'secondary', 'accent', 'success', 'warning', 'error', 'info'):
        P += [(k, 'surface', 4.5, f'{k} as text/link on surface'), (k, 'bg', 4.5, f'{k} as text on bg')]
    P += [('border', 'surface', 3.0, 'input/control boundary (SC 1.4.11)'),
          ('border', 'bg', 3.0, 'control boundary on bg'),
          ('focus', 'surface', 3.0, 'focus ring'), ('focus', 'bg', 3.0, 'focus ring on bg'),
          ('primary', 'surface-2', 3.0, 'primary icon on surface-2')]
    return P

def run():
    out, fails = {}, 0
    for mode, t in PALETTE.items():
        rows = []
        for fg, bg, mn, label in checks(t):
            r = ratio(t[fg], t[bg]); ok = r >= mn; fails += (not ok)
            rows.append({'fg': fg, 'bg': bg, 'fg_hex': t[fg], 'bg_hex': t[bg], 'ratio': round(r, 2), 'min': mn, 'pass': ok, 'use': label})
        out[mode] = rows
    return out, fails

def emit_css():
    lines = []
    for mode, sel in (('light', ':root, :root[data-theme="light"]'), ('dark', ':root[data-theme="dark"]')):
        lines.append(sel + ' {')
        for k, v in PALETTE[mode].items():
            lines.append(f'  --c-{k}: {v};')
        lines.append('}')
    return '\n'.join(lines)

if __name__ == '__main__':
    res, fails = run()
    if '--emit-css' in sys.argv:
        print(emit_css()); sys.exit(0)
    if '--json' in sys.argv:
        print(json.dumps(res, indent=1)); sys.exit(0 if not fails else 1)
    for mode, rows in res.items():
        print(f'== {mode}')
        for r in rows:
            print(f"{'PASS' if r['pass'] else 'FAIL'} {r['ratio']:>5} (min {r['min']}) {r['fg']:>13} {r['fg_hex']} on {r['bg']:<10} {r['bg_hex']}  {r['use']}")
    print(f'FAILS: {fails}'); sys.exit(1 if fails else 0)
