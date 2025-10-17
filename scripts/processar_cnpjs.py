"""
Script para processar planilhas de CNPJs e buscar dados na base da Receita Federal
"""

import asyncio
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

import asyncpg
import pandas as pd
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()


class ReceitaServiceSimplificado:
    """Serviço simplificado para consultas na base da Receita Federal"""

    def __init__(self):
        self.db_config = {
            'host': os.getenv('RECEITA_DB_HOST'),
            'port': int(os.getenv('RECEITA_DB_PORT', 5432)),
            'database': os.getenv('RECEITA_DB_NAME'),
            'user': os.getenv('RECEITA_DB_USER'),
            'password': os.getenv('RECEITA_DB_PASSWORD'),
        }

    async def _create_connection(self) -> Optional[asyncpg.Connection]:
        """Cria conexão com o banco da Receita Federal"""
        try:
            conn = await asyncpg.connect(**self.db_config)
            return conn
        except Exception as e:
            print(f'Erro ao conectar com banco da Receita: {e}')
            return None

    def _limpar_cnpj(self, cnpj: str) -> str:
        """Remove caracteres não numéricos do CNPJ"""
        if pd.isna(cnpj):
            return ''
        return ''.join(filter(str.isdigit, str(cnpj)))

    def _extrair_cnpj_basico(self, cnpj: str) -> Optional[str]:
        """Extrai CNPJ básico (primeiros 8 dígitos)"""
        cnpj_clean = self._limpar_cnpj(cnpj)

        if not cnpj_clean:
            return None

        if len(cnpj_clean) == 14:
            return cnpj_clean[:8]
        elif len(cnpj_clean) == 8:
            return cnpj_clean
        else:
            return None

    async def _processar_cnaes_secundarios(
        self, conn: asyncpg.Connection, cnae_secundaria_str: str
    ) -> tuple[str, str]:
        """
        Processa string de CNAEs secundários e retorna códigos e descrições

        Returns:
            tuple (codigos_str, descricoes_str): Strings separadas por ponto e vírgula
        """
        if not cnae_secundaria_str:
            return ('', '')

        # CNAEs secundários são separados por vírgula
        cnaes_secundarios = [
            cnae.strip() for cnae in cnae_secundaria_str.split(',') if cnae.strip()
        ]

        if not cnaes_secundarios:
            return ('', '')

        # Converter para inteiros
        try:
            cnaes_int = [int(cnae) for cnae in cnaes_secundarios if cnae.isdigit()]
        except ValueError:
            return ('', '')

        if not cnaes_int:
            return ('', '')

        # Buscar descrições dos CNAEs
        query = """
        SELECT codigo, descricao
        FROM cnae
        WHERE codigo = ANY($1::integer[])
        ORDER BY codigo
        """

        try:
            results = await conn.fetch(query, cnaes_int)

            codigos = [str(row['codigo']) for row in results]
            descricoes = [row['descricao'] for row in results]

            return ('; '.join(codigos), '; '.join(descricoes))
        except Exception:
            return ('', '')

    async def consultar_cnpj(self, cnpj: str) -> dict:
        """
        Consulta dados do CNPJ na base da Receita Federal

        Retorna:
            dict com keys: cnpj, razao_social, cnae_codigo, cnae_descricao,
                          cnaes_secundarios_codigos, cnaes_secundarios_descricoes, status
        """
        cnpj_basico = self._extrair_cnpj_basico(cnpj)

        if not cnpj_basico:
            return {
                'cnpj': cnpj,
                'razao_social': None,
                'cnae_codigo': None,
                'cnae_descricao': None,
                'cnaes_secundarios_codigos': None,
                'cnaes_secundarios_descricoes': None,
                'status': 'CNPJ Inválido'
            }

        conn = await self._create_connection()
        if not conn:
            return {
                'cnpj': cnpj,
                'razao_social': None,
                'cnae_codigo': None,
                'cnae_descricao': None,
                'cnaes_secundarios_codigos': None,
                'cnaes_secundarios_descricoes': None,
                'status': 'Erro de Conexão'
            }

        try:
            # Query para buscar dados principais e CNAEs secundários
            query = """
            SELECT
                e.cnpj_basico,
                e.razao_social,
                est.cnae_fiscal_principal,
                cnae.descricao as cnae_descricao,
                est.cnae_fiscal_secundaria
            FROM empresa e
            JOIN estabelecimento est ON e.cnpj_basico = est.cnpj_basico
            LEFT JOIN cnae ON est.cnae_fiscal_principal = cnae.codigo
            WHERE e.cnpj_basico = $1
            AND est.cnpj_ordem = '0001'
            LIMIT 1
            """

            result = await conn.fetchrow(query, cnpj_basico)

            if result:
                # Processar CNAEs secundários
                cnaes_sec_codigos = ''
                cnaes_sec_descricoes = ''

                if result['cnae_fiscal_secundaria']:
                    cnaes_sec_codigos, cnaes_sec_descricoes = await self._processar_cnaes_secundarios(
                        conn, result['cnae_fiscal_secundaria']
                    )

                return {
                    'cnpj': cnpj,
                    'razao_social': result['razao_social'],
                    'cnae_codigo': str(result['cnae_fiscal_principal']) if result['cnae_fiscal_principal'] else None,
                    'cnae_descricao': result['cnae_descricao'],
                    'cnaes_secundarios_codigos': cnaes_sec_codigos if cnaes_sec_codigos else None,
                    'cnaes_secundarios_descricoes': cnaes_sec_descricoes if cnaes_sec_descricoes else None,
                    'status': 'Encontrado'
                }
            else:
                return {
                    'cnpj': cnpj,
                    'razao_social': None,
                    'cnae_codigo': None,
                    'cnae_descricao': None,
                    'cnaes_secundarios_codigos': None,
                    'cnaes_secundarios_descricoes': None,
                    'status': 'Não Encontrado'
                }

        except Exception as e:
            print(f'Erro ao consultar CNPJ {cnpj}: {e}')
            return {
                'cnpj': cnpj,
                'razao_social': None,
                'cnae_codigo': None,
                'cnae_descricao': None,
                'cnaes_secundarios_codigos': None,
                'cnaes_secundarios_descricoes': None,
                'status': f'Erro: {str(e)}'
            }
        finally:
            await conn.close()


async def processar_planilha(arquivo_entrada: str, arquivo_saida: str, coluna_cnpj: str = None):
    """
    Processa uma planilha de CNPJs e gera planilha com dados da Receita Federal

    Args:
        arquivo_entrada: Caminho da planilha de entrada
        arquivo_saida: Caminho da planilha de saída
        coluna_cnpj: Nome da coluna que contém os CNPJs (auto-detecta se None)
    """
    print(f'\n{"="*80}')
    print(f'Processando: {os.path.basename(arquivo_entrada)}')
    print(f'{"="*80}\n')

    # Ler planilha de entrada
    try:
        df = pd.read_excel(arquivo_entrada)
        print(f'[OK] Planilha lida com sucesso')
        print(f'  Colunas encontradas: {df.columns.tolist()}')
        print(f'  Total de linhas: {len(df)}')
    except Exception as e:
        print(f'[ERRO] Erro ao ler planilha: {e}')
        return

    # Detectar coluna de CNPJ
    if coluna_cnpj is None:
        # Procurar por colunas com nome parecido com 'CNPJ'
        colunas_possiveis = [col for col in df.columns if 'cnpj' in col.lower()]
        if colunas_possiveis:
            coluna_cnpj = colunas_possiveis[0]
            print(f'[OK] Coluna CNPJ detectada automaticamente: "{coluna_cnpj}"')
        else:
            print(f'[ERRO] Nao foi possivel detectar coluna de CNPJ')
            print(f'  Colunas disponiveis: {df.columns.tolist()}')
            return

    if coluna_cnpj not in df.columns:
        print(f'[ERRO] Coluna "{coluna_cnpj}" nao encontrada na planilha')
        return

    # Criar colunas de resultado
    df['Razão Social'] = None
    df['Código CNAE Principal'] = None
    df['Descrição CNAE Principal'] = None
    df['Códigos CNAEs Secundários'] = None
    df['Descrições CNAEs Secundários'] = None
    df['Status Processamento'] = None

    # Inicializar serviço
    service = ReceitaServiceSimplificado()

    # Processar cada CNPJ
    total = len(df)
    encontrados = 0
    nao_encontrados = 0
    erros = 0

    print(f'\nIniciando processamento de {total} CNPJs...\n')

    for idx, row in df.iterrows():
        cnpj = row[coluna_cnpj]

        # Consultar dados
        resultado = await service.consultar_cnpj(str(cnpj))

        # Atualizar DataFrame
        df.at[idx, 'Razão Social'] = resultado['razao_social']
        df.at[idx, 'Código CNAE Principal'] = resultado['cnae_codigo']
        df.at[idx, 'Descrição CNAE Principal'] = resultado['cnae_descricao']
        df.at[idx, 'Códigos CNAEs Secundários'] = resultado['cnaes_secundarios_codigos']
        df.at[idx, 'Descrições CNAEs Secundários'] = resultado['cnaes_secundarios_descricoes']
        df.at[idx, 'Status Processamento'] = resultado['status']

        # Contabilizar resultados
        if resultado['status'] == 'Encontrado':
            encontrados += 1
        elif resultado['status'] == 'Não Encontrado':
            nao_encontrados += 1
        else:
            erros += 1

        # Mostrar progresso
        progresso = ((idx + 1) / total) * 100
        print(f'  [{idx + 1}/{total}] {progresso:.1f}% - CNPJ: {cnpj} - Status: {resultado["status"]}')

        # Pequeno delay para não sobrecarregar o banco
        if (idx + 1) % 10 == 0:
            await asyncio.sleep(0.1)

    # Salvar planilha de resultado
    try:
        df.to_excel(arquivo_saida, index=False)
        print(f'\n[OK] Planilha de resultado salva em: {arquivo_saida}')
    except Exception as e:
        print(f'\n[ERRO] Erro ao salvar planilha: {e}')
        return

    # Relatório final
    print(f'\n{"="*80}')
    print('RELATORIO DE PROCESSAMENTO')
    print(f'{"="*80}')
    print(f'Total de CNPJs processados: {total}')
    print(f'  [OK] Encontrados: {encontrados} ({(encontrados/total*100):.1f}%)')
    print(f'  [NAO ENCONTRADO] Nao encontrados: {nao_encontrados} ({(nao_encontrados/total*100):.1f}%)')
    print(f'  [AVISO] Erros: {erros} ({(erros/total*100):.1f}%)')
    print(f'{"="*80}\n')


async def main():
    """Função principal para processar todas as planilhas"""

    print(f'\n{"#"*80}')
    print('PROCESSADOR DE CNPJs - RECEITA FEDERAL')
    print(f'{"#"*80}')
    print(f'Início: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}')

    # Criar pasta de resultado se não existir
    pasta_resultado = Path('resultado')
    pasta_resultado.mkdir(exist_ok=True)
    print(f'\n[OK] Pasta de resultado: {pasta_resultado.absolute()}')

    # Arquivos a processar
    arquivos = [
        {
            'entrada': 'dados/entrada/CNPJs modelo 1.xlsx',
            'saida': 'resultado/CNPJs_modelo_1_processado.xlsx'
        },
        {
            'entrada': 'dados/entrada/CNPJs modelo 2.xlsx',
            'saida': 'resultado/CNPJs_modelo_2_processado.xlsx'
        }
    ]

    # Processar cada arquivo
    for arquivo in arquivos:
        entrada = arquivo['entrada']
        saida = arquivo['saida']

        if not os.path.exists(entrada):
            print(f'\n[AVISO] Arquivo nao encontrado: {entrada}')
            continue

        await processar_planilha(entrada, saida)

    print(f'\n{"#"*80}')
    print(f'Fim: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}')
    print('PROCESSAMENTO CONCLUÍDO')
    print(f'{"#"*80}\n')


if __name__ == '__main__':
    asyncio.run(main())
