"""Visual do painel: toldo de feira, frutas brasileiras e fundo de calçadão."""
from base64 import b64encode

import streamlit as st

VERDE, AMARELO, CREME = "#1a7f37", "#ffcf33", "#fff8e6"


def imagem(svg):
    return "data:image/svg+xml;base64," + b64encode(svg.encode("utf-8")).decode()


# Ondas que se repetem no fundo da página
ONDAS = f"""<svg xmlns="http://www.w3.org/2000/svg" width="160" height="80" viewBox="0 0 160 80">
<rect width="160" height="80" fill="{CREME}"/>
<path d="M0 20 C40 -12 40 -12 80 20 S120 52 160 20 V44 C120 76 120 76 80 44 S40 12 0 44 Z" fill="#f6e3ae"/>
</svg>"""


def toldo():
    """Listras do toldo, com a ponta arredondada."""
    listras = "".join(
        f'<path d="M{x} 0 H{x + 50} V52 A25 22 0 0 1 {x} 52 Z" fill="{VERDE if i % 2 == 0 else AMARELO}"/>'
        for i, x in enumerate(range(0, 800, 50)))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 76">{listras}</svg>'


FRUTAS = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 130">
<g transform="translate(60 12)">
  <path d="M0 26 C-16 8 -30 8 -34 -2 C-18 -8 -6 0 0 12 C-4 -4 -4 -10 0 -14 C5 -10 5 -4 1 12 C7 0 18 -8 34 -2 C30 8 16 8 0 26Z" fill="#2c8f45"/>
  <ellipse cx="0" cy="64" rx="29" ry="42" fill="#f0a11e"/>
  <path d="M-24 42 L20 92 M-29 62 L6 103 M-8 24 L28 68 M24 42 L-20 92 M29 62 L-6 103 M8 24 L-28 68" stroke="#b96f0c" stroke-width="3"/>
</g>
<g transform="translate(165 20)">
  <path d="M-22 6 C-34 6 -40 24 -34 44 C-28 66 -14 74 0 74 C14 74 28 66 34 44 C40 24 34 6 22 6 C10 0 -10 0 -22 6Z" fill="#e8472b"/>
  <path d="M-22 22 C-28 32 -27 44 -20 54" stroke="#ff9a78" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M-16 74 C-20 94 -2 104 12 94 C24 86 18 76 8 72Z" fill="#7a5a3a"/>
  <path d="M0 4 V-12" stroke="#4e7a2c" stroke-width="6" stroke-linecap="round"/>
</g>
<g transform="translate(270 14)" stroke="#c98f00" stroke-width="2">
  <path d="M8 4 C-52 26 -52 82 -6 104 C-24 76 -16 38 18 12Z" fill="#ffd33d"/>
  <path d="M12 4 C-22 34 -18 84 26 100 C6 72 6 38 24 12Z" fill="#ffdf66"/>
  <path d="M16 4 C8 40 26 80 62 86 C38 66 28 36 28 8Z" fill="#ffd33d"/>
  <path d="M6 8 L14 -8 L28 -4 L28 12Z" fill="#6b5a1e"/>
</g>
<g transform="translate(385 14)">
  <circle cx="0" cy="60" r="40" fill="#dd2c2c"/>
  <path d="M-24 46 C-20 36 -14 32 -6 30" stroke="#ff8d80" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M0 26 L-24 20 L-9 14 L-14 0 L0 9 L14 0 L9 14 L24 20Z" fill="#2c8f45"/>
</g>
<g transform="translate(480 10)">
  <path d="M0 0 C-26 14 -26 78 0 104 C26 78 26 14 0 0Z" fill="#ffc928"/>
  <path d="M-9 16 V88 M0 8 V96 M9 16 V88 M-18 36 H18 M-19 52 H19 M-17 68 H17" stroke="#d99a00" stroke-width="2.5"/>
  <path d="M-2 108 C-44 88 -36 44 -26 32 C-24 66 -14 88 -2 108Z M2 108 C44 88 36 44 26 32 C24 66 14 88 2 108Z" fill="#2c8f45"/>
</g>
<g transform="translate(580 12)">
  <path d="M-6 10 C-44 18 -48 72 -10 94 C26 108 50 66 32 34 C24 16 8 8 -6 10Z" fill="#f28c28"/>
  <path d="M-6 10 C-44 18 -48 72 -10 94 C-26 66 -22 34 -6 10Z" fill="#5d9c3a"/>
  <path d="M-4 10 L0 -4" stroke="#6b4a1e" stroke-width="6" stroke-linecap="round"/>
  <path d="M0 0 C18 -16 38 -10 44 2 C28 10 12 8 0 0Z" fill="#2c8f45"/>
</g>
</svg>"""


def aplicar_visual():
    st.html(f"""<style>
    .stApp {{ background: {CREME} url("{imagem(ONDAS)}"); }}
    [data-testid="stHeader"] {{ background: transparent; }}
    .stMainBlockContainer {{
        background: #ffffff; border-radius: 0 0 24px 24px;
        padding-top: 0; box-shadow: 0 4px 24px rgba(90, 60, 0, .18);
    }}
    .feira {{ margin: 0 -1rem; text-align: center; }}
    .feira .toldo {{ display: block; width: 100%; }}
    .feira .frutas {{ width: min(88%, 480px); margin: 20px auto 0; display: block; }}
    .feira h1 {{ color: {VERDE}; font-size: 2.6rem; line-height: 1.15; margin: 0; padding: 12px 1rem 4px; }}
    .feira p {{ font-size: 1.15rem; margin: 0; padding: 0 1rem 8px; }}
    </style>
    <div class="feira">
      <img class="toldo" src="{imagem(toldo())}" alt="">
      <img class="frutas" src="{imagem(FRUTAS)}" alt="Abacaxi, caju, banana, tomate, milho e manga">
      <h1>Preço dos Alimentos</h1>
      <p>Veja o que está <b>caro</b> e o que está <b>barato</b> no seu estado.</p>
    </div>""")