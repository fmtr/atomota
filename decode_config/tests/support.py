"""Helpers shared by the behaviour tests."""

from decode_config import models


def fielddef(*definition):
    """Field definition model built from the settings tuple form."""
    return models.FieldDef.model_validate(definition)
