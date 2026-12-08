"""Figuras didáticas determinísticas. Todos os campos são SINTÉTICOS, não observações."""
from pathlib import Path
import numpy as np
import matplotlib
if __name__ == '__main__':
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, FuncFormatter

plt.rcParams.update({'font.size': 11, 'axes.spines.top': False,
                     'axes.spines.right': False, 'figure.facecolor': '#f6f8fc',
                     'axes.facecolor': '#ffffff', 'savefig.facecolor': '#f6f8fc'})
BLUE, RED = '#175b9e', '#ce4b3d'
LAMBDA = 0.0555

def save(fig, name):
    fig.savefig(name, dpi=120, bbox_inches='tight')
    plt.close(fig)

def unwrap():
    x=np.linspace(0, 1, 900); d=.105*x+.005*np.sin(8*x)
    phase=-4*np.pi*d/LAMBDA; wrapped=np.angle(np.exp(1j*phase))
    fig, axes=plt.subplots(2,2,figsize=(14,8),constrained_layout=True)
    fig.suptitle('03  |  Uma franja = um ciclo = λ/2 em LOS • SIMULAÇÃO',size=20,weight='bold')
    strip=np.tile(wrapped,(35,1))
    axes[0,0].imshow(strip,cmap='twilight',vmin=-np.pi,vmax=np.pi,aspect='auto',extent=(0,1,0,1))
    axes[0,0].set(title='Percorra o terreno e acompanhe a repetição das cores',yticks=[],xlabel='Posição ao longo do perfil')
    axes[0,1].plot(x,wrapped,color=BLUE); axes[0,1].set(title='Fase embrulhada: saltos de 2π',ylabel='rad',ylim=(-3.5,3.5))
    axes[1,0].plot(x,phase,color=RED,label='fase contínua prescrita')
    axes[1,0].plot(x,np.unwrap(wrapped),'--',color=BLUE,label='np.unwrap (apenas este perfil sem ruído)')
    axes[1,0].set(title='Desenrolar = recuperar múltiplos inteiros de 2π',xlabel='Posição',ylabel='rad')
    axes[1,0].legend(fontsize=9)
    axes[1,1].axis('off')
    for y, txt in [(.85,'Sentinel-1: λ ≈ 5,55 cm'),(.65,'Um ciclo completo: |Δφ| = 2π'),
                   (.45,'Variação relativa de LOS: λ/2 ≈ 2,78 cm'),
                   (.2,'Mesma cor ≠ mesmo deslocamento absoluto.'),(.05,'A referência e a ordem do conjugado definem o sinal.')]:
        axes[1,1].text(.03,y,txt,transform=axes[1,1].transAxes,size=14 if y>.3 else 11,
                       color=BLUE if y>.3 else '#333',weight='bold' if y>.3 else 'normal')
    save(fig,'desenrolamento.png')

def contributions(save_image=False, show_flat_earth=False):
    """Mostra também a fase sem achatamento se show_flat_earth=True.

    Use show_flat_earth=False para voltar às duas colunas.
    """
    # Modelo geométrico: não se atribui movimento a uma superfície plana estática.
    x=np.linspace(-1000,1000,401)
    X,Y=np.meshgrid(x,x)
    theta=np.deg2rad(35)
    sat1=np.array([-700000*np.tan(theta),0,700000.0])
    sat2=sat1+120*np.array([np.cos(theta),0,np.sin(theta)])
    def distance(sat,height):
        return np.sqrt((X-sat[0])**2+(Y-sat[1])**2+(height-sat[2])**2)
    def phase(h1,h2):
        # I12=S1*conj(S2), phi_k=-4*pi*R_k/lambda.
        return 4*np.pi*(distance(sat2,h2)-distance(sat1,h1))/LAMBDA
    zero=np.zeros_like(X)
    slope=.50*(X+1000)  # Plano estático: 1000 m de desnível em 2 km.
    hill=520*np.exp(-((X+150)**2/370**2+(Y-80)**2/480**2))
    uplift=.12*np.exp(-((X+100)**2/420**2+Y**2/500**2))
    flat=phase(zero,zero)
    # Uma constante de fase não altera espaçamento ou forma das franjas.
    topo=phase(hill,hill)-flat
    deform=phase(zero,uplift)-flat
    slope_topo=phase(slope,slope)-flat
    fields=[zero,slope,hill,uplift]
    # Observação sintética após achatamento (remoção da Terra plana).
    # A superfície estática horizontal tem fase residual exatamente nula.
    observed=[phase(zero,zero)-flat,slope_topo,topo,deform]
    labels=[
        ('A  Terra plana, estática', 'ΔH espacial = 0 m',
         'Fase geométrica: Há franjas sem movimento.',
         ''),
        ('B  Plano inclinado, estático', 'Altura em relação ao plano [m]',
         'Fase topográfica: Terra plana removida',
         ''),
        ('C  Relevo, estático nas duas datas', 'ΔH espacial em relação ao plano [m]',
         'Fase topográfica: Terra plana removida',
         ''),
        ('D  Deformação vertical entre datas', 'ΔH temporal = H₂ − H₁ [m]',
         'Fase de deformação: geometria estática removida',
         ''),
    ]
    ncols=3 if show_flat_earth else 2
    fig=plt.figure(figsize=(7*ncols,20),layout='constrained')
    grid=fig.add_gridspec(4,ncols,width_ratios=[1.05]+[1]*(ncols-1))
    fig.suptitle('Padrão de franjas de interferometria SAR',
                 size=21,weight='bold')
    for row,(height,(title,zlabel,phase_title,note)) in enumerate(zip(fields,labels)):
        ax=fig.add_subplot(grid[row,0],projection='3d')
        cx=fig.add_subplot(grid[row,1])
        vmax=[1,1000,520,.12][row]
        ax.plot_surface(X/1000,Y/1000,height,cmap='terrain' if row in (1,2) else 'viridis',
                        vmin=0,vmax=vmax,rcount=100,ccount=100,linewidth=0,antialiased=True)
        ax.view_init(elev=32,azim=-60)
        ax.set(xlabel='x [km]',ylabel='y [km]',zlabel=zlabel,title=title)
        ax.set_zlim((-.1,.1) if row==0 else (0,vmax*1.05))
        ax.set_box_aspect((1,1,.5))
        if row==3:
            ax.set_zticks([0,.04,.08,.12])
        obs_im=cx.imshow(np.angle(np.exp(1j*observed[row])),
                         extent=(-1,1,-1,1),origin='lower',cmap='twilight',
                         vmin=-np.pi,vmax=np.pi,interpolation='nearest')
        cx.set(title='Fase observada (Terra plana removida)\n'
                     r'$\phi_w = \Delta\phi_{\mathrm{int}} - \phi_{\mathrm{flat}}$',
               xlabel='x [km]',ylabel='y [km]')
        if row==0:
            cx.text(.5,.08,'Sem franjas: fase residual = 0',
                    ha='center',transform=cx.transAxes,
                    bbox=dict(facecolor='white',alpha=.9,edgecolor='none'))
        else:
            # Mede um ciclo na fase contínua, antes do embrulhamento.
            profile_row=int(np.argmin(np.abs(x-([0,0,80,0][row]))))
            profile=observed[row][profile_row]
            start=int(np.argmax(np.abs(profile-profile[-1])))
            branch=np.abs(profile[start:]-profile[-1])
            order=np.argsort(branch)
            levels=np.array([.5,.5+2*np.pi])
            if branch.max()>=levels[-1]:
                endpoints=np.interp(levels,branch[order],(x[start:]/1000)[order])
                y_profile=x[profile_row]/1000
                for color,lw in [('black',5),('#ffe34d',2.7)]:
                    cx.plot(endpoints,[y_profile,y_profile],color=color,lw=lw,zorder=5)
                    for end in endpoints:
                        cx.plot([end,end],[y_profile-.045,y_profile+.045],
                                color=color,lw=lw,zorder=6)
                cx.annotate('1 franja completa\n'+r'$|\Delta\phi|=2\pi$',
                            xy=(float(endpoints.mean()),y_profile),xytext=(.22,.80),
                            textcoords='axes fraction',ha='center',va='center',
                            fontsize=11,color='white',
                            bbox=dict(boxstyle='round,pad=.4',fc='#172432',ec='#ffe34d'),
                            arrowprops=dict(arrowstyle='->',color='#ffe34d',lw=2),zorder=9)
        obs_cb=fig.colorbar(obs_im,ax=cx,shrink=.82,pad=.03,ticks=[-np.pi,0,np.pi])
        obs_cb.ax.set_yticklabels(['−π','0','π'])
        obs_cb.set_label('Fase embrulhada [rad]')
        if show_flat_earth:
            raw_ax=fig.add_subplot(grid[row,2])
            # Reintroduz a fase geométrica do plano de referência antes de embrulhar.
            raw_phase=observed[row]+flat
            raw_im=raw_ax.imshow(np.angle(np.exp(1j*raw_phase)),
                                 extent=(-1,1,-1,1),origin='lower',cmap='twilight',
                                 vmin=-np.pi,vmax=np.pi,interpolation='nearest')
            raw_ax.set(title='Fase observada (Terra plana presente)\n'
                             r'$\phi_w = \Delta\phi_{\mathrm{int}}$',
                       xlabel='x [km]',ylabel='y [km]')
            raw_cb=fig.colorbar(raw_im,ax=raw_ax,shrink=.82,pad=.03,
                                ticks=[-np.pi,0,np.pi])
            raw_cb.ax.set_yticklabels(['−π','0','π'])
            raw_cb.set_label('Fase embrulhada [rad]')
    if save_image:
        save(fig,'contribuicoes.png')
    return fig

def phase_unwrapping(save_image=False):

  

    # 1. Terreno plano e linha de extração do perfil
    nx, ny = 500, 301
    x = np.linspace(0, 1000, nx)       # metros
    y = np.linspace(-300, 300, ny)     # metros
    X, Y = np.meshgrid(x, y)
    i = np.argmin(np.abs(y))          # linha de perfil y = 0

    # 2. Fase interferométrica ideal, independente da altitude do terreno
    #    Simula uma diferença de fase triangular no perfil (4 ciclos de 2π).
    #    Pode representar uma deformação LOS sintética sobre o terreno inicial.
    phi_max = 8 * np.pi
    triangulo = np.maximum(0, 1 - np.abs(X - 500) / 500)
    phi_real = phi_max * triangulo * np.exp(-(Y / 180)**2)

    # 3. Simulação de duas imagens SAR complexas (sem ruído)
    #    Convenção: interferograma = S1 * conjugado(S2).
    rng = np.random.default_rng(8)
    phi_comum = rng.uniform(-np.pi, np.pi, X.shape)
    S1 = np.exp(1j * phi_comum)
    S2 = np.exp(1j * (phi_comum - phi_real))
    I = S1 * np.conj(S2)

    # 4. Fase enrolada no intervalo [0, 2π)
    phi_w = np.mod(np.angle(I), 2 * np.pi)
    # np.angle(I) sozinho retorna a fase principal em [-π, π].
    perfil_w = phi_w[i, :]
    perfil_unw = np.unwrap(perfil_w)
    perfil_unw -= perfil_unw[0]       # fase relativa ao primeiro pixel

    # Apenas para visualizar o campo 2D ideal (não é um algoritmo InSAR robusto).
    # Cada linha começa em x=0, onde a fase verdadeira é zero.
    phi_unw_2d = np.unwrap(phi_w, axis=1)
    phi_unw_2d -= phi_unw_2d[:, :1]

    # 6. Visualização
    fig = plt.figure(figsize=(14, 7.8))
    gs = fig.add_gridspec(2, 1, height_ratios=[1, 1.1],
                        left=0.07, right=0.95, bottom=0.09, top=0.87, hspace=0.50)
    gs_top = gs[0].subgridspec(1, 2, wspace=0.25)
    gs_bottom = gs[1].subgridspec(1, 2, wspace=0.25)
    axs = [fig.add_subplot(gs_top[0, j]) for j in range(2)]
    ax_w = fig.add_subplot(gs_bottom[0, 0])
    ax_u = fig.add_subplot(gs_bottom[0, 1])
    fig.suptitle('Desenrolamento da fase interferométrica (Phase Unwrapping)',
                fontsize=17, fontweight='bold')
    extent = [x[0], x[-1], y[0], y[-1]]

    # Mapas em planta, com a mesma linha de extração.
    mapas = [
        (phi_w, 'twilight_shifted', 0, 2*np.pi, '1. Fase enrolada', 'Fase (rad)'),
        (phi_unw_2d, 'viridis', 0, 8*np.pi, '2. Fase desenrolada', 'Fase (rad)'),
    ]

    def pi_fmt(value, pos=None):
        k = value / np.pi
        if np.isclose(k, 0):
            return '0'
        if np.isclose(k, 1):
            return r'$\pi$'
        return rf'${k:g}\pi$'

    for j, (ax, (dados, cmap, vmin, vmax, titulo, unidade)) in enumerate(zip(axs, mapas)):
        im = ax.imshow(dados, extent=extent, origin='lower', cmap=cmap,
                    vmin=vmin, vmax=vmax, aspect='equal', interpolation='nearest')
        # A linha preta com contorno branco permanece legível em todos os mapas.
        ax.axhline(y[i], color='white', lw=2.8)
        ax.axhline(y[i], color='black', lw=1.3, ls='--')
        ax.text(20, y[i] + 25, 'A', color='black', fontsize=11,
                bbox=dict(facecolor='white', edgecolor='none', pad=1))
        ax.text(980, y[i] + 25, 'B', color='black', fontsize=11, ha='right',
                bbox=dict(facecolor='white', edgecolor='none', pad=1))
        ax.set(title=titulo, xlabel='x (m)', ylabel='y (m)')
        cax = ax.inset_axes([1.04, 0, 0.045, 1])
        cb = fig.colorbar(im, cax=cax)
        cb.set_label(unidade)
        if j == 0:
            cb.set_ticks([90, 100, 110])
        else:
            cb.set_ticks(np.arange(0, vmax + 0.01, 2*np.pi if j == 2 else np.pi))
            cb.formatter = FuncFormatter(pi_fmt)
            cb.update_ticks()

    # Perfis dos pixels da linha A–B, como no esquema de referência.
    ax_w.plot(x, perfil_w, color='black', lw=1.8)
    ax_w.set(title='3. Perfil A–B: fase enrolada (wrapped)',
            ylabel=r'$\phi_w$ (rad)', ylim=(-0.12*np.pi, 2.2*np.pi))
    ax_w.set_yticks([0, np.pi, 2*np.pi])
    ax_w.annotate(r'Salto de $2\pi$', xy=(x[125], np.pi), xytext=(335, 1.4*np.pi),
                arrowprops=dict(arrowstyle='->'), fontsize=11)
    ax_u.plot(x, perfil_unw, color='black', lw=1.8, label='Fase desenrolada')
    ax_u.set(title='4. Perfil A–B: fase desenrolada (unwrapped)',
            ylabel=r'$\phi_{unw}$ (rad)', ylim=(-0.4*np.pi, 8.65*np.pi))
    ax_u.set_yticks(np.arange(0, 8*np.pi + 0.01, 2*np.pi))
    ax_u.annotate(r'$\approx 8\pi$ (4 ciclos)', xy=(500, perfil_unw.max()),
                xytext=(640, 7.6*np.pi), arrowprops=dict(arrowstyle='->'), fontsize=11)

    for ax in (ax_w, ax_u):
        ax.set(xlabel='Distância ao longo de A–B (m)', xlim=(0, 1000))
        ax.yaxis.set_major_formatter(FuncFormatter(pi_fmt))
        ax.xaxis.set_major_locator(MultipleLocator(200))
        ax.grid(alpha=0.25)
        ax.spines[['top', 'right']].set_visible(False)

    # Validação numérica: comparação com a fase ideal relativa ao primeiro pixel.
    perfil_real = phi_real[i, :] - phi_real[i, 0]
    print(f'Erro máximo do perfil desenrolado: {np.max(np.abs(perfil_unw - perfil_real)):.2e} rad')
    print(f'Máxima variação entre pixels: {np.max(np.abs(np.diff(perfil_real))):.3f} rad (menor que π)')
    if save_image:
        save(fig, 'simulacao_phase_unwrapping.png')
    return fig

if __name__=='__main__':
    for func in [unwrap,contributions]:
        func()
