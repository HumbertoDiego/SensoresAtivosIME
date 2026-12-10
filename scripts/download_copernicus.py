from datetime import datetime, timedelta, timezone
import getpass
from pystac_client import Client
from pathlib import Path
import zipfile
import requests
from tqdm.auto import tqdm
import getpass

# Busca pública no catálogo STAC da Copernicus (não requer credenciais).
def busca_cena_sentinel1_slc_iw(data = datetime(2026, 11, 26, 0, 0, 0, tzinfo=timezone.utc), lon_lat=[-60.0217, -3.1190], ascending=None ):
    """Busca a cena SLC IW mais recente sobre Manaus nos últimos 30 dias."""
    catalogo = Client.open("https://stac.dataspace.copernicus.eu/v1/", timeout=60)
    inicio = data - timedelta(days=30)
    # Centro de Manaus, em longitude/latitude (WGS84).
    manaus = {"type": "Point", "coordinates": lon_lat}

    busca = catalogo.search(
        collections=["sentinel-1-slc"],
        intersects=manaus,
        datetime=f"{inicio:%Y-%m-%dT%H:%M:%SZ}/{data:%Y-%m-%dT%H:%M:%SZ}",
        sortby="-datetime",
        max_items=100,
    )
    # IW é o modo de aquisição utilizado neste exemplo.
    cenas_slc = [item for item in busca.items()
                if item.properties.get("sar:instrument_mode") == "IW"]

    if ascending is not None:
        if ascending:
            return [item for item in cenas_slc if item.properties.get("sat:orbit_state") == "ascending"]
        else:
            return [item for item in cenas_slc if item.properties.get("sat:orbit_state") == "descending"]
    return cenas_slc

def user_senha_input():
    usuario = input('E-mail CDSE: ').strip()
    senha = getpass.getpass('Senha CDSE: ')
    return usuario, senha


def get_coperinicus_credentials(file_path='copernicus_cred.txt'):
    """Lê as credenciais do Copernicus Data Space Ecosystem (CDSE) de um arquivo."""
    ## Run write one time with Copernicus Data Space Ecosystem (CDSE) credentials
    # with open('copernicus_cred.txt', 'w', encoding='utf-8') as file:
    #   file.write("email:senha")

    ## Open file in read-only mode
    if not Path(file_path).exists():
        return user_senha_input()
    else:
        with open(file_path, 'r', encoding='utf-8') as file:
            txt = file.read()
            usuario, senha = txt.split(":")
    return usuario, senha


def download_cena_sentinel1(cena_slc):
    """Baixa a cena SLC do Sentinel-1 do Copernicus Data Space Ecosystem (CDSE)."""
    # O STAC identifica a cena; o OData fornece o UUID e o download autenticado.
    nome_produto = cena_slc.id.removesuffix(".SAFE") + ".SAFE"
    resposta = requests.get(
        "https://catalogue.dataspace.copernicus.eu/odata/v1/Products",
        params={"$filter": "Name eq '" + nome_produto.replace("'", "''") + "'"},
        timeout=60,
    )
    resposta.raise_for_status()
    produtos = resposta.json()["value"]
    if len(produtos) != 1:
        raise RuntimeError("Não foi possível identificar unicamente o produto no OData.")
    produto = produtos[0]
    if not produto.get("Online", True):
        raise RuntimeError("A cena está offline; selecione outra cena recente.")

    pasta = Path("downloads/sentinel1_slc")
    pasta.mkdir(parents=True, exist_ok=True)
    arquivo_slc = pasta / (nome_produto + ".zip")
    parcial = arquivo_slc.with_suffix(".zip.part")
    print(f"Produto: {nome_produto}")
    print(f"Tamanho informado: {produto.get('ContentLength', 0) / 1024**3:.2f} GiB")

    if arquivo_slc.exists() and zipfile.is_zipfile(arquivo_slc):
        print(f"Produto já disponível: {arquivo_slc.resolve().relative_to(Path('.').resolve())}")
    else:
        usuario, senha = get_coperinicus_credentials()
        autenticacao = requests.post(
            "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token",
            data={"client_id": "cdse-public", "grant_type": "password",
                "username": usuario.strip(), "password": senha},
            timeout=60,
        )
        if not autenticacao.ok:
            raise RuntimeError(f"Falha na autenticação Copernicus (HTTP {autenticacao.status_code}).")
        token = autenticacao.json()["access_token"]
        url = f"https://download.dataspace.copernicus.eu/odata/v1/Products({produto['Id']})/$value"
        with requests.get(url, headers={"Authorization": f"Bearer {token}"},
                        stream=True, timeout=(30, 180)) as resposta_download:
            if not resposta_download.ok:
                raise RuntimeError(f"Falha no download (HTTP {resposta_download.status_code}).")
            total = int(resposta_download.headers.get("Content-Length", 0))
            with parcial.open("wb") as destino, tqdm(
                total=total or None, 
                unit="B", 
                unit_scale=True,
                unit_divisor=1024,
                desc="Downloading..."
            ) as progresso:
                for bloco in resposta_download.iter_content(chunk_size=8 * 1024 * 1024):
                    if bloco:
                        destino.write(bloco)
                        progresso.update(len(bloco))
            if total and parcial.stat().st_size != total:
                raise IOError("Download incompleto; execute novamente esta célula.")
        if not zipfile.is_zipfile(parcial):
            raise IOError("O arquivo recebido não é um ZIP válido.")
        parcial.replace(arquivo_slc)

        print(f"Download concluído: {arquivo_slc.resolve()}")
    return arquivo_slc.as_posix()

def main():
    print("")

if __name__=='__main__':
    main()