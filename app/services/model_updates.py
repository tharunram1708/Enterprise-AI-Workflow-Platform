from pydantic import BaseModel


def apply_changes(model: object, payload: BaseModel) -> object:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(model, field, value)
    return model
