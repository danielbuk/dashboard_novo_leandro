import oracledb
import pandas as pd
from pathlib import Path
from datetime import datetime
import locale
from PIL import Image
import io
import base64
import shutil
import os
import json
from supabase import create_client, Client
from dotenv import load_dotenv
from ftplib import FTP_TLS

# Configuração do Oracle Instant Client
oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_9")

# Importa suas funções auxiliares
from google_sheets_api import get_google_sheets_data, get_vilog_stock_data
from image_indexer import criar_indice_de_imagens

# =========================================================================
# CONFIGURAÇÕES
# =========================================================================
DB_HOST = '10.0.0.10'
DB_PORT = 1521
DB_SERVICE = 'WINT'
DB_USER = 'dicon'
DB_PASSWORD = 'wdicon01'
CAMINHO_RAIZ_IMAGENS = Path(r'X:\\')

DIRETORIO_ATUAL = Path(__file__).parent
CAMINHO_CACHE_IMG_ORIGINAIS = DIRETORIO_ATUAL / 'cache_images'
CAMINHO_CACHE_IMG_HTML = DIRETORIO_ATUAL / 'cache_html_images'

CAMINHO_CACHE_IMG_ORIGINAIS.mkdir(exist_ok=True)
CAMINHO_CACHE_IMG_HTML.mkdir(exist_ok=True)

try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
except locale.Error:
    locale.setlocale(locale.LC_ALL, '')


# =========================================================================
# FUNÇÕES DO SISTEMA
# =========================================================================
def get_db_connection():
    try:
        return oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=f"{DB_HOST}:{DB_PORT}/{DB_SERVICE}")
    except oracledb.DatabaseError as e:
        print(f"Erro ao conectar ao Oracle: {e}");
        return None


def fetch_product_data(conn):
    print("Buscando dados dos produtos no banco (isso pode levar um momento)...")
    try:
        query = """
WITH Vendas90Dias AS (SELECT I.CODPROD, SUM(ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) AS VALOR_VENDA, MAX(NVL(I.PVENDA, 0)) AS ULTIMO_PRECO_VENDA FROM PCPEDC C JOIN PCPEDI I ON C.NUMPED = I.NUMPED WHERE C.DATA >= TRUNC(SYSDATE) - 90 AND C.POSICAO = 'F' AND C.DTCANCEL IS NULL AND NVL(I.BONIFIC, 'N') = 'N' GROUP BY I.CODPROD)
SELECT P.CODPROD, P.DESCRICAO, p.codauxiliar AS EAN, p.CODAUXILIAR2 AS DUM, p.embalagem, p.CODFAB, p2.DESCRICAO AS SECAO, p4.categoria AS CATEGORIA, D.DESCRICAO AS DEPARTAMENTO, COALESCE((E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA) / NULLIF(P.QTUNITCX, 1), (E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA)) AS DISPONIVEL_CX, V.ULTIMO_PRECO_VENDA AS PRECO_VENDA
FROM pcprodut p LEFT JOIN PCSECAO p2 ON p.codsec = p2.CODSEC LEFT JOIN PCCATEGORIA p4 ON p.CODCATEGORIA = p4.codcategoria AND p.codsec = p4.CODSEC LEFT JOIN PCDEPTO D ON p.CODEPTO = D.CODEPTO LEFT JOIN PCEST E ON P.CODPROD = E.CODPROD AND E.CODFILIAL = '1' LEFT JOIN Vendas90Dias V ON P.CODPROD = V.CODPROD
WHERE p.DTEXCLUSAO IS NULL AND (p.OBS2 <> 'FL' OR p.OBS2 IS NULL) AND p.REVENDA = 'S' AND NVL((E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA), 0) > 5
ORDER BY D.DESCRICAO ASC, p4.CATEGORIA ASC, NVL(V.VALOR_VENDA, 0) DESC, p.DESCRICAO ASC
        """
        df = pd.read_sql_query(query, conn)
        df.columns = [x.lower() for x in df.columns]
        print(f"{len(df)} produtos encontrados.")
        return df
    except Exception as e:
        print(f"Erro ao executar a consulta de produtos: {e}");
        return pd.DataFrame()


def get_cached_image_as_base64(codprod, image_index):
    codprod_str = str(codprod)
    cache_html_path = CAMINHO_CACHE_IMG_HTML / f"{codprod_str}.b64"
    if cache_html_path.exists(): return cache_html_path.read_text()
    path_rede_str = image_index.get(codprod_str)
    if not path_rede_str: return None
    path_rede = Path(path_rede_str)
    try:
        target_path = CAMINHO_CACHE_IMG_ORIGINAIS / f"{codprod_str}{path_rede.suffix}"
        shutil.copy2(path_rede, target_path)
        cache_original_path = target_path
    except Exception as e:
        print(f"Erro ao copiar {path_rede} para o cache: {e}");
        return None
    try:
        with Image.open(cache_original_path) as img:
            if img.mode in ('P', 'RGBA', 'LA'):
                background = Image.new('RGB', img.size, (255, 255, 255));
                img_rgba = img.convert('RGBA');
                background.paste(img_rgba, mask=img_rgba.split()[-1]);
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            img.thumbnail((400, 400))
            buffered = io.BytesIO()
            img.save(buffered, format="JPEG", quality=85)
            base64_str = f"data:image/jpeg;base64,{base64.b64encode(buffered.getvalue()).decode()}"
            cache_html_path.write_text(base64_str)
            return base64_str
    except Exception as e:
        print(f"Erro ao processar imagem {cache_original_path}: {e}");
        return None


def generate_html_catalog(df, image_index):
    print("Iniciando geração do conteúdo HTML...")
    info_produtos_sheets = get_google_sheets_data()
    estoque_vilog = get_vilog_stock_data()

    df_normalized = df.fillna({'departamento': 'Sem Departamento', 'categoria': 'Produtos'})
    departamentos_list = sorted(df_normalized['departamento'].unique().tolist())

    menu_html = '''
    <li class="nav-item dropdown">
        <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">Fornecedores</a>
        <ul class="dropdown-menu" id="menu-departamento-dropdown">
            <li><div class="px-2"><input type="text" class="form-control" id="buscaDepartamentoInput" onkeyup="filtrarMenuDepartamentos()" placeholder="Buscar fornecedor..."></div></li>
            <li><hr class="dropdown-divider"></li>
            <div id="lista-departamentos-container">
                <li><a class="dropdown-item active" href="#" onclick="filtrarPorDepartamento(\'TODOS\', this)">TODOS</a></li>
    '''
    for depto in departamentos_list:
        menu_html += f'<li><a class="dropdown-item" href="#" onclick="filtrarPorDepartamento(\'{depto}\', this)">{depto}</a></li>'
    menu_html += '</div></ul></li>'

    conteudo_html = ""

    current_departamento = None
    current_categoria = None

    for _, produto in df_normalized.iterrows():
        if produto.departamento != current_departamento:
            if current_departamento is not None:
                conteudo_html += '</div></div>'
            current_departamento = produto.departamento
            conteudo_html += f'<div class="secao mb-5" data-departamento="{produto.departamento}"><h2 class="text-center display-6 mb-4" style="color: #0F232C;">{current_departamento}</h2>'
            conteudo_html += f'<h3 class="mb-3" style="color: #1D2C75;">{produto.categoria}</h3><div class="row g-4">'
            current_categoria = produto.categoria
        elif produto.categoria != current_categoria:
            conteudo_html += '</div>'
            conteudo_html += f'<h3 class="mb-3 mt-4" style="color: #1D2C75;">{produto.categoria}</h3><div class="row g-4">'
            current_categoria = produto.categoria

        codprod_str = str(produto.codprod)
        estoque_sql_cx = int(produto.disponivel_cx) if pd.notna(produto.disponivel_cx) else 0
        estoque_vilog_cx = estoque_vilog.get(codprod_str, 0)
        estoque_total_cx = estoque_sql_cx + estoque_vilog_cx

        info_sheet = info_produtos_sheets.get(codprod_str, {})
        tipo_tributario = info_sheet.get('tipo_tributario', '')
        paletizacao = info_sheet.get('paletizacao', 'N/D')
        preco_principal_str = info_sheet.get('preco_principal', 'N/D')
        qtd_1, preco_1 = info_sheet.get('qtd_1', ''), info_sheet.get('preco_1', '')
        qtd_2, preco_2 = info_sheet.get('qtd_2', ''), info_sheet.get('preco_2', '')
        qtd_3, preco_3 = info_sheet.get('qtd_3', ''), info_sheet.get('preco_3', '')
        qtd_4, preco_4 = info_sheet.get('qtd_4', ''), info_sheet.get('preco_4', '')
        base64_image = get_cached_image_as_base64(produto.codprod, image_index)

        conteudo_html += f"""
            <div class="col-md-6 col-lg-3 produto-card"
                 data-departamento="{produto.departamento}" data-codigo="{produto.codprod}"
                 data-descricao="{produto.descricao}" data-imagem-b64="{base64_image or ''}"
                 data-preco-principal="{preco_principal_str}" data-qtd1="{qtd_1}"
                 data-preco1="{preco_1}" data-qtd2="{qtd_2}" data-preco2="{preco_2}"
                 data-qtd3="{qtd_3}" data-preco3="{preco_3}" data-qtd4="{qtd_4}"
                 data-preco4="{preco_4}" data-paletizacao="{paletizacao}"

                 data-tipo-tributario="{tipo_tributario}"
                 data-embalagem="{produto.embalagem or ''}"> 
                <div class="card h-100 shadow-sm">
                    <div class="card-body d-flex flex-column">
                        <h5 class="card-title text-center" style="color: #0F232C;">{produto.codprod}</h5>
                        <h6 class="card-subtitle mb-2 text-muted flex-grow-1 text-center">{produto.descricao}</h6>
                        <div class="text-center my-3 card-image-container">
                            {'<img src="' + base64_image + '" class="foto-produto img-fluid" alt="Foto ' + str(produto.codprod) + '">' if base64_image else '<div class="sem-imagem-placeholder"><span>Sem Imagem</span></div>'}
                        </div>
                        <div class="row g-2 mt-auto">
                            <div class="col-6"><div class="p-2 border bg-light rounded text-center"><small class="text-muted d-block">Embalagem</small><strong>{produto.embalagem or 'N/A'}</strong></div></div>
                            <div class="col-6"><div class="p-2 border bg-light rounded text-center"><small class="text-muted d-block">Estoque (CX)</small><strong>{locale.format_string('%d', estoque_total_cx, grouping=True)}</strong></div></div>
                        </div>
                    </div>
                    <div class="card-footer bg-transparent text-center">
                        <div class="d-grid"><button class="btn btn-dicon" onclick="abrirModalPrecos(this)">Ver Preços</button></div>
                    </div>
                </div>
            </div>
        """
    if current_departamento is not None:
        conteudo_html += '</div></div>'

    html_parts = {
        "data_geracao": datetime.now().strftime('%d/%m/%Y às %H:%M'),
        "total_produtos": f"Total de produtos: {len(df)}",
        "menu": menu_html,
        "conteudo": conteudo_html
    }

    print("Geração do conteúdo HTML concluída.")
    return json.dumps(html_parts, ensure_ascii=False)


def limpar_cache_local():
    """Limpa os caches locais de imagens para economizar espaço"""
    print("\n--- Limpando cache local ---")
    try:
        # Limpa cache de imagens originais
        if CAMINHO_CACHE_IMG_ORIGINAIS.exists():
            for arquivo in CAMINHO_CACHE_IMG_ORIGINAIS.glob("*"):
                try:
                    arquivo.unlink()
                    print(f"Removido arquivo de cache: {arquivo.name}")
                except Exception as e:
                    print(f"Erro ao remover {arquivo.name}: {e}")
        
        # Limpa cache de imagens HTML (base64)
        if CAMINHO_CACHE_IMG_HTML.exists():
            for arquivo in CAMINHO_CACHE_IMG_HTML.glob("*.b64"):
                try:
                    arquivo.unlink()
                    print(f"Removido cache base64: {arquivo.name}")
                except Exception as e:
                    print(f"Erro ao remover {arquivo.name}: {e}")
        
        print("Limpeza do cache local concluída.")
        return True
        
    except Exception as e:
        print(f"Erro durante a limpeza do cache local: {e}")
        return False


def limpar_dados_antigos_supabase():
    """Limpa dados antigos do Supabase para liberar espaço"""
    print("\n--- Limpando dados antigos do Supabase ---")
    try:
        load_dotenv()
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_SERVICE_KEY")
        if not url or not key:
            print("ERRO CRÍTICO: SUPABASE_URL ou SUPABASE_SERVICE_KEY não encontradas no arquivo .env.")
            return False
        
        supabase = create_client(url, key)
        
        # Lista todos os arquivos no bucket
        bucket_name = 'arquivos-protegidos'
        try:
            files = supabase.storage.from_(bucket_name).list()
            print(f"Encontrados {len(files)} arquivos no bucket")
            
            # Remove arquivos antigos (mantém apenas os últimos 5)
            if len(files) > 5:
                files_to_delete = files[5:]  # Remove todos exceto os 5 mais recentes
                for file_info in files_to_delete:
                    try:
                        supabase.storage.from_(bucket_name).remove([file_info['name']])
                        print(f"Removido arquivo antigo: {file_info['name']}")
                    except Exception as e:
                        print(f"Erro ao remover {file_info['name']}: {e}")
                
                print(f"Limpeza concluída. {len(files_to_delete)} arquivos antigos removidos.")
            else:
                print("Não há arquivos antigos para remover.")
                
        except Exception as e:
            print(f"Erro ao listar arquivos: {e}")
            
        return True
        
    except Exception as e:
        print(f"Erro durante a limpeza do Supabase: {e}")
        return False


def enviar_catalogo_para_supabase(json_string):
    print("\n--- Iniciando upload para o Supabase Storage ---")
    try:
        load_dotenv()
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_SERVICE_KEY")
        if not url or not key:
            print("ERRO CRÍTICO: SUPABASE_URL ou SUPABASE_SERVICE_KEY não encontradas no arquivo .env.")
            return
        
        # Primeiro limpa dados antigos
        limpar_dados_antigos_supabase()
        
        supabase = create_client(url, key)
        bucket_name = 'arquivos-protegidos'
        file_path_in_bucket = 'catalogo.json'
        print(f"Enviando para o bucket '{bucket_name}'...")
        supabase.storage.from_(bucket_name).upload(
            file=bytes(json_string, 'utf-8'),
            path=file_path_in_bucket,
            file_options={"content-type": "application/json", "upsert": "true"}
        )
        print("Catálogo enviado com sucesso para o Supabase!")
    except Exception as e:
        print(f"Ocorreu um erro durante o upload para o Supabase: {e}")


def _ftp_cwd_safe(ftps: FTP_TLS, target_path: str) -> None:
    """Tenta dar CWD para um caminho (absoluto ou relativo). Cria subpastas se necessário.
    Se o caminho existir, apenas navega. Se não existir, tenta criar de forma incremental.
    """
    try:
        ftps.cwd(target_path)
        return
    except Exception:
        pass

    # Caminho incremental
    parts = [p for p in target_path.strip('/').split('/') if p]
    # Tenta começar da raiz
    try:
        ftps.cwd('/')
    except Exception:
        # Alguns servidores não permitem cwd '/'. Ignorar.
        pass

    for part in parts:
        try:
            ftps.cwd(part)
        except Exception:
            try:
                ftps.mkd(part)
            except Exception:
                # Se não conseguiu criar, pode ser permissão; tenta ao menos navegar caso tenha sido criada por corrida
                pass
            ftps.cwd(part)


def enviar_catalogo_para_ftp(json_string: str, filename: str = "catalogo.json") -> bool:
    """Envia o conteúdo JSON do catálogo para o CPanel via FTPS (porta 21 explícita)."""
    print("\n--- Iniciando upload via FTPS (cPanel) ---")
    try:
        # Configurações FTP corretas - usuário específico do subdomínio
        host = "ftp.diconatacadao.com.br"
        user = "envio-ftp-catalogo@catalogo.diconatacadao.com.br"
        password = "P@$$w000rd"
        port = 21
        remote_dir = "/"  # Raiz do subdomínio catalogo.diconatacadao.com.br
        
        print(f"Conectando em {host}:{port} com usuário {user}...")

        print(f"Conectando em {host}:{port}...")
        ftps = FTP_TLS()
        ftps.connect(host=host, port=port, timeout=30)
        ftps.auth()
        ftps.login(user=user, passwd=password)
        ftps.prot_p()  # Protege o canal de dados (FTPS explícito)

        # Debug: Ver diretório inicial e listar conteúdo
        try:
            initial_dir = ftps.pwd()
            print(f"Diretório inicial: {initial_dir}")
            
            # Lista arquivos/pastas no diretório inicial
            print("Conteúdo do diretório inicial:")
            files = ftps.nlst()
            for f in files:
                print(f"  - {f}")
                
        except Exception as e:
            print(f"Erro ao listar diretório inicial: {e}")
        
        # Tenta navegar para o diretório desejado
        print(f"Tentando navegar para: {remote_dir}")
        try:
            ftps.cwd(remote_dir)
            current_dir = ftps.pwd()
            print(f"Navegação bem-sucedida! Diretório atual: {current_dir}")
        except Exception as e:
            print(f"Erro ao navegar para {remote_dir}: {e}")
            print("Tentando navegar de forma incremental...")
            
            # Volta para a raiz
            try:
                ftps.cwd("/")
                print(f"Voltou para raiz: {ftps.pwd()}")
            except:
                pass
            
            # Navega incrementalmente
            parts = remote_dir.strip('/').split('/')
            for part in parts:
                if part:
                    try:
                        ftps.cwd(part)
                        current_dir = ftps.pwd()
                        print(f"Navegou para: {part} - Diretório atual: {current_dir}")
                    except Exception as e2:
                        print(f"Erro ao navegar para {part}: {e2}")
                        print("Listando conteúdo do diretório atual:")
                        try:
                            files = ftps.nlst()
                            for f in files:
                                print(f"  - {f}")
                        except:
                            pass
                        return False

        data_bytes = json_string.encode("utf-8")
        bio = io.BytesIO(data_bytes)
        print(f"Enviando arquivo: {filename} ({len(data_bytes)} bytes)")
        ftps.storbinary(f"STOR {filename}", bio)
        ftps.quit()
        print("Upload via FTPS concluído com sucesso!")
        return True
    except Exception as e:
        print(f"Erro durante upload via FTPS: {e}")
        return False


def enviar_catalogo_para_ftp_pedidos(json_string, filename="pedidos.json"):
    """Envia o catálogo para o sistema de pedidos via FTPS"""
    print(f"\n--- Enviando {filename} para sistema de PEDIDOS ---")
    
    # Configurações FTP para PEDIDOS
    host = "ftp.diconatacadao.com.br"
    user = "pedido.ftp@pedido.diconatacadao.com.br"
    password = "P@$$w000rd"
    port = 21
    remote_dir = "/"  # Raiz do subdomínio pedido.diconatacadao.com.br
    
    try:
        ftps = FTP_TLS()
        ftps.connect(host, port)
        ftps.login(user, password)
        ftps.prot_p()
        
        print(f"✅ Conectado ao FTP de PEDIDOS: {ftps.pwd()}")
        
        # Navega para o diretório (se necessário)
        if remote_dir != "/":
            ftps.cwd(remote_dir)
        
        # Envia o arquivo
        data_bytes = json_string.encode("utf-8")
        bio = io.BytesIO(data_bytes)
        print(f"📤 Enviando {filename} para sistema de PEDIDOS ({len(data_bytes)} bytes)")
        ftps.storbinary(f"STOR {filename}", bio)
        ftps.quit()
        print(f"✅ {filename} enviado com sucesso para sistema de PEDIDOS!")
        return True
        
    except Exception as e:
        print(f"❌ Erro no envio para sistema de PEDIDOS: {e}")
        return False


def executar_atualizacao_catalogo():
    """
    Função principal que orquestra todo o processo de geração e envio do catálogo.
    Retorna uma tupla (sucesso, mensagem).
    """
    try:
        print("=== Iniciando a Geração do Catálogo de Produtos ===")
        
        # Limpa caches antigos antes de começar
        # limpar_cache_local()  # COMENTADO: Não remover cache de imagens
        
        idx_imagens = criar_indice_de_imagens(CAMINHO_RAIZ_IMAGENS)
        conn = get_db_connection()
        if not conn:
            # Se a conexão falhar, retorna um erro.
            return (False, "Falha ao conectar ao banco de dados Oracle.")

        try:
            df_produtos = fetch_product_data(conn)
            if df_produtos.empty:
                print("Nenhum produto foi retornado do banco de dados.")
                return (True, "Processo concluído, mas nenhum produto foi encontrado para atualizar.")

            json_final = generate_html_catalog(df_produtos, idx_imagens)
            if json_final:
                print("\n🎯 === MATANDO 2 COELHOS COM UMA CAJADADA! ===")
                
                # Envia para SISTEMA 1: Catálogo (só visualização)
                enviado_catalogo = enviar_catalogo_para_ftp(json_final, filename="catalogo.json")
                
                # Envia para SISTEMA 2: Pedidos (com carrinho)
                enviado_pedidos = enviar_catalogo_para_ftp_pedidos(json_final, filename="pedidos.json")
                
                # Verifica resultados
                if enviado_catalogo and enviado_pedidos:
                    return (True, "🎉 SUCESSO! Ambos os sistemas atualizados: Catálogo E Pedidos!")
                elif enviado_catalogo:
                    return (True, "⚠️ Catálogo atualizado, mas falha no sistema de Pedidos.")
                elif enviado_pedidos:
                    return (True, "⚠️ Sistema de Pedidos atualizado, mas falha no Catálogo.")
                else:
                    return (False, "❌ Falha no envio para AMBOS os sistemas.")
            else:
                return (False, "Falha ao gerar o conteúdo HTML/JSON do catálogo.")

        finally:
            conn.close()
            print("\nConexão com o banco de dados fechada.")

    except Exception as e:
        # Captura qualquer erro inesperado no processo
        print(f"ERRO CRÍTICO no processo de atualização: {e}")
        return (False, f"Ocorreu um erro inesperado: {e}")


# Este bloco agora serve apenas para se você quiser executar o script manualmente
if __name__ == "__main__":
    sucesso, mensagem = executar_atualizacao_catalogo()
    print(f"\nResultado da Execução: {'Sucesso' if sucesso else 'Falha'}")
    print(f"Mensagem: {mensagem}")