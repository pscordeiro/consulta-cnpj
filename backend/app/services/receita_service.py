"""
Service for querying Receita Federal database
Supports both individual and batch queries with dynamic field selection
"""
import asyncpg
from typing import List, Dict, Optional, Set
from ..core.database import db_manager


class ReceitaService:
    """Service for querying CNPJ data from Receita Federal database"""

    # Field mapping: API field name -> (table, column)
    FIELD_MAPPING = {
        # Empresa fields
        'cnpj_basico': ('e', 'cnpj_basico'),
        'razao_social': ('e', 'razao_social'),
        'natureza_juridica': ('e', 'natureza_juridica'),
        'qualificacao_responsavel': ('e', 'qualificacao_responsavel'),
        'capital_social': ('e', 'capital_social'),
        'porte_empresa': ('e', 'porte_empresa'),
        'ente_federativo_responsavel': ('e', 'ente_federativo_responsavel'),

        # Estabelecimento fields
        'cnpj_completo': ('est', "e.cnpj_basico || est.cnpj_ordem || est.cnpj_dv"),
        'cnpj_ordem': ('est', 'cnpj_ordem'),
        'cnpj_dv': ('est', 'cnpj_dv'),
        'matriz_filial': ('est', 'matriz_filial'),
        'nome_fantasia': ('est', 'nome_fantasia'),
        'situacao_cadastral': ('est', 'situacao_cadastral'),
        'data_situacao_cadastral': ('est', 'data_situacao_cadastral'),
        'motivo_situacao_cadastral': ('est', 'motivo_situacao_cadastral'),
        'nome_cidade_exterior': ('est', 'nome_cidade_exterior'),
        'pais': ('est', 'pais'),
        'data_inicio_atividade': ('est', 'data_inicio_atividade'),
        'cnae_fiscal_principal': ('est', 'cnae_fiscal_principal'),
        'cnae_fiscal_secundaria': ('est', 'cnae_fiscal_secundaria'),
        'tipo_logradouro': ('est', 'tipo_logradouro'),
        'logradouro': ('est', 'logradouro'),
        'numero': ('est', 'numero'),
        'complemento': ('est', 'complemento'),
        'bairro': ('est', 'bairro'),
        'cep': ('est', 'cep'),
        'uf': ('est', 'uf'),
        'municipio': ('est', 'municipio'),
        'ddd_1': ('est', 'ddd_1'),
        'telefone_1': ('est', 'telefone_1'),
        'ddd_2': ('est', 'ddd_2'),
        'telefone_2': ('est', 'telefone_2'),
        'ddd_fax': ('est', 'ddd_fax'),
        'fax': ('est', 'fax'),
        'correio_eletronico': ('est', 'correio_eletronico'),
        'situacao_especial': ('est', 'situacao_especial'),
        'data_situacao_especial': ('est', 'data_situacao_especial'),

        # Simples fields
        'opcao_simples': ('s', 'opcao_simples'),
        'data_opcao_simples': ('s', 'data_opcao_simples'),
        'data_exclusao_simples': ('s', 'data_exclusao_simples'),
        'opcao_mei': ('s', 'opcao_mei'),
        'data_opcao_mei': ('s', 'data_opcao_mei'),
        'data_exclusao_mei': ('s', 'data_exclusao_mei'),

        # CNAE fields (special handling)
        'codigo_cnae_principal': ('cnae', 'codigo'),
        'descricao_cnae_principal': ('cnae', 'descricao'),
        'codigos_cnaes_secundarios': ('cnae_sec', 'codigos'),
        'descricoes_cnaes_secundarios': ('cnae_sec', 'descricoes'),
    }

    def _limpar_cnpj(self, cnpj: str) -> str:
        """Remove non-numeric characters from CNPJ"""
        return ''.join(filter(str.isdigit, str(cnpj)))

    def _extrair_cnpj_basico(self, cnpj: str) -> Optional[str]:
        """Extract basic CNPJ (first 8 digits)"""
        cnpj_clean = self._limpar_cnpj(cnpj)
        if not cnpj_clean:
            return None
        if len(cnpj_clean) == 14:
            return cnpj_clean[:8]
        elif len(cnpj_clean) == 8:
            return cnpj_clean
        return None

    def _build_select_clause(self, fields: List[str]) -> str:
        """Build SELECT clause based on requested fields"""
        if not fields:
            # Return all fields if none specified
            fields = list(self.FIELD_MAPPING.keys())

        select_parts = []
        for field in fields:
            if field in self.FIELD_MAPPING:
                table, column = self.FIELD_MAPPING[field]
                # Handle computed fields
                if '||' in column or '(' in column:
                    select_parts.append(f"{column} as {field}")
                else:
                    select_parts.append(f"{table}.{column} as {field}")

        return ', '.join(select_parts) if select_parts else 'e.cnpj_basico'

    def _determine_joins(self, fields: List[str]) -> Dict[str, bool]:
        """Determine which tables need to be joined based on requested fields"""
        if not fields:
            # Include all joins if no specific fields requested
            return {
                'estabelecimento': True,
                'simples': True,
                'cnae': True,
                'cnae_secundarios': True
            }

        joins = {
            'estabelecimento': False,
            'simples': False,
            'cnae': False,
            'cnae_secundarios': False
        }

        for field in fields:
            if field not in self.FIELD_MAPPING:
                continue

            table, _ = self.FIELD_MAPPING[field]
            if table == 'est' or field.startswith('cnae_'):
                joins['estabelecimento'] = True
            if table == 's':
                joins['simples'] = True
            if table == 'cnae':
                joins['cnae'] = True
            if table == 'cnae_sec':
                joins['cnae_secundarios'] = True

        return joins

    async def _processar_cnaes_secundarios(
        self, conn: asyncpg.Connection, cnae_secundaria_str: str
    ) -> tuple[str, str]:
        """Process secondary CNAEs and return codes and descriptions"""
        if not cnae_secundaria_str:
            return ('', '')

        cnaes_secundarios = [
            cnae.strip() for cnae in cnae_secundaria_str.split(',') if cnae.strip()
        ]

        if not cnaes_secundarios:
            return ('', '')

        try:
            cnaes_int = [int(cnae) for cnae in cnaes_secundarios if cnae.isdigit()]
        except ValueError:
            return ('', '')

        if not cnaes_int:
            return ('', '')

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

    async def consultar_cnpj_individual(
        self, cnpj: str, fields: List[str] = None
    ) -> Dict:
        """
        Query single CNPJ (individual method)

        Args:
            cnpj: CNPJ to query
            fields: List of fields to retrieve

        Returns:
            Dict with CNPJ data
        """
        if fields is None:
            fields = []

        cnpj_basico = self._extrair_cnpj_basico(cnpj)
        if not cnpj_basico:
            return {
                'cnpj': cnpj,
                'status': 'CNPJ Inválido',
                'data': None,
                'error': 'Formato de CNPJ inválido'
            }

        conn = await db_manager.get_connection()
        try:
            select_clause = self._build_select_clause(fields)
            joins = self._determine_joins(fields)

            # Build query with only necessary joins
            query = f"""
            SELECT {select_clause}
            FROM empresa e
            """

            if joins['estabelecimento']:
                query += """
                LEFT JOIN estabelecimento est ON e.cnpj_basico = est.cnpj_basico AND est.cnpj_ordem = '0001'
                """

            if joins['cnae']:
                query += """
                LEFT JOIN cnae ON est.cnae_fiscal_principal = cnae.codigo
                """

            if joins['simples']:
                query += """
                LEFT JOIN simples s ON e.cnpj_basico = s.cnpj_basico
                """

            query += """
            WHERE e.cnpj_basico = $1
            LIMIT 1
            """

            result = await conn.fetchrow(query, cnpj_basico)

            if not result:
                return {
                    'cnpj': cnpj,
                    'status': 'Não Encontrado',
                    'data': None,
                    'error': 'CNPJ não encontrado na base de dados'
                }

            # Convert result to dict
            data = dict(result)

            # Process secondary CNAEs if requested
            if joins['cnae_secundarios'] and 'cnae_fiscal_secundaria' in data:
                codigos, descricoes = await self._processar_cnaes_secundarios(
                    conn, data.get('cnae_fiscal_secundaria', '')
                )
                data['codigos_cnaes_secundarios'] = codigos
                data['descricoes_cnaes_secundarios'] = descricoes

            return {
                'cnpj': cnpj,
                'status': 'Encontrado',
                'data': data,
                'error': None
            }

        except Exception as e:
            return {
                'cnpj': cnpj,
                'status': 'Erro',
                'data': None,
                'error': str(e)
            }
        finally:
            await db_manager.release_connection(conn)

    async def consultar_cnpj_batch(
        self, cnpjs: List[str], fields: List[str] = None
    ) -> List[Dict]:
        """
        Query multiple CNPJs efficiently using batch method (single query with CTE)

        Args:
            cnpjs: List of CNPJs to query
            fields: List of fields to retrieve

        Returns:
            List of dicts with CNPJ data
        """
        if fields is None:
            fields = []

        # Extract basic CNPJs
        cnpj_mapping = {}  # cnpj_basico -> original_cnpj
        for cnpj in cnpjs:
            cnpj_basico = self._extrair_cnpj_basico(cnpj)
            if cnpj_basico:
                cnpj_mapping[cnpj_basico] = cnpj

        if not cnpj_mapping:
            return [
                {
                    'cnpj': cnpj,
                    'status': 'CNPJ Inválido',
                    'data': None,
                    'error': 'Formato de CNPJ inválido'
                }
                for cnpj in cnpjs
            ]

        conn = await db_manager.get_connection()
        try:
            select_clause = self._build_select_clause(fields)
            joins = self._determine_joins(fields)

            # Build efficient batch query using CTE
            query = f"""
            WITH cnpjs_buscar AS (
                SELECT unnest($1::text[]) as cnpj_basico
            )
            SELECT {select_clause}
            FROM cnpjs_buscar cb
            LEFT JOIN empresa e ON cb.cnpj_basico = e.cnpj_basico
            """

            if joins['estabelecimento']:
                query += """
                LEFT JOIN estabelecimento est ON e.cnpj_basico = est.cnpj_basico AND est.cnpj_ordem = '0001'
                """

            if joins['cnae']:
                query += """
                LEFT JOIN cnae ON est.cnae_fiscal_principal = cnae.codigo
                """

            if joins['simples']:
                query += """
                LEFT JOIN simples s ON e.cnpj_basico = s.cnpj_basico
                """

            # Execute batch query
            cnpjs_basicos = list(cnpj_mapping.keys())
            results = await conn.fetch(query, cnpjs_basicos)

            # Process results
            results_dict = {}
            for row in results:
                data = dict(row)
                cnpj_basico = data.get('cnpj_basico')
                if cnpj_basico:
                    results_dict[cnpj_basico] = data

            # Build response maintaining original order
            response = []
            for cnpj_basico, original_cnpj in cnpj_mapping.items():
                if cnpj_basico in results_dict:
                    data = results_dict[cnpj_basico]

                    # Process secondary CNAEs if needed
                    if joins['cnae_secundarios'] and 'cnae_fiscal_secundaria' in data:
                        codigos, descricoes = await self._processar_cnaes_secundarios(
                            conn, data.get('cnae_fiscal_secundaria', '')
                        )
                        data['codigos_cnaes_secundarios'] = codigos
                        data['descricoes_cnaes_secundarios'] = descricoes

                    response.append({
                        'cnpj': original_cnpj,
                        'status': 'Encontrado',
                        'data': data,
                        'error': None
                    })
                else:
                    response.append({
                        'cnpj': original_cnpj,
                        'status': 'Não Encontrado',
                        'data': None,
                        'error': 'CNPJ não encontrado na base de dados'
                    })

            return response

        except Exception as e:
            # Return error for all CNPJs in case of query failure
            return [
                {
                    'cnpj': cnpj,
                    'status': 'Erro',
                    'data': None,
                    'error': str(e)
                }
                for cnpj in cnpjs
            ]
        finally:
            await db_manager.release_connection(conn)

    async def consultar_cnpjs(
        self, cnpjs: List[str], fields: List[str] = None, method: str = 'batch'
    ) -> List[Dict]:
        """
        Query multiple CNPJs using specified method

        Args:
            cnpjs: List of CNPJs to query
            fields: List of fields to retrieve
            method: 'batch' (efficient) or 'individual'

        Returns:
            List of dicts with CNPJ data
        """
        if method == 'batch':
            return await self.consultar_cnpj_batch(cnpjs, fields)
        else:
            # Individual method - query one by one
            results = []
            for cnpj in cnpjs:
                result = await self.consultar_cnpj_individual(cnpj, fields)
                results.append(result)
            return results

    @staticmethod
    def get_available_fields() -> Dict[str, List[Dict[str, str]]]:
        """Get list of all available fields grouped by category"""
        return {
            'empresa': [
                {'name': 'cnpj_basico', 'label': 'CNPJ Básico', 'description': 'Primeiros 8 dígitos do CNPJ'},
                {'name': 'razao_social', 'label': 'Razão Social', 'description': 'Nome oficial da empresa'},
                {'name': 'natureza_juridica', 'label': 'Natureza Jurídica', 'description': 'Código da natureza jurídica'},
                {'name': 'qualificacao_responsavel', 'label': 'Qualificação do Responsável', 'description': 'Qualificação do responsável'},
                {'name': 'capital_social', 'label': 'Capital Social', 'description': 'Capital social da empresa'},
                {'name': 'porte_empresa', 'label': 'Porte', 'description': 'Porte da empresa'},
                {'name': 'ente_federativo_responsavel', 'label': 'Ente Federativo', 'description': 'Ente federativo responsável'},
            ],
            'estabelecimento': [
                {'name': 'cnpj_completo', 'label': 'CNPJ Completo', 'description': '14 dígitos do CNPJ'},
                {'name': 'cnpj_ordem', 'label': 'Ordem', 'description': 'Número de ordem do estabelecimento'},
                {'name': 'cnpj_dv', 'label': 'DV', 'description': 'Dígito verificador'},
                {'name': 'matriz_filial', 'label': 'Matriz/Filial', 'description': 'Identificador de matriz ou filial'},
                {'name': 'nome_fantasia', 'label': 'Nome Fantasia', 'description': 'Nome fantasia do estabelecimento'},
                {'name': 'situacao_cadastral', 'label': 'Situação Cadastral', 'description': 'Situação cadastral'},
                {'name': 'data_situacao_cadastral', 'label': 'Data Situação', 'description': 'Data da situação cadastral'},
                {'name': 'motivo_situacao_cadastral', 'label': 'Motivo Situação', 'description': 'Motivo da situação cadastral'},
                {'name': 'data_inicio_atividade', 'label': 'Data Início', 'description': 'Data de início das atividades'},
                {'name': 'cnae_fiscal_principal', 'label': 'CNAE Principal', 'description': 'Código CNAE principal'},
                {'name': 'cnae_fiscal_secundaria', 'label': 'CNAEs Secundários', 'description': 'Códigos CNAE secundários'},
                {'name': 'tipo_logradouro', 'label': 'Tipo Logradouro', 'description': 'Tipo do logradouro'},
                {'name': 'logradouro', 'label': 'Logradouro', 'description': 'Nome do logradouro'},
                {'name': 'numero', 'label': 'Número', 'description': 'Número do endereço'},
                {'name': 'complemento', 'label': 'Complemento', 'description': 'Complemento do endereço'},
                {'name': 'bairro', 'label': 'Bairro', 'description': 'Bairro'},
                {'name': 'cep', 'label': 'CEP', 'description': 'Código postal'},
                {'name': 'uf', 'label': 'UF', 'description': 'Unidade federativa'},
                {'name': 'municipio', 'label': 'Município', 'description': 'Código do município'},
                {'name': 'ddd_1', 'label': 'DDD 1', 'description': 'DDD telefone 1'},
                {'name': 'telefone_1', 'label': 'Telefone 1', 'description': 'Número telefone 1'},
                {'name': 'ddd_2', 'label': 'DDD 2', 'description': 'DDD telefone 2'},
                {'name': 'telefone_2', 'label': 'Telefone 2', 'description': 'Número telefone 2'},
                {'name': 'correio_eletronico', 'label': 'E-mail', 'description': 'Endereço de e-mail'},
                {'name': 'situacao_especial', 'label': 'Situação Especial', 'description': 'Situação especial'},
                {'name': 'data_situacao_especial', 'label': 'Data Situação Especial', 'description': 'Data da situação especial'},
            ],
            'simples': [
                {'name': 'opcao_simples', 'label': 'Opção Simples', 'description': 'Optante pelo Simples Nacional'},
                {'name': 'data_opcao_simples', 'label': 'Data Opção Simples', 'description': 'Data da opção pelo Simples'},
                {'name': 'data_exclusao_simples', 'label': 'Data Exclusão Simples', 'description': 'Data de exclusão do Simples'},
                {'name': 'opcao_mei', 'label': 'Opção MEI', 'description': 'Optante pelo MEI'},
                {'name': 'data_opcao_mei', 'label': 'Data Opção MEI', 'description': 'Data da opção pelo MEI'},
                {'name': 'data_exclusao_mei', 'label': 'Data Exclusão MEI', 'description': 'Data de exclusão do MEI'},
            ],
            'cnae': [
                {'name': 'codigo_cnae_principal', 'label': 'Código CNAE Principal', 'description': 'Código da atividade principal'},
                {'name': 'descricao_cnae_principal', 'label': 'Descrição CNAE Principal', 'description': 'Descrição da atividade principal'},
                {'name': 'codigos_cnaes_secundarios', 'label': 'Códigos CNAEs Secundários', 'description': 'Códigos das atividades secundárias'},
                {'name': 'descricoes_cnaes_secundarios', 'label': 'Descrições CNAEs Secundários', 'description': 'Descrições das atividades secundárias'},
            ]
        }
