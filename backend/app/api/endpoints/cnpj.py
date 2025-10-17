"""
CNPJ consultation endpoints
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List
import pandas as pd
import io
from pathlib import Path

from ...models.schemas import (
    CNPJQueryRequest,
    CNPJBatchQueryRequest,
    CNPJResponse,
    CNPJBatchResponse,
    FieldsListResponse,
    UploadResponse,
    ProcessRequest,
)
from ...services.receita_service import ReceitaService

router = APIRouter(prefix="/cnpj", tags=["CNPJ"])
receita_service = ReceitaService()

# Temporary storage for uploaded files (in production, use proper storage)
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/query", response_model=CNPJResponse)
async def query_single_cnpj(request: CNPJQueryRequest):
    """
    Query single CNPJ

    - **cnpj**: CNPJ to query (8 or 14 digits, with or without formatting)
    - **fields**: List of field names to retrieve (empty for all fields)
    """
    try:
        result = await receita_service.consultar_cnpj_individual(
            request.cnpj, request.fields
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query-batch", response_model=CNPJBatchResponse)
async def query_batch_cnpjs(request: CNPJBatchQueryRequest):
    """
    Query multiple CNPJs

    - **cnpjs**: List of CNPJs to query
    - **fields**: List of field names to retrieve (empty for all fields)
    - **method**: Query method - 'batch' (efficient, single query) or 'individual' (one by one)

    The batch method is significantly faster for large lists (100x+ performance improvement)
    """
    try:
        results = await receita_service.consultar_cnpjs(
            request.cnpjs, request.fields, request.method
        )

        # Calculate statistics
        successful = sum(1 for r in results if r['status'] == 'Encontrado')
        failed = len(results) - successful

        return CNPJBatchResponse(
            total=len(results),
            successful=successful,
            failed=failed,
            results=results
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/fields", response_model=FieldsListResponse)
async def get_available_fields():
    """
    Get list of all available fields that can be queried

    Returns fields grouped by category:
    - **empresa**: Company data
    - **estabelecimento**: Establishment data (address, contacts, etc.)
    - **simples**: Simples Nacional and MEI data
    - **cnae**: Economic activity codes and descriptions
    """
    try:
        fields = receita_service.get_available_fields()
        return fields
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload Excel file with CNPJs

    - **file**: Excel file (.xlsx or .xls) containing a column with CNPJs

    Returns information about the uploaded file and preview of data
    """
    try:
        # Validate file extension
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(
                status_code=400,
                detail="Invalid file format. Only .xlsx and .xls files are allowed"
            )

        # Read file
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))

        # Detect CNPJ column
        cnpj_column = None
        for col in df.columns:
            if 'cnpj' in col.lower():
                cnpj_column = col
                break

        if cnpj_column is None:
            raise HTTPException(
                status_code=400,
                detail=f"Could not detect CNPJ column. Available columns: {df.columns.tolist()}"
            )

        # Save file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, 'wb') as f:
            f.write(contents)

        # Create preview (first 5 rows)
        preview = df.head(5).to_dict('records')

        return UploadResponse(
            filename=file.filename,
            total_rows=len(df),
            cnpj_column=cnpj_column,
            preview=preview
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process-file", response_model=CNPJBatchResponse)
async def process_uploaded_file(request: ProcessRequest):
    """
    Process previously uploaded Excel file

    - **filename**: Name of the uploaded file
    - **fields**: List of fields to retrieve (empty for all)
    - **method**: Query method - 'batch' or 'individual'

    Returns results for all CNPJs in the file
    """
    try:
        # Read file
        file_path = UPLOAD_DIR / request.filename
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"File {request.filename} not found. Please upload it first."
            )

        df = pd.read_excel(file_path)

        # Detect CNPJ column
        cnpj_column = None
        for col in df.columns:
            if 'cnpj' in col.lower():
                cnpj_column = col
                break

        if cnpj_column is None:
            raise HTTPException(
                status_code=400,
                detail="Could not detect CNPJ column"
            )

        # Extract CNPJs
        cnpjs = df[cnpj_column].astype(str).tolist()

        # Query CNPJs
        results = await receita_service.consultar_cnpjs(
            cnpjs, request.fields, request.method
        )

        # Calculate statistics
        successful = sum(1 for r in results if r['status'] == 'Encontrado')
        failed = len(results) - successful

        return CNPJBatchResponse(
            total=len(results),
            successful=successful,
            failed=failed,
            results=results
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/{filename}")
async def export_results(filename: str):
    """
    Export results to Excel file

    This endpoint would typically stream an Excel file with the results.
    Implementation depends on how you want to handle file generation.
    """
    # TODO: Implement export functionality
    raise HTTPException(status_code=501, detail="Export functionality not yet implemented")
