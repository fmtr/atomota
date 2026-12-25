"""Helpers shared by the behaviour tests."""

from atomota import models


def fielddef(*definition):
    """Field definition model built from the settings tuple form."""
    return models.FieldDef.model_validate(definition)
