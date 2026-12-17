# Sensores Ativos — IME

Aulas de Sensores Ativos (radar e LiDAR) para o 5º ano do Curso de Engenharia Cartográfica do Instituto Militar de Engenharia.

**Maj Diego · 1º semestre de 2027**

![Plano do semestre](media/imgs/Sensores%20Ativos.png)

## Sumário

- [Aula 01 — Sensores ativos e tecnologia radar](01_introdu%C3%A7%C3%A3o.ipynb) · Sensoriamento ativo, geometria de aquisição, radares de abertura real e sintética (RAR e SAR) e princípios do LiDAR.
- [Aula 02 — Processamento SAR I](02_processamento_sar_I.ipynb) · Formação da imagem, produtos SLC e GRD, distorções, retroespalhamento, speckle e processamento de dados Sentinel-1.
- [Aula 03 — Processamento SAR II](03_processamento_sar_II.ipynb) · Interferometria SAR, coerência, franjas, desdobramento de fase e geração de modelos digitais de elevação (MDE).
- [Aula 04 — Projeto Radiografia da Amazônia](04_RAM.ipynb) · Planejamento dos voos, apoio de campo, processamento das bandas X e P e aplicações dos produtos cartográficos.
- [Aula 05 — Introdução ao LiDAR e às nuvens de pontos 3D](05_introdu%C3%A7%C3%A3o_lidar.ipynb) · Aquisição e retornos, georreferenciamento, formatos de arquivo, SLAM e controle de qualidade.
- [Aula 06 — Processamento LiDAR I](06_processamento_lidar_I.ipynb) · Vizinhanças, remoção de pontos espúrios com SOR, voxelização, redução de amostras e transformações rígidas.
- [Aula 07 — Processamento LiDAR II](07_processamento_lidar_II.ipynb) · Mudança de referencial, registro por pontos homólogos, composição de transformações e classificação do terreno com CSF.
- [Aula 08 — Registro com ICP e validação](08_icp.ipynb) · Algoritmo Iterative Closest Point, funções objetivo, estratégias robustas e validação do registro.
- [Aula 09 — Classificação LiDAR](09_classificacao_lidar.ipynb) · Atributos geométricos, classes, treinamento de modelos, inferência e avaliação dos resultados.

## Ferramentas:

- Google Colab, Python e Jupyter.
- VS Code e extensão Jupyter.
- ESA SNAP: processamento de produtos SAR.
- GDAL: dados raster, vetoriais e sistemas de referência.
- CloudCompare: inspeção e processamento de nuvens.
- laspy: leitura e escrita LAS/LAZ; Open3D: geometria e registro; scikit-learn: classificação e métricas; PyTorch: modelos de aprendizado profundo.

## DICAS PARA GERENCIAR MÚLTIPLAS VERSÕES PYTHON:

- Instale o [Python Install Manager](https://www.python.org/downloads/)
```powershell
> py install 3.9 3.10 3.11 3.12 3.14 # Instala as versões python de 3.9 a 3.14
> python --version # Python 3.14.5
> $Env:PYTHON_MANAGER_DEFAULT = "3.12" # Altera a versão para esta seção de terminal apenas
> python --version # Python 3.12.10 --> Daqui pode-se criar o ambiente
```
- Após criar o ambiente, verifique se está usando uma cópia do Python 3.12 da pasta `.venv`:
```powershell
> python -c "import sys; print(sys.executable)" # C:\Users\...\Python\pythoncore-3.12-64\python.exe
> python -m venv .venv
> .\.venv\Scripts\Activate.ps1 
(.venv) > python -c "import sys; print(sys.executable)" # ...\SensoresAtivosIME\.venv\Scripts\python.exe
```

CRIAR O AMBIENTE:

```powershell
> py -3.14  -m venv .venv
> .\.venv\Scripts\Activate.ps1 
(.venv) > python -m pip install --upgrade pip
(.venv) > python -m pip install -r requirements.txt
```

SELECIONAR O KERNEL NO VS CODE:

- `Select Kernel` > `Python Environments...` > `.venv\Scripts\python.exe`

## Referências

- ISO/TS 19130-2:2014, *Geographic information — Imagery sensor models for geopositioning — Part 2: SAR, InSAR, lidar and sonar*.
- NASA/SERVIR (2019), *The SAR Handbook*, cap. 2.
- NASA ARSET (2020), *SAR, parte 1*.
- NASA/JPL, *SAR Polarimetry*.
- scikit-learn, *Metrics and scoring*.
- Open3D, *Point cloud outlier removal*.
- Zhang et al. (2016), *An Easy-to-Use Airborne LiDAR Data Filtering Method Based on Cloth Simulation*, Remote Sensing, 8(6), 501 (DOI: 10.3390/rs8060501).
- Open3D, *ICP registration*.
- Weinmann et al. (2017), *Geometric features and their relevance for 3D point cloud classification* (DOI: 10.5194/isprs-annals-IV-1-W1-157-2017).
- Umeyama (1991), *Least-Squares Estimation of Transformation Parameters Between Two Point Patterns*, IEEE TPAMI, 13(4), 376–380 (DOI: 10.1109/34.88573).
- ESA, *Introduction to a SAR System*.

<!--
git pull sa main
git add * ; git commit -m "aula update"; git push sa main
jupyter nbconvert --to slides "05_introdução_lidar.ipynb" --TagRemovePreprocessor.remove_input_tags="hide_input" --SlidesExporter.reveal_scroll=True --post serve

reset
git init
git remote add sa https://github.com/HumbertoDiego/SensoresAtivosIME; git branch --set-upstream-to=sa/main 
git add * ; git commit -m "aula update"; git push sa main --force
-->

