"""
Serviço para integração com banco de dados da Receita Federal
"""

import uuid
from datetime import date

import asyncpg
from sqlmodel import Session

from app.core.config import settings
from app.models import AddressCreate, Person, PersonCreate, PersonType, PersonUpdate, Address, AddressCreate, Contact, ContactCreate
from app.models.receita import (
    CNAESecundario,
    EmpresaReceita,
    EmpresaReceitaCompleta,
    EstabelecimentoReceita,
    PersonCreateWithReceitaResponse,
    SimplesReceita,
    SyncReceitaResponse
)
from app.services import person_service


class ReceitaFederalService:
    """Serviço para consultas na base da Receita Federal"""

    def __init__(self):
        self.db_config = {
            'host': settings.RECEITA_DB_HOST,
            'port': settings.RECEITA_DB_PORT,
            'database': settings.RECEITA_DB_NAME,
            'user': settings.RECEITA_DB_USER,
            'password': settings.RECEITA_DB_PASSWORD,
        }

    async def _create_connection(self) -> asyncpg.Connection | None:
        """Cria conexão com o banco da Receita Federal"""
        try:
            conn = await asyncpg.connect(**self.db_config)
            return conn
        except Exception as e:
            print(f'Erro ao conectar com banco da Receita: {e}')
            return None

    async def _consultar_empresa_basico(
        self, conn: asyncpg.Connection, cnpj_basico: str
    ) -> EmpresaReceita | None:
        """Consulta dados básicos da empresa"""
        query = """
        SELECT
            e.cnpj_basico,
            e.razao_social,
            e.natureza_juridica,
            nj.descricao as natureza_juridica_descricao,
            e.qualificacao_responsavel,
            qr.descricao as qualificacao_responsavel_descricao,
            e.capital_social,
            e.porte_empresa,
            CASE
                WHEN e.porte_empresa = '01' THEN 'Microempresa'
                WHEN e.porte_empresa = '03' THEN 'Empresa de Pequeno Porte'
                WHEN e.porte_empresa = '05' THEN 'Demais'
                ELSE 'Não informado'
            END as porte_empresa_descricao,
            e.ente_federativo_responsavel
        FROM empresa e
        LEFT JOIN natureza nj ON e.natureza_juridica = nj.codigo
        LEFT JOIN qualificacao qr ON e.qualificacao_responsavel = qr.codigo
        WHERE e.cnpj_basico = $1
        """

        try:
            result = await conn.fetchrow(query, cnpj_basico)
            if result:
                return EmpresaReceita(**dict(result))
            else:
                return None
        except Exception as e:
            print(f'Erro na consulta empresa: {e}')
            return None

    async def _consultar_estabelecimentos(
        self, conn: asyncpg.Connection, cnpj_basico: str
    ) -> list[EstabelecimentoReceita]:
        """Consulta estabelecimentos da empresa"""
        query = """
        SELECT
            est.cnpj_basico,
            est.cnpj_ordem,
            est.cnpj_dv,
            est.cnpj_basico || est.cnpj_ordem || est.cnpj_dv as cnpj_completo,
            CASE
                WHEN est.cnpj_ordem = '0001' THEN 'MATRIZ'
                ELSE 'FILIAL'
            END as tipo_estabelecimento,
            est.nome_fantasia,
            est.situacao_cadastral,
            CASE
                WHEN est.situacao_cadastral = '01' THEN 'NULA'
                WHEN est.situacao_cadastral = '02' THEN 'ATIVA'
                WHEN est.situacao_cadastral = '03' THEN 'SUSPENSA'
                WHEN est.situacao_cadastral = '04' THEN 'INAPTA'
                WHEN est.situacao_cadastral = '08' THEN 'BAIXADA'
                ELSE 'SITUAÇÃO DESCONHECIDA'
            END as situacao_cadastral_descricao,
            est.data_situacao_cadastral,
            est.motivo_situacao_cadastral,
            m.descricao as motivo_situacao_descricao,
            est.data_inicio_atividade,
            est.cnae_fiscal_principal,
            cnae_prin.descricao as cnae_principal_descricao,
            est.cnae_fiscal_secundaria,
            est.tipo_logradouro,
            est.logradouro,
            est.numero,
            est.complemento,
            est.bairro,
            est.cep,
            est.uf,
            est.municipio,
            mun.descricao as municipio_descricao,
            est.ddd_1,
            est.telefone_1,
            est.ddd_2,
            est.telefone_2,
            est.correio_eletronico
        FROM estabelecimento est
        LEFT JOIN motivo m ON est.motivo_situacao_cadastral = m.codigo
        LEFT JOIN cnae cnae_prin ON est.cnae_fiscal_principal = cnae_prin.codigo
        LEFT JOIN municipio mun ON est.municipio = mun.codigo
        WHERE est.cnpj_basico = $1
        ORDER BY est.cnpj_ordem
        """

        results = await conn.fetch(query, cnpj_basico)
        return [EstabelecimentoReceita(**dict(row)) for row in results]

    async def _consultar_simples(
        self, conn: asyncpg.Connection, cnpj_basico: str
    ) -> SimplesReceita | None:
        """Consulta informações do Simples Nacional"""
        query = """
        SELECT
            sim.cnpj_basico,
            sim.opcao_pelo_simples,
            CASE
                WHEN sim.opcao_pelo_simples = 'S' THEN 'SIM'
                WHEN sim.opcao_pelo_simples = 'N' THEN 'NÃO'
                ELSE 'NÃO INFORMADO'
            END as opcao_simples_descricao,
            sim.data_opcao_simples,
            sim.data_exclusao_simples,
            sim.opcao_mei,
            CASE
                WHEN sim.opcao_mei = 'S' THEN 'SIM'
                WHEN sim.opcao_mei = 'N' THEN 'NÃO'
                ELSE 'NÃO INFORMADO'
            END as opcao_mei_descricao,
            sim.data_opcao_mei,
            sim.data_exclusao_mei
        FROM simples sim
        WHERE sim.cnpj_basico = $1
        """

        result = await conn.fetchrow(query, cnpj_basico)
        if result:
            return SimplesReceita(**dict(result))
        return None

    async def _processar_cnaes_secundarios(
        self, conn: asyncpg.Connection, cnae_secundaria_str: str
    ) -> list[CNAESecundario]:
        """Processa string de CNAEs secundários e retorna descrições"""
        if not cnae_secundaria_str:
            return []

        # CNAEs secundários são separados por vírgula
        cnaes_secundarios = [
            cnae.strip() for cnae in cnae_secundaria_str.split(',') if cnae.strip()
        ]

        if not cnaes_secundarios:
            return []

        # Converter para inteiros
        try:
            cnaes_int = [int(cnae)
                         for cnae in cnaes_secundarios if cnae.isdigit()]
        except ValueError:
            return []

        if not cnaes_int:
            return []

        # Buscar descrições dos CNAEs
        query = """
        SELECT codigo, descricao
        FROM cnae
        WHERE codigo = ANY($1::integer[])
        ORDER BY codigo
        """

        results = await conn.fetch(query, cnaes_int)
        return [
            CNAESecundario(codigo=str(row['codigo']),
                           descricao=row['descricao'])
            for row in results
        ]
        
    def _contact_exists(self, contacts: list[Contact], value) -> list[Contact] | None:
        return list(filter(lambda x: value in x.value, contacts))
        
    def _addres_exists(self, addres: list[Address], zip_code, number) -> list[Address] | None:
        return list(filter(lambda x: zip_code in x.zip_code and number in x.number, addres))
    
    async def consultar_empresa_completa(
        self, cnpj: str
    ) -> EmpresaReceitaCompleta | None:
        """Consulta dados completos da empresa na Receita Federal"""
        # Limpar CNPJ e extrair parte básica
        cnpj_clean = ''.join(filter(str.isdigit, cnpj))

        # Se tem 14 dígitos, usar os primeiros 8 para busca básica
        # Se tem 8 dígitos, usar como está
        if len(cnpj_clean) == 14:
            cnpj_basico = cnpj_clean[:8]
        elif len(cnpj_clean) == 8:
            cnpj_basico = cnpj_clean
        else:
            # CNPJ inválido
            print(f'CNPJ inválido: {cnpj_clean} (tamanho: {len(cnpj_clean)})')
            return None

        conn = await self._create_connection()
        if not conn:
            return None

        try:
            # Consultar dados sequencialmente para evitar conflitos de conexão
            empresa = await self._consultar_empresa_basico(conn, cnpj_basico)
            estabelecimentos = await self._consultar_estabelecimentos(conn, cnpj_basico)
            simples = await self._consultar_simples(conn, cnpj_basico)

            # Processar CNAEs secundários
            cnaes_secundarios = []
            for est in estabelecimentos:
                if est.cnae_fiscal_secundaria:
                    cnaes_est = await self._processar_cnaes_secundarios(
                        conn, est.cnae_fiscal_secundaria
                    )
                    cnaes_secundarios.extend(cnaes_est)

            return EmpresaReceitaCompleta(
                empresa=empresa,
                estabelecimentos=estabelecimentos,
                simples=simples,
                cnaes_secundarios=cnaes_secundarios,
            )

        except Exception as e:
            print(f'Erro ao consultar empresa: {e}')
            return None

        finally:
            await conn.close()

    def _mapear_porte_receita_para_nosso(self, porte_receita: int | None) -> int | None:
        """Mapeia porte da Receita para nosso enum"""
        if not porte_receita:
            return None

        mapeamento = {
            1: 1,  # Microempresa
            3: 2,  # EPP
            5: 3,  # Demais
        }
        return mapeamento.get(porte_receita)

    def _mapear_simples_para_bool(self, opcao_simples: str | None) -> bool | None:
        """Mapeia opção do Simples para boolean"""
        if not opcao_simples:
            return None
        return opcao_simples.upper() == 'S'

    def _mapear_tipo_estabelecimento(self, cnpj_ordem: str) -> int:
        """Mapeia ordem do CNPJ para tipo estabelecimento"""
        return 1 if cnpj_ordem == '0001' else 2  # 1=Matriz, 2=Filial

    # @audit_update(
    #     'person',
    #     get_entity_id=lambda args_or_kwargs: args_or_kwargs['person'].id if isinstance(
    #         args_or_kwargs, dict) else args_or_kwargs[2].id,
    #     get_old_values=lambda args_or_kwargs: args_or_kwargs['person'].model_dump(
    #     ) if isinstance(args_or_kwargs, dict) else args_or_kwargs[2].model_dump(),
    # )
    async def sincronizar_dados_receita(
        self,
        session: Session,
        person: Person,
        current_user_id: uuid.UUID,
        campos_atualizar: list[str] | None = None,
    ) -> SyncReceitaResponse:
        """Sincroniza dados da pessoa com a Receita Federal"""

        # Validações iniciais
        if person.person_type != PersonType.JURIDICA:
            return SyncReceitaResponse(
                success=False,
                message='Sincronização disponível apenas para Pessoa Jurídica',
                errors=['Person type must be JURIDICA'],
            )

        if not person.document or len(person.document) not in [8, 14]:
            return SyncReceitaResponse(
                success=False,
                message='CNPJ inválido para consulta',
                errors=['Invalid CNPJ format'],
            )

        # Consultar dados na Receita
        dados_receita = await self.consultar_empresa_completa(person.document)

        if not dados_receita or not dados_receita.empresa:
            return SyncReceitaResponse(
                success=False,
                message='Empresa não encontrada na base da Receita Federal',
                errors=['Company not found in Receita Federal database'],
            )

        # Preparar dados para atualização
        update_data = {}
        campos_atualizados = []

        empresa = dados_receita.empresa
        estabelecimento_matriz = next(
            (
                est
                for est in dados_receita.estabelecimentos
                if est.tipo_estabelecimento == 'MATRIZ'
            ),
            dados_receita.estabelecimentos[0]
            if dados_receita.estabelecimentos
            else None,
        )
        simples = dados_receita.simples

        # Mapear campos (se não especificado, atualiza todos disponíveis)
        campos_map = {
            'name': empresa.razao_social,
            'trade_name': estabelecimento_matriz.nome_fantasia
            if estabelecimento_matriz
            else None,
            'natureza_juridica': f'{empresa.natureza_juridica} - {empresa.natureza_juridica_descricao}'
            if empresa.natureza_juridica and empresa.natureza_juridica_descricao
            else empresa.natureza_juridica_descricao,
            'porte': self._mapear_porte_receita_para_nosso(empresa.porte_empresa),
            'data_abertura': date(estabelecimento_matriz.data_inicio_atividade.year, estabelecimento_matriz.data_inicio_atividade.month, estabelecimento_matriz.data_inicio_atividade.day)
            if estabelecimento_matriz
            else None,
            'situacao_cadastral': estabelecimento_matriz.situacao_cadastral_descricao
            if estabelecimento_matriz
            else None,
            'data_situacao_cadastral': estabelecimento_matriz.data_situacao_cadastral
            if estabelecimento_matriz
            else None,
            'cnae_main': str(estabelecimento_matriz.cnae_fiscal_principal)
            if estabelecimento_matriz and estabelecimento_matriz.cnae_fiscal_principal
            else None,
            'cnae_main_description': estabelecimento_matriz.cnae_principal_descricao
            if estabelecimento_matriz
            else None,
            'tipo_estabelecimento': self._mapear_tipo_estabelecimento(
                estabelecimento_matriz.cnpj_ordem
            )
            if estabelecimento_matriz
            else None,
            'optante_simples': self._mapear_simples_para_bool(
                simples.opcao_pelo_simples
            )
            if simples
            else None,
            'data_inclusao_simples': simples.data_opcao_simples if simples else None,
            'data_exclusao_simples': simples.data_exclusao_simples if simples else None,
        }

        # Filtrar campos a atualizar
        for campo, valor in campos_map.items():
            if campos_atualizar is None or campo in campos_atualizar:
                if valor is not None:
                    update_data[campo] = valor
                    campos_atualizados.append(campo)

        # CNAEs secundários (concatenar códigos)
        if campos_atualizar is None or 'cnae_secondary' in campos_atualizar:
            if dados_receita.cnaes_secundarios:
                cnae_sec_codes = [
                    cnae.codigo for cnae in dados_receita.cnaes_secundarios
                ]
                update_data['cnae_secondary'] = ';'.join(cnae_sec_codes)
                campos_atualizados.append('cnae_secondary')

        # Aplicar atualizações
        if update_data:
            person_update = PersonUpdate(**update_data)
            person.sqlmodel_update(
                person_update.model_dump(exclude_unset=True))
        
            if "endereco" in campos_atualizar and len(self._addres_exists(person.addresses, estabelecimento_matriz.cep, estabelecimento_matriz.numero)) == 0:
                
                address_in = AddressCreate(
                    city=estabelecimento_matriz.municipio_descricao,
                    state=estabelecimento_matriz.uf,
                    neighborhood=estabelecimento_matriz.bairro,
                    complement=estabelecimento_matriz.complemento,
                    is_primary=True,
                    zip_code=estabelecimento_matriz.cep,
                    number=estabelecimento_matriz.numero,
                    street=estabelecimento_matriz.logradouro,
                    person_id=person.id,
                )

                address_obj = Address.model_validate(address_in)
                session.add(address_obj)
                
            if "telefone_1" in campos_atualizar and len(self._contact_exists(person.contacts, estabelecimento_matriz.telefone_1)) == 0:
                
                contact_in = ContactCreate(
                    contact_type=1,
                    is_primary=True,
                    is_verified=True,
                    person_id=person.id,
                    value=f"({estabelecimento_matriz.ddd_1}) {estabelecimento_matriz.telefone_1}"
                )

                contact_obj = Contact.model_validate(contact_in)
                session.add(contact_obj)
                
            if "telefone_2" in campos_atualizar and len(self._contact_exists(person.contacts, estabelecimento_matriz.telefone_2)) == 0:
                
                contact_in = ContactCreate(
                    contact_type=1,
                    is_primary=False,
                    is_verified=True,
                    person_id=person.id,
                    value=f"({estabelecimento_matriz.ddd_2}) {estabelecimento_matriz.telefone_2}"
                )

                contact_obj = Contact.model_validate(contact_in)
                session.add(contact_obj)
            
            session.add(person)
            session.flush()
            session.refresh(person)

        return SyncReceitaResponse(
            success=True,
            message=f'Sincronização realizada com sucesso. {len(campos_atualizados)} campos atualizados.',
            campos_atualizados=campos_atualizados,
            dados_receita=dados_receita,
        )

    def _criar_person_com_dados_receita(
        self,
        dados_receita: EmpresaReceitaCompleta,
        role: int,
        is_active: bool,
        odoo_company_id: int | None = None,
    ) -> PersonCreate:
        """Cria PersonCreate com dados da Receita Federal"""
        empresa = dados_receita.empresa
        estabelecimento_matriz = next(
            (
                est
                for est in dados_receita.estabelecimentos
                if est.tipo_estabelecimento == 'MATRIZ'
            ),
            dados_receita.estabelecimentos[0]
            if dados_receita.estabelecimentos
            else None,
        )
        simples = dados_receita.simples

        # Criar dados básicos da pessoa
        person_data = {
            'person_type': PersonType.JURIDICA,
            'document': estabelecimento_matriz.cnpj_completo
            if estabelecimento_matriz
            else empresa.cnpj_basico,
            'name': empresa.razao_social or 'Razão Social não informada',
            'trade_name': estabelecimento_matriz.nome_fantasia
            if estabelecimento_matriz
            else None,
            'role': role,
            'is_active': is_active,
            # Dados específicos de PJ
            'natureza_juridica': f'{empresa.natureza_juridica} - {empresa.natureza_juridica_descricao}'
            if empresa.natureza_juridica and empresa.natureza_juridica_descricao
            else empresa.natureza_juridica_descricao,
            'porte': self._mapear_porte_receita_para_nosso(empresa.porte_empresa),
            'data_abertura': estabelecimento_matriz.data_inicio_atividade
            if estabelecimento_matriz
            else None,
            'situacao_cadastral': estabelecimento_matriz.situacao_cadastral_descricao
            if estabelecimento_matriz
            else None,
            'data_situacao_cadastral': estabelecimento_matriz.data_situacao_cadastral
            if estabelecimento_matriz
            else None,
            'cnae_main': str(estabelecimento_matriz.cnae_fiscal_principal)
            if estabelecimento_matriz and estabelecimento_matriz.cnae_fiscal_principal
            else None,
            'cnae_main_description': estabelecimento_matriz.cnae_principal_descricao
            if estabelecimento_matriz
            else None,
            'tipo_estabelecimento': self._mapear_tipo_estabelecimento(
                estabelecimento_matriz.cnpj_ordem
            )
            if estabelecimento_matriz
            else 1,
            'optante_simples': self._mapear_simples_para_bool(
                simples.opcao_pelo_simples
            )
            if simples
            else None,
            'data_inclusao_simples': simples.data_opcao_simples if simples else None,
            'data_exclusao_simples': simples.data_exclusao_simples if simples else None,
            'odoo_company_id': odoo_company_id,
        }

        # CNAEs secundários
        if dados_receita.cnaes_secundarios:
            cnae_sec_codes = [
                cnae.codigo for cnae in dados_receita.cnaes_secundarios]
            person_data['cnae_secondary'] = ';'.join(cnae_sec_codes)

        return PersonCreate(**person_data)

    def _criar_address_com_dados_receita(
        self, dados_receita: EmpresaReceitaCompleta, person_id: uuid.UUID
    ) -> AddressCreate | None:
        """Cria AddressCreate com dados da matriz da Receita Federal"""
        estabelecimento_matriz = next(
            (
                est
                for est in dados_receita.estabelecimentos
                if est.tipo_estabelecimento == 'MATRIZ'
            ),
            dados_receita.estabelecimentos[0]
            if dados_receita.estabelecimentos
            else None,
        )

        if not estabelecimento_matriz:
            return None

        # Construir endereço
        street_parts = []
        if estabelecimento_matriz.tipo_logradouro:
            street_parts.append(estabelecimento_matriz.tipo_logradouro)
        if estabelecimento_matriz.logradouro:
            street_parts.append(estabelecimento_matriz.logradouro)

        street = ' '.join(street_parts) if street_parts else 'Não informado'

        address_data = {
            'person_id': person_id,
            'zip_code': estabelecimento_matriz.cep or '00000000',
            'street': street,
            'number': estabelecimento_matriz.numero or 'S/N',
            'complement': estabelecimento_matriz.complemento,
            'neighborhood': estabelecimento_matriz.bairro or 'Não informado',
            'city': estabelecimento_matriz.municipio_descricao or 'Não informado',
            'state': estabelecimento_matriz.uf or 'XX',
            'is_primary': True,
        }

        return AddressCreate(**address_data)

    async def criar_person_com_cnpj(
        self,
        session: Session,
        cnpj: str,
        role: int = 1,
        is_active: bool = True,
        create_address: bool = True,
        current_user_id: uuid.UUID = None,
        odoo_company_id: int | None = None,
    ) -> PersonCreateWithReceitaResponse:
        """Cria pessoa jurídica automaticamente com dados da Receita Federal"""

        # Validar CNPJ
        cnpj_clean = ''.join(filter(str.isdigit, cnpj))
        if len(cnpj_clean) not in [8, 14]:
            return PersonCreateWithReceitaResponse(
                success=False,
                message='CNPJ deve ter 8 ou 14 dígitos',
                errors=['Invalid CNPJ format'],
            )

        existing_person = person_service.get_person_by_document(
            session=session, document=cnpj_clean
        )
        if existing_person:
            return PersonCreateWithReceitaResponse(
                success=False,
                message='Já existe uma pessoa cadastrada com este CNPJ',
                errors=['Person with this document already exists'],
            )

        # Consultar dados na Receita Federal
        dados_receita = await self.consultar_empresa_completa(cnpj_clean)

        if not dados_receita or not dados_receita.empresa:
            return PersonCreateWithReceitaResponse(
                success=False,
                message='Empresa não encontrada na base da Receita Federal',
                errors=['Company not found in Receita Federal database'],
            )

        person = None
        address = None
        errors = []

        try:
            # Criar PersonCreate com dados da Receita
            person_create = self._criar_person_com_dados_receita(
                dados_receita, role, is_active, odoo_company_id
            )

            # Criar pessoa
            person = await person_service.create_person(
                session=session,
                person_in=person_create,
                current_user_id=current_user_id,
            )
            print(f'Pessoa criada com sucesso: {person.name}')

        except Exception as e:
            error_msg = f'Erro ao criar pessoa: {str(e)}'
            print(error_msg)
            errors.append(error_msg)
            session.rollback()
            return PersonCreateWithReceitaResponse(
                success=False,
                message=error_msg,
                person_id=None,
                address_id=None,
                dados_receita_utilizados=dados_receita,
                errors=errors,
            )

        # Tentar criar endereço se a pessoa foi criada com sucesso
        if person and create_address:
            try:
                address_create = self._criar_address_com_dados_receita(
                    dados_receita, person.id
                )
                if address_create:
                    address = await person_service.create_address(
                        session=session,
                        address_in=address_create,
                        current_user_id=current_user_id,
                    )
                    print(f'Endereço criado com sucesso: {address.street}')
                else:
                    print('Não foi possível criar endereço: dados insuficientes')

            except Exception as e:
                error_msg = f'Pessoa criada, mas erro ao criar endereço: {str(e)}'
                print(error_msg)
                errors.append(error_msg)

        # Commitar transação
        try:
            session.commit()
            print('Transação commitada com sucesso')
        except Exception as e:
            session.rollback()
            error_msg = f'Erro ao commitar transação: {str(e)}'
            print(error_msg)
            errors.append(error_msg)
            return PersonCreateWithReceitaResponse(
                success=False,
                message=error_msg,
                person_id=str(person.id) if person else None,
                address_id=None,
                person=person.model_dump() if person else None,
                dados_receita_utilizados=dados_receita,
                errors=errors,
            )

        # Retornar resultado
        success = person is not None
        message = 'Pessoa criada com sucesso utilizando dados da Receita Federal'

        if address:
            message += ' e endereço criado automaticamente'
        elif create_address and not address:
            message += ' (endereço não pôde ser criado)'

        if errors:
            message += f' - {len(errors)} aviso(s)'

        return PersonCreateWithReceitaResponse(
            success=success,
            message=message,
            person_id=str(person.id) if person else None,
            address_id=str(address.id) if address else None,
            person=person.model_dump() if person else None,
            address=address.model_dump() if address else None,
            dados_receita_utilizados=dados_receita,
            errors=errors,
        )


# Instância global do serviço
receita_service = ReceitaFederalService()
