"""
Pydantic models for API requests and responses
"""
from typing import Optional, List
from pydantic import BaseModel, Field


# Available fields from database
class AvailableFields(BaseModel):
    """Available fields that can be selected"""

    # Empresa fields
    empresa: List[str] = [
        'cnpj_basico',
        'razao_social',
        'natureza_juridica',
        'qualificacao_responsavel',
        'capital_social',
        'porte_empresa',
        'ente_federativo_responsavel'
    ]

    # Estabelecimento fields
    estabelecimento: List[str] = [
        'cnpj_completo',
        'cnpj_ordem',
        'cnpj_dv',
        'matriz_filial',
        'nome_fantasia',
        'situacao_cadastral',
        'data_situacao_cadastral',
        'motivo_situacao_cadastral',
        'nome_cidade_exterior',
        'pais',
        'data_inicio_atividade',
        'cnae_fiscal_principal',
        'cnae_fiscal_secundaria',
        'tipo_logradouro',
        'logradouro',
        'numero',
        'complemento',
        'bairro',
        'cep',
        'uf',
        'municipio',
        'ddd_1',
        'telefone_1',
        'ddd_2',
        'telefone_2',
        'ddd_fax',
        'fax',
        'correio_eletronico',
        'situacao_especial',
        'data_situacao_especial'
    ]

    # Simples fields
    simples: List[str] = [
        'opcao_simples',
        'data_opcao_simples',
        'data_exclusao_simples',
        'opcao_mei',
        'data_opcao_mei',
        'data_exclusao_mei'
    ]

    # CNAE fields
    cnae: List[str] = [
        'codigo_cnae_principal',
        'descricao_cnae_principal',
        'codigos_cnaes_secundarios',
        'descricoes_cnaes_secundarios'
    ]


class CNPJQueryRequest(BaseModel):
    """Request model for single CNPJ query"""
    cnpj: str = Field(..., description="CNPJ to query (8 or 14 digits)")
    fields: List[str] = Field(
        default=[],
        description="List of fields to retrieve. Empty list returns all fields."
    )


class CNPJBatchQueryRequest(BaseModel):
    """Request model for batch CNPJ query"""
    cnpjs: List[str] = Field(..., description="List of CNPJs to query")
    fields: List[str] = Field(
        default=[],
        description="List of fields to retrieve. Empty list returns all fields."
    )
    method: str = Field(
        default="batch",
        description="Query method: 'batch' (efficient) or 'individual'"
    )


class CNPJResponse(BaseModel):
    """Response model for CNPJ data"""
    cnpj: str
    status: str
    data: Optional[dict] = None
    error: Optional[str] = None


class CNPJBatchResponse(BaseModel):
    """Response model for batch CNPJ query"""
    total: int
    successful: int
    failed: int
    results: List[CNPJResponse]


class UploadResponse(BaseModel):
    """Response model for file upload"""
    filename: str
    total_rows: int
    cnpj_column: str
    preview: List[dict] = Field(default_factory=list)


class ProcessRequest(BaseModel):
    """Request model for processing uploaded file"""
    filename: str
    fields: List[str] = Field(default=[])
    method: str = Field(default="batch")


class FieldsListResponse(BaseModel):
    """Response model for available fields"""
    empresa: List[dict]
    estabelecimento: List[dict]
    simples: List[dict]
    cnae: List[dict]


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    database: str
    version: str
