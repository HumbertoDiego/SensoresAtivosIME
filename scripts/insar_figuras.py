"""Figuras didáticas determinísticas. Todos os campos são SINTÉTICOS, não observações."""
from pathlib import Path
import numpy as np
import matplotlib
if __name__ == '__main__':
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle

OUT = Path(__file__).resolve().parents[1] / 'media/imgs/insar'
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False,
                     'axes.spines.right': False, 'figure.facecolor': '#f6f8fc',
                     'axes.facecolor': '#ffffff', 'savefig.facecolor': '#f6f8fc'})
BLUE, RED = '#175b9e', '#ce4b3d'
LAMBDA = 0.0555


def save(fig, name):
    fig.savefig(OUT / name, dpi=120, bbox_inches='tight')
    plt.close(fig)


def geometry():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14, 6), constrained_layout=True)
    fig.suptitle('01  |  Duas passagens, o mesmo espalhador', fontsize=20, fontweight='bold')
    ax.set(xlim=(0, 10), ylim=(0, 8)); ax.axis('off')
    x = np.linspace(0, 10, 200)
    ground = 1.0 + .16*np.sin(x*1.5)
    ax.fill_between(x, 0, ground, color='#d6c9a9')
    s1, s2, p1, p2 = (1.8, 6.8), (3.0, 6.9), (7.2, 1.0), (7.0, 1.5)
    for sat, point, color, label in [(s1, p1, BLUE, 't₁: antes'), (s2, p2, RED, 't₂: depois')]:
        ax.scatter(*sat, s=260, marker='s', color=color)
        ax.scatter(*point, s=80, color=color, zorder=4)
        ax.plot([sat[0], point[0]], [sat[1], point[1]], color=color, lw=2)
        ax.text(sat[0]-.6, sat[1]+.5, label, color=color, weight='bold')
    ax.annotate('', xy=s2, xytext=s1, arrowprops=dict(arrowstyle='<->', color='#555'))
    ax.text(2.25, 6.2, 'B: baseline orbital', fontsize=10)
    ax.text(3.9, 3.5, 'R₁', color=BLUE, size=16)
    ax.text(5.0, 4.5, 'R₂', color=RED, size=16)
    ax.annotate('', xy=p2, xytext=p1, arrowprops=dict(arrowstyle='->', lw=3, color='#333'))
    ax.text(7.35, 1.65, 'movimento do alvo', fontsize=10)
    ax.text(.3, .15, 'Geometria esquemática • sem escala', fontsize=10)
    bx.axis('off')
    items = [
        ('1  Preservar fase', 'S₁ = A₁ exp(jφ₁)     S₂ = A₂ exp(jφ₂)'),
        ('2  Corregistrar', 'Cada pixel deve representar a mesma região do terreno.'),
        ('3  Comparar', 'Interferograma: produto complexo com um conjugado.'),
        ('4  Separar contribuições', 'Órbita + relevo + movimento + atmosfera + ruído.'),
    ]
    for i, (title, txt) in enumerate(items):
        y = .88-i*.22
        bx.text(.03, y, title, size=14, weight='bold', color=BLUE, transform=bx.transAxes)
        bx.text(.03, y-.09, txt, size=11, transform=bx.transAxes, wrap=True)
    save(fig, '01_geometria.png')


def fringes():
    x = np.linspace(-25, 25, 500); y = np.linspace(-25, 25, 500)
    X, Y = np.meshgrid(x, y)
    d = .12*np.exp(-((X+4)**2/90+Y**2/150))-.06*np.exp(-((X-7)**2/55+Y**2/120))
    phase = -4*np.pi*d/LAMBDA
    wrapped = np.angle(np.exp(1j*phase))
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.5), constrained_layout=True)
    fig.suptitle('02  |  De deslocamento contínuo a franjas • SIMULAÇÃO', fontsize=20, weight='bold')
    datasets = [(d*100, 'Deslocamento LOS prescrito', 'RdBu_r', -12, 12, 'cm • positivo = aproximação'),
                (phase, 'Fase contínua (conhecida no modelo)', 'RdBu', -28, 28, 'rad'),
                (wrapped, 'Fase embrulhada: só um ciclo é visível', 'twilight', -np.pi, np.pi, 'rad')]
    for ax, (a, title, cmap, lo, hi, unit) in zip(axes, datasets):
        im=ax.imshow(a, extent=(-25,25,-25,25), origin='lower', cmap=cmap, vmin=lo, vmax=hi)
        ax.set(title=title, xlabel='Distância sintética [km]', ylabel='Distância sintética [km]')
        fig.colorbar(im, ax=ax, orientation='horizontal', label=unit, shrink=.9)
    save(fig, '02_franjas.png')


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
    save(fig,'03_desenrolamento.png')


def coherence():
    rng=np.random.default_rng(8); n=350
    X,Y=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n))
    truth=14*np.exp(-5*(X*X+Y*Y))
    gamma=np.where(X<-.25,.93,np.where(X<.35,.65,.12))
    signal=(rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)))/np.sqrt(2)
    noise=(rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)))/np.sqrt(2)
    other=gamma*signal*np.exp(1j*truth)+np.sqrt(1-gamma**2)*noise
    phase=np.angle(other*np.conj(signal))
    fig,axes=plt.subplots(1,3,figsize=(15,5.5),constrained_layout=True)
    fig.suptitle('04  |  Ler fase junto com coerência • SIMULAÇÃO',size=20,weight='bold')
    for ax,a,title,cmap,vmin,vmax in zip(axes,[phase,gamma,np.ma.masked_where(gamma<.3,phase)],
        ['Fase: franjas ou ruído?','Coerência prescrita no modelo','Fase após máscara ilustrativa γ ≥ 0,3'],
        ['twilight','gray','twilight'],[-np.pi,0,-np.pi],[np.pi,1,np.pi]):
        im=ax.imshow(a,cmap=cmap,vmin=vmin,vmax=vmax,origin='lower')
        ax.set(title=title,xticks=[],yticks=[])
        fig.colorbar(im,ax=ax,orientation='horizontal',label='rad' if cmap=='twilight' else '0 a 1')
    save(fig,'04_coerencia.png')


def contributions(save_image=True):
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
    hill=520*np.exp(-((X+150)**2/370**2+(Y-80)**2/480**2))
    uplift=.12*np.exp(-((X+100)**2/420**2+Y**2/500**2))
    flat=phase(zero,zero)
    # Uma constante de fase não altera espaçamento ou forma das franjas.
    flat_relative=flat-flat[0,0]
    topo=phase(hill,hill)-flat
    deform=phase(zero,uplift)-flat
    fields=[zero,hill,uplift]
    phases=[flat_relative,topo,deform]
    labels=[
        ('A  Terra plana, estática', 'ΔH espacial = 0 m',
         'Fase geométrica: Terra plana NÃO removida',
         'Há franjas sem movimento: a baseline muda a distância de visada.'),
        ('B  Relevo, estático nas duas datas', 'ΔH espacial em relação ao plano [m]',
         'Fase topográfica: Terra plana removida',
         'O mesmo relevo é visto de posições diferentes; não houve deformação.'),
        ('C  Deformação vertical entre datas', 'ΔH temporal = H₂ − H₁ [m]',
         'Fase de deformação: geometria estática removida',
         'Elevação máxima de 0,12 m; a fase responde à projeção em LOS.'),
    ]
    fig=plt.figure(figsize=(14,16),layout='constrained')
    grid=fig.add_gridspec(3,2,width_ratios=[1.05,1])
    fig.suptitle('05  |  ΔH simulado → padrão de franjas\nTerra plana, relevo e deformação',
                 size=21,weight='bold')
    for row,(height,phi,(title,zlabel,phase_title,note)) in enumerate(zip(fields,phases,labels)):
        ax=fig.add_subplot(grid[row,0],projection='3d')
        bx=fig.add_subplot(grid[row,1])
        vmax=[1,520,.12][row]
        ax.plot_surface(X/1000,Y/1000,height,cmap='terrain' if row==1 else 'viridis',
                        vmin=0,vmax=vmax,rcount=100,ccount=100,linewidth=0,antialiased=True)
        ax.view_init(elev=32,azim=-60)
        ax.set(xlabel='x [km]',ylabel='y [km]',zlabel=zlabel,title=title)
        ax.set_zlim((-.1,.1) if row==0 else (0,vmax*1.05))
        ax.set_box_aspect((1,1,.5))
        if row==2:
            ax.set_zticks([0,.04,.08,.12])
        im=bx.imshow(np.angle(np.exp(1j*phi)),extent=(-1,1,-1,1),origin='lower',
                     cmap='twilight',vmin=-np.pi,vmax=np.pi,interpolation='nearest')
        bx.set(title=phase_title,xlabel='x [km]',ylabel='y [km]')
        # Segmento entre fases contínuas que diferem exatamente em 2π.
        # No relevo/deformação, usa apenas o ramo à direita do máximo.
        profile_row=int(np.argmin(np.abs(x-([350,80,0][row]))))
        profile=phi[profile_row]
        start=0 if row==0 else int(np.argmax(np.abs(profile-profile[-1])))
        branch=np.abs(profile[start:]-profile[-1])
        order=np.argsort(branch)
        levels=np.array([.5,.5+2*np.pi])
        if branch.max()<levels[-1]:
            raise ValueError('O perfil escolhido não contém uma franja completa.')
        endpoints=np.interp(levels,branch[order],(x[start:]/1000)[order])
        y_profile=x[profile_row]/1000
        bx.plot(endpoints,[y_profile,y_profile],color='black',lw=5,zorder=5)
        bx.plot(endpoints,[y_profile,y_profile],color='#ffe34d',lw=2.7,zorder=6)
        for end in endpoints:
            bx.plot([end,end],[y_profile-.045,y_profile+.045],color='black',lw=4,zorder=7)
            bx.plot([end,end],[y_profile-.045,y_profile+.045],color='#ffe34d',lw=2,zorder=8)
        bx.annotate('1 franja completa\n|Δφ| = 2π',
                    xy=(float(endpoints.mean()),y_profile),xytext=(.18,.78),
                    ha='center',va='center',fontsize=11,color='white',
                    bbox=dict(boxstyle='round,pad=.4',fc='#172432',ec='#ffe34d'),
                    arrowprops=dict(arrowstyle='->',color='#ffe34d',lw=2),zorder=9)
        bx.text(.5,-.18,note,ha='center',va='top',transform=bx.transAxes,size=10,wrap=True)
        cb=fig.colorbar(im,ax=bx,orientation='vertical',shrink=.82,pad=.03,
                        ticks=[-np.pi,0,np.pi])
        cb.ax.set_yticklabels(['−π','0','π']);cb.set_label('Fase embrulhada [rad]')
    fig.supxlabel('SIMULAÇÃO GEOMÉTRICA • λ = 5,55 cm • incidência ≈ 35° • baseline perpendicular = 120 m\n'
                  'Escalas verticais distintas e exageradas. Sem atmosfera nem ruído. Cada linha isola uma contribuição.',
                  size=11)
    if save_image:
        save(fig,'05_contribuicoes.png')
    return fig


def pipeline():
    fig, ax=plt.subplots(figsize=(15,8)); ax.set(xlim=(0,15),ylim=(0,8)); ax.axis('off')
    fig.suptitle('06  |  DInSAR com Sentinel-1 TOPS: do par SLC ao mapa',size=20,weight='bold')
    labels=[('SLC antes + depois','Mesma geometria / VV'),('Split + órbitas','Mesma subfaixa e bursts'),
            ('Back-Geocoding + ESD','Alinhamento fino TOPS'),('Interferograma + coerência','Conjugado; remove Terra plana'),
            ('Deburst + TopoPhaseRemoval','Remove a contribuição do MDE'),('Multilook complexo + Goldstein','Melhora a leitura; reduz detalhe'),
            ('SNAPHU externo','Recupera ciclos; exige controle'),('Fase → LOS → geocodificação','Referência + máscara + interpretação')]
    coords=[(2,6.7),(5.5,6.7),(9,6.7),(12.5,6.7),(12.5,3.9),(9,3.9),(5.5,3.9),(2,3.9)]
    for i,((title,desc),(x,y)) in enumerate(zip(labels,coords)):
        box=FancyBboxPatch((x-1.55,y-.65),3.1,1.3,boxstyle='round,pad=0.12',
                           facecolor='white',edgecolor=BLUE,linewidth=1.8)
        ax.add_patch(box)
        ax.text(x,y+.17,title,ha='center',va='center',size=10,weight='bold',wrap=True)
        ax.text(x,y-.29,desc,ha='center',va='center',size=8.5)
        if i:
            xp,yp=coords[i-1]; dx=x-xp; dy=y-yp
            start=(xp+np.sign(dx)*1.7,yp) if dx else (xp,yp-.85)
            end=(x-np.sign(dx)*1.7,y) if dx else (x,y+.85)
            ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=15,color=BLUE,lw=2))
    ax.text(7.5,1.5,'Grafo 01: termina no interferograma filtrado, ainda embrulhado.',ha='center',size=14,color=BLUE)
    ax.text(7.5,.85,'Desenrolamento é externo ao GPT: exportar → SNAPHU → importar → converter → projetar.',ha='center',size=12)
    save(fig,'06_fluxo.png')


def main():
    for func in [geometry,fringes,unwrap,coherence,contributions,pipeline]:
        func()
    print(f'Seis figuras científicas salvas em {OUT}')


if __name__=='__main__':
    main()
