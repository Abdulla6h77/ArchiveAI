from fastapi import APIRouter

from app.obsidian import get_configured_vault_path, validate_vault_path
from app.schemas import VaultValidationRequest, VaultValidationResponse

router = APIRouter(prefix="/obsidian", tags=["obsidian"])


@router.get("/status", response_model=VaultValidationResponse)
def vault_status():
    path = get_configured_vault_path()
    valid, resolved, error = validate_vault_path(path)
    return VaultValidationResponse(
        configured=bool(path),
        valid=valid,
        path=str(resolved) if resolved else (path if path else None),
        error=error,
    )


@router.post("/validate", response_model=VaultValidationResponse)
def validate_vault(payload: VaultValidationRequest):
    path = payload.path if payload.path is not None else get_configured_vault_path()
    valid, resolved, error = validate_vault_path(path)
    return VaultValidationResponse(
        configured=bool(path),
        valid=valid,
        path=str(resolved) if resolved else (path if path else None),
        error=error,
    )
