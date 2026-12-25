"""Leitura direta do ZIP, descritores e gráficos do laboratório LiDAR da aula 07."""

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import laspy
import matplotlib.pyplot as plt
import numpy as np
import open3d as o3d
import pandas as pd
import plotly.graph_objects as go


ARQUIVO = Path(__file__).resolve().parents[1] / "dados/amostras/arvores_JB.zip"
PASTAS = {
    "mangueiras_JB": "Mangueiras",
    "palmeiras_JB": "Palmeiras",
    "paubrasil_JB": "Pau-brasil",
    "seringueiras_JB": "Seringueiras",
    "iperosa_JB": "Ipê-rosa",
    "andirobas_JB": "Andirobas",
    "jaqueiras_JB": "Jaqueiras",
}


def mapa_inventario(inventario=ARQUIVO.with_name("jb.gpkg"), arquivo=ARQUIVO):
    """Exibe o inventário e destaca as copas com amostras no ZIP."""
    import folium
    import geopandas as gpd
    import xyzservices.providers as mapas

    copas = gpd.read_file(inventario, layer="itcs_biomass_jbrj").to_crs(4326)
    with ZipFile(arquivo) as zip_jb:
        ids = {
            int(item.stem.rsplit("_", 1)[-1])
            for item in map(PurePosixPath, zip_jb.namelist())
            if item.suffix.lower() == ".las"
        }
    amostras = copas["ITC_ID"].isin(ids)
    copas["nome"] = (copas["Genus"].fillna("Indeterminado").str.strip().str.rstrip("ÿ")
                     + " " + copas["Species"].fillna("sp."))
    copas["area"] = copas["area"].round(1)
    oeste, sul, leste, norte = copas.total_bounds
    mapa = folium.Map(location=[(sul+norte)/2, (oeste+leste)/2], tiles=None,
                      control_scale=True, max_zoom=21)
    mapa.get_root().header.add_child(folium.Element("""
        <style>
            .leaflet-container .leaflet-control-attribution { font-size: 9px; }
            .leaflet-tooltip table, .leaflet-popup-content table { font-size: 11px; }
        </style>
    """))
    folium.TileLayer(mapas.Esri.WorldImagery, name="Esri · Satélite",
                     max_native_zoom=19, max_zoom=21).add_to(mapa)
    folium.TileLayer(mapas.OpenStreetMap.Mapnik, name="OpenStreetMap", show=False,
                     max_native_zoom=19, max_zoom=21).add_to(mapa)

    campos = ["ITC_ID", "nome", "Tombo", "area", "H", "DAP"]
    rotulos = ["ITC_ID", "Nome científico", "Tombo", "Área da copa (m²)", "Altura (m)", "DAP (cm)"]
    for filtro, titulo, cor in [(~amostras, "Demais árvores", "#ffad33"),
                                (amostras, "Amostras LAS", "#09ddef")]:
        dados = copas.loc[filtro, campos + ["geometry"]]
        if dados.empty:
            continue
        folium.GeoJson(
            dados, name=f"{titulo} ({len(dados)})",
            style_function=lambda feature, cor=cor: {
                "color": cor, "weight": 2, "fillColor": cor, "fillOpacity": 0.32
            },
            highlight_function=lambda feature: {"color": "#142039", "fillOpacity": 0.7},
            tooltip=folium.GeoJsonTooltip(fields=campos[:2], aliases=rotulos[:2]),
            popup=folium.GeoJsonPopup(fields=campos, aliases=rotulos, localize=True),
        ).add_to(mapa)
    mapa.fit_bounds([[sul, oeste], [norte, leste]], padding=(25, 25))
    folium.LayerControl(collapsed=False).add_to(mapa)
    return mapa


@dataclass
class Laboratorio:
    """Coordenadas e atributos organizados por espécie e ITC_ID."""

    nuvens: dict[str, dict[int, np.ndarray]]
    atributos: dict[str, pd.DataFrame]
    raio: float


def carregar(arquivo=ARQUIVO, raio=1.0):
    """Lê os LAS pelo fluxo do ZIP e calcula os atributos uma vez por árvore."""
    if not np.isfinite(raio) or raio <= 0:
        raise ValueError("O raio deve ser positivo e finito.")
    nuvens = {nome: {} for nome in PASTAS.values()}
    with ZipFile(arquivo) as zip_jb:
        for entrada in zip_jb.infolist():
            caminho = PurePosixPath(entrada.filename)
            if caminho.suffix.lower() != ".las":
                continue
            nome = PASTAS[caminho.parent.name]
            itc = int(caminho.stem.rsplit("_", 1)[-1])
            if itc in nuvens[nome]:
                raise ValueError(f"ITC_ID repetido em {nome} ({itc})")
            with zip_jb.open(entrada) as fluxo:
                nuvens[nome][itc] = laspy.read(fluxo).xyz

    atributos = {}
    for nome, grupo in nuvens.items():
        if not grupo:
            raise ValueError(f"O ZIP não contém arquivos LAS de {nome}.")
        linhas = {itc: _atributos(xyz, raio) for itc, xyz in grupo.items()}
        tabela = pd.DataFrame.from_dict(linhas, orient="index")
        atributos[nome] = tabela.sort_index().rename_axis("ITC_ID")
    return Laboratorio(nuvens, atributos, raio)


PALETA = [
    '#00796b', '#ce5c16', '#4654b3', '#ab3375', '#286b98', '#89931b', '#bd373d',
    '#8954a7', '#008ca6', '#99652c', '#30934b', '#cb4279', '#395f89', '#cc8800',
    '#593991', '#009884', '#b04925', '#457fbe', '#64862f', '#923957', '#006978',
    '#e07349', '#6368bf', '#428561', '#a66a09', '#8d4b81'
]


CORES = {
    'Mangueiras': '#13687a', 'Palmeiras': '#bc4918', 'Pau-brasil': '#6741a5',
    'Seringueiras': '#347528', 'Ipê-rosa': '#bc2267', 'Andirobas': '#926600',
    'Jaqueiras': '#1852aa'
}


def _atributos(xyz, raio):
    # PCA global da nuvem, com os autovalores em ordem decrescente.
    l1, l2, l3 = np.linalg.eigvalsh(np.cov(xyz.T))[::-1]
    arvore_kd = o3d.geometry.KDTreeFlann(o3d.geometry.PointCloud(o3d.utility.Vector3dVector(xyz)))
    contagem = np.empty(len(xyz), dtype=int)
    centros = np.empty_like(xyz)
    mvc = np.empty((len(xyz), 3, 3))
    for i, q in enumerate(xyz):
        _, ids, _ = arvore_kd.search_radius_vector_3d(q, raio)
        ids = np.asarray(ids)
        viz = xyz[ids[ids != i]]
        contagem[i] = len(viz)
        if len(viz) >= 3:
            centros[i] = viz.mean(axis=0)
            delta = viz - centros[i]
            mvc[i] = delta.T @ delta / len(viz)

    # Estimar o plano quando houver ao menos três vizinhos não colineares.
    ok = contagem >= 3
    valores, vetores = np.linalg.eigh(mvc[ok])
    suporte = valores[:, 1] > 1e-12
    if not suporte.any():
        raise ValueError("Nenhuma vizinhança permite ajustar um plano. Aumente o raio.")
    valores, vetores = valores[suporte], vetores[suporte]
    normais = vetores[:, :, 0]  # eigh ordena do menor para o maior
    nz = np.clip(np.abs(normais[:, 2]), 0, 1)
    slope = np.degrees(np.arccos(nz))
    rug = np.abs(((xyz[ok][suporte] - centros[ok][suporte]) * normais).sum(axis=1))
    rms = np.sqrt(np.maximum(valores[:, 0], 0))

    N = np.median(contagem)
    return dict(total=len(xyz), N=N, Ds=N/(np.pi*raio**2), Dv=N/(4*np.pi*raio**3/3),
                l1=l1, l2=l2, l3=l3, L=(l1-l2)/l1, P=(l2-l3)/l1, S=l3/l1,
                A=1-l3/l1, C=l3/(l1+l2+l3), nz=np.median(nz),
                slope=np.median(slope), R=100*np.median(rug), RMS=100*np.median(rms))


def _legenda_arvore(nome, itc, a):
    return (f'<b>{nome} | ITC {itc} · {int(a.total)} pontos</b><br>'
            f'λ₁, λ₂, λ₃ (m²)  {a.l1:.2f} · {a.l2:.2f} · {a.l3:.2f}<br>'
            f'L {a.L:.2f} · P {a.P:.2f} · S {a.S:.2f}<br>'
            f'A {a.A:.2f} · Cλ {a.C:.3f}<br>'
            f'N {a.N:g} · Ds {a.Ds:.1f} pts/m² · Dv {a.Dv:.1f} pts/m³<br>'
            f'|nz| {a.nz:.2f} · Declividade {a.slope:.1f}°<br>'
            f'R {a.R:.1f} cm · RMS {a.RMS:.1f} cm<extra></extra>')


def _cena_especie(grupo, origem_xy):
    # Enquadrar o grupo inteiro, olhando de lado para a direção de maior dispersão.
    xyz = np.vstack(list(grupo.values()))
    xyz[:, :2] -= origem_xy
    _, eixos = np.linalg.eigh(np.cov(xyz[:, :2].T))
    dx, dy = eixos[:, -1]
    if dx < 0:
        dx, dy = -dx, -dy
    camera = dict(eye=dict(x=1.4*dy, y=-1.4*dx, z=1.1),
                  projection=dict(type='orthographic'))
    margem = np.maximum(.05 * np.ptp(xyz, axis=0), 1)
    minimo, maximo = xyz.min(axis=0)-margem, xyz.max(axis=0)+margem
    tamanho = maximo - minimo
    escala = 2.05 * tamanho / np.linalg.norm(tamanho)
    cena = dict(camera=camera, aspectmode='manual', aspectratio=dict(zip('xyz', escala)))
    for j, titulo in enumerate(['X local (m)', 'Y local (m)', 'Cota Z (m)']):
        cena['xyz'[j] + 'axis'] = dict(title=titulo, range=[minimo[j], maximo[j]],
                                       autorange=False, nticks=5, showbackground=False,
                                       gridcolor='#dde6eb')
    return cena


def figura_3d(dados):
    """Cria uma cena Plotly com seletor de espécie e uma cor por indivíduo."""
    nuvens_jb, especies_jb = dados.nuvens, dados.atributos
    # Usar uma origem comum para manter as distâncias entre árvores.
    origem_xy = np.floor(np.min([xyz[:, :2].min(axis=0)
                                 for grupo in nuvens_jb.values() for xyz in grupo.values()], axis=0))

    fig_jb = go.Figure()
    cenas = {}
    for nome, grupo in nuvens_jb.items():
        cenas[nome] = _cena_especie(grupo, origem_xy)
        for i, itc in enumerate(sorted(grupo)):
            x, y, z = grupo[itc].T
            a = especies_jb[nome].loc[itc]
            fig_jb.add_trace(go.Scatter3d(
                x=(x-origem_xy[0]).astype('float32'), y=(y-origem_xy[1]).astype('float32'),
                z=z.astype('float32'), mode='markers', name=f'ITC {itc}', meta=nome,
                marker=dict(size=1.7, color=PALETA[i % len(PALETA)], opacity=.85),
                visible=nome == 'Mangueiras', hovertemplate=_legenda_arvore(nome, itc, a)))

    # O menu muda os pontos visíveis e o enquadramento na mesma cena.
    botoes = []
    for nome, cena in cenas.items():
        visiveis = [serie.meta == nome for serie in fig_jb.data]
        botoes.append(dict(label=f'{nome} ({sum(visiveis)})', method='update',
                           args=[dict(visible=visiveis), dict(scene=cena)]))

    fig_jb.update_layout(
        scene=cenas['Mangueiras'], template='plotly_white', height=680,
        margin=dict(l=16, r=25, t=76, b=30),
        updatemenus=[dict(buttons=botoes, active=0, x=0, y=1.11, xanchor='left',
                          yanchor='top', bgcolor='white', bordercolor='#b3c6cf')],
        legend=dict(title='Árvores', itemsizing='constant', x=1.01, y=1, font_size=11),
        hoverlabel=dict(bgcolor='white', font_size=13, align='left'))
    return fig_jb


def _comparar_distribuicoes(ax, chave, titulo, especies_jb):
    fator = 100 if chave == 'C' else 1
    rotulos = []
    for i, (nome, grupo) in enumerate(especies_jb.items()):
        valores = grupo[chave].to_numpy() * fator
        cor = CORES[nome]
        rotulos.append(f'{nome} (n={len(valores)})')
        centro = i - .09
        violino = ax.violinplot(valores, positions=[centro], widths=.55,
                                showextrema=False, showmedians=False)
        violino['bodies'][0].set(facecolor=cor, edgecolor=cor, alpha=.38)
        ax.boxplot(valores, positions=[centro], widths=.095, whis=(0, 100),
                   manage_ticks=False, patch_artist=True, showfliers=False,
                   boxprops=dict(facecolor='white', edgecolor=cor, linewidth=1.4),
                   medianprops=dict(color='#162a38', linewidth=2.2),
                   whiskerprops=dict(color=cor), capprops=dict(color=cor))

        # Deslocar os pontos só na horizontal para mostrar os valores individuais.
        offsets = np.linspace(-.07, .07, len(valores))
        ax.scatter(i + .29 + offsets, valores, color=cor, s=23,
                   edgecolors='white', linewidths=.5, zorder=3)

    ax.set_title(titulo, loc='left', weight='bold', fontsize=11)
    ax.set_xticks(range(len(rotulos)), rotulos, fontsize=10)
    for rotulo, nome in zip(ax.get_xticklabels(), especies_jb):
        rotulo.set_color(CORES[nome])
    ax.set_xlim(-.5, len(rotulos)-.5)
    ax.set_ylim(bottom=0)
    ax.set_axisbelow(True)
    ax.grid(axis='y', alpha=.22)
    ax.tick_params(axis='x', length=0, pad=7)
    ax.spines[['top', 'right', 'left']].set_visible(False)


def _blocos_atributos(dados):
    return {
        'Dispersão e variação de superfície por árvore': [
            ('l1', 'λ₁ (m²)'), ('l2', 'λ₂ (m²)'), ('l3', 'λ₃ (m²)'), ('C', 'Variação de superfície (%)')],
        'Forma da nuvem de pontos': [
            ('L', 'Linearidade'), ('P', 'Planaridade'), ('S', 'Esfericidade'), ('A', 'Anisotropia')],
        f'Amostragem e densidade  ·  raio de {dados.raio:g} m': [
            ('total', 'Total de pontos no recorte'), ('Dv', 'Densidade volumétrica (pontos/m³)')],
        f'Declividade e rugosidade  ·  raio de {dados.raio:g} m': [
            ('slope', 'Declividade (°)'),
            ('R', 'Rugosidade pontual (cm)')]
    }


def resumo_atributos(dados):
    """Resume os atributos dos gráficos por espécie, com uma observação por árvore."""
    colunas = dict(item for bloco in _blocos_atributos(dados).values() for item in bloco)
    tabelas = {}
    for especie, grupo in dados.atributos.items():
        valores = grupo.loc[:, list(colunas)].copy()
        valores["C"] *= 100  # Mesma escala percentual do gráfico.
        resumo = valores.agg(["mean", "median", "std"])  # std amostral (n - 1)
        resumo.index = ["Média", "Mediana", "Desvio padrão"]
        tabelas[especie] = resumo.rename(columns=colunas)
    return pd.concat(tabelas, names=["Espécie", "Estatística"])


def plotar_atributos(dados):
    """Exibe os 12 atributos em quatro blocos de violinos com boxplots."""
    for nome_bloco, atributos in _blocos_atributos(dados).items():
        altura = 3.75 * len(atributos)
        fig, axs = plt.subplots(len(atributos), 1, figsize=(14, altura))
        fig.subplots_adjust(top=1-1.05/altura, bottom=.6/altura, left=.065, right=.985, hspace=.38)
        fig.suptitle(nome_bloco, fontsize=16, weight='bold')
        for ax, (chave, titulo) in zip(axs, atributos):
            _comparar_distribuicoes(ax, chave, titulo, dados.atributos)
        plt.show()
